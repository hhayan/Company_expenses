"""
Pydantic 모델로 API 요청/응답 데이터 구조 정의
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime

# === OCR 추출 결과 ===
class ReceiptItem(BaseModel):
    """영수증 품목"""
    name: str = Field(..., description="품목명")
    quantity: int = Field(1, ge=1, description="수량")
    price: int = Field(..., ge=0, description="단가")

class ExtractionResult(BaseModel):
    """영수증 OCR 추출 결과"""
    merchant: str = Field(..., description="가맹점명")
    date: str = Field(..., description="날짜 (YYYY-MM-DD)")
    time: str = Field(..., description="시간 (HH:MM:SS)")
    total_amount: int = Field(..., ge=0, description="총액")
    items: List[ReceiptItem] = Field(default_factory=list)
    
    raw_response: Optional[dict] = Field(None, description="원본 API 응답")

# === 규정 검증 결과 ===
class ReasoningResult(BaseModel):
    """규정 준수 검증 결과"""
    status: Literal["PASS", "REJECT", "REVIEW_NEEDED"]
    reason: str = Field(..., description="판단 근거")
    violation_type: Literal[
        "LIMIT_EXCEEDED", 
        "ALCOHOL_DETECTED", 
        "TIME_VIOLATION", 
        "MISSING_INFO",
        "NONE"
    ]

# === 신뢰도 검증 결과 ===
class SafetyResult(BaseModel):
    """Groundedness 검증 결과"""
    groundedness_score: float = Field(..., ge=0.0, le=1.0)
    verification_result: Literal["grounded", "not_grounded", "unsure"]
    
# === 최종 통합 결과 ===
class ComplianceReport(BaseModel):
    """경비 규정 준수 종합 보고서"""
    extraction: ExtractionResult
    reasoning: ReasoningResult
    safety: SafetyResult
    trust_score: float = Field(..., ge=0.0, le=1.0)
    final_action: Literal["AUTO_APPROVE", "REQUIRE_REVIEW"]
    timestamp: datetime = Field(default_factory=datetime.now)
