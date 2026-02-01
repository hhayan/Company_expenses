"""
Upstage API와의 모든 통신을 담당하는 클라이언트
"""

import requests
import base64
import json
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential
from .schemas import ExtractionResult, ReasoningResult, SafetyResult, ReceiptItem
from .exceptions import APIKeyError, ExtractionError, ReasoningError, GroundednessError
import config

class UpstageClient:
    """Upstage API 클라이언트"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.UPSTAGE_API_KEY
        if not self.api_key:
            raise APIKeyError("UPSTAGE_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
    
    @retry(
        stop=stop_after_attempt(config.MAX_RETRIES),
        wait=wait_exponential(multiplier=config.RETRY_WAIT_MULTIPLIER, min=1, max=10)
    )
    def extract_receipt(self, image_bytes: bytes) -> ExtractionResult:
        """
        영수증 이미지에서 정보 추출
        
        Args:
            image_bytes: JPEG 이미지 바이트
            
        Returns:
            ExtractionResult: 추출된 데이터
            
        Raises:
            ExtractionError: OCR 실패 시
        """
        try:
            # Upstage Document AI - Receipt Extraction API
            files = {
                'document': ('receipt.jpg', image_bytes, 'image/jpeg')
            }
            
            response = requests.post(
                config.ENDPOINT_RECEIPT_EXTRACT,
                headers={'Authorization': self.headers['Authorization']},
                files=files,
                timeout=30
            )
            response.raise_for_status()
            
            # 응답 파싱
            data = response.json()
            
            # API 응답 구조에 맞게 데이터 추출
            if 'api_response' in data and data['api_response'].get('status') == 'success':
                fields = data['api_response']['fields']
                
                # 필드 추출 (confidence 체크 가능)
                merchant = fields.get('merchant_name', {}).get('value', '')
                date = fields.get('date', {}).get('value', '')
                time = fields.get('time', {}).get('value', '')
                total_amount = fields.get('total_amount', {}).get('value', 0)
                
                # 품목 리스트 추출
                items_data = fields.get('items', [])
                items = [
                    ReceiptItem(
                        name=item.get('name', ''),
                        quantity=item.get('quantity', 1),
                        price=item.get('price', 0)
                    )
                    for item in items_data
                ]
                
                return ExtractionResult(
                    merchant=merchant,
                    date=date,
                    time=time,
                    total_amount=int(total_amount),
                    items=items,
                    raw_response=data
                )
            else:
                # 실제 API 응답 구조가 다를 경우 대비
                # 직접 필드 매핑 시도
                merchant = data.get('merchant_name', data.get('merchant', ''))
                date = data.get('date', '')
                time = data.get('time', '')
                total_amount = data.get('total_amount', 0)
                
                items_data = data.get('items', [])
                items = [
                    ReceiptItem(
                        name=item.get('name', ''),
                        quantity=item.get('quantity', item.get('count', 1)),
                        price=item.get('price', 0)
                    )
                    for item in items_data
                ]
                
                return ExtractionResult(
                    merchant=merchant,
                    date=date,
                    time=time,
                    total_amount=int(total_amount),
                    items=items,
                    raw_response=data
                )
            
        except requests.exceptions.RequestException as e:
            raise ExtractionError(f"OCR 추출 실패: {str(e)}")
        except Exception as e:
            raise ExtractionError(f"OCR 데이터 파싱 실패: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(config.MAX_RETRIES),
        wait=wait_exponential(multiplier=config.RETRY_WAIT_MULTIPLIER, min=1, max=10)
    )
    def reasoning_check(self, extraction: ExtractionResult) -> ReasoningResult:
        """
        규정 준수 여부 판단 (Solar Pro LLM)
        
        Args:
            extraction: OCR 추출 결과
            
        Returns:
            ReasoningResult: 규정 검증 결과
        """
        try:
            # System Prompt 구성
            system_prompt = f"""당신은 회사 경비 규정 준수를 검증하는 AI 감사관입니다.

규정:
1. 22시 이전: {config.AMOUNT_LIMIT_BEFORE_22:,}원 초과 시 위반 (VAT 포함)
2. 22시 이후: {config.AMOUNT_LIMIT_AFTER_22:,}원 초과 허용 (야근 식대/교통비)
3. 주류({', '.join(config.ALCOHOL_KEYWORDS)}) 포함 시 무조건 반려 (절대적 금지)
4. 날짜/시간/금액 중 하나라도 누락 시 REVIEW_NEEDED

응답 형식 (반드시 JSON):
{{
  "status": "PASS|REJECT|REVIEW_NEEDED",
  "reason": "판단 근거 (한국어로 상세히)",
  "violation_type": "LIMIT_EXCEEDED|ALCOHOL_DETECTED|TIME_VIOLATION|MISSING_INFO|NONE"
}}"""

            # User Message 구성
            items_str = ', '.join([f"{item.name}({item.price:,}원)" for item in extraction.items])
            
            user_message = f"""다음 영수증을 검증해주세요:

가맹점: {extraction.merchant}
날짜: {extraction.date}
시간: {extraction.time}
총액: {extraction.total_amount:,}원
품목: {items_str}

위 규정에 따라 JSON 형식으로 응답하세요."""

            # API 요청
            payload = {
                "model": config.MODEL_SOLAR_PRO,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                "response_format": {"type": "json_object"}
            }
            
            response = requests.post(
                config.ENDPOINT_CHAT,
                headers={**self.headers, "Content-Type": "application/json"},
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            # 응답 파싱
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            result = json.loads(content)
            
            return ReasoningResult(**result)
            
        except requests.exceptions.RequestException as e:
            raise ReasoningError(f"규정 검증 API 호출 실패: {str(e)}")
        except Exception as e:
            raise ReasoningError(f"규정 검증 응답 파싱 실패: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(config.MAX_RETRIES),
        wait=wait_exponential(multiplier=config.RETRY_WAIT_MULTIPLIER, min=1, max=10)
    )
    def groundedness_check(self, context: str, answer: str) -> SafetyResult:
        """
        답변의 근거 검증 (Groundedness Check)
        
        Args:
            context: 참조 문서 (OCR 원본 데이터)
            answer: 검증할 답변 (LLM 판단 근거)
            
        Returns:
            SafetyResult: 검증 결과
        """
        try:
            payload = {
                "model": config.MODEL_GROUNDEDNESS,
                "context": context,
                "answer": answer
            }
            
            response = requests.post(
                config.ENDPOINT_GROUNDEDNESS,
                headers={**self.headers, "Content-Type": "application/json"},
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            
            return SafetyResult(
                groundedness_score=data.get("score", 0.0),
                verification_result=data.get("result", "unsure")
            )
            
        except requests.exceptions.RequestException as e:
            raise GroundednessError(f"Groundedness 검증 API 호출 실패: {str(e)}")
        except Exception as e:
            raise GroundednessError(f"Groundedness 검증 응답 파싱 실패: {str(e)}")
