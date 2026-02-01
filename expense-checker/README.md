# 🧾 지능형 경비 규정 준수 검사기

Upstage Solar API 스택을 활용한 Human-in-the-Loop(HITL) 기반 자동 경비 검증 시스템입니다.

## ✨ 주요 기능

- 📸 **자동 OCR**: 영수증 이미지에서 정보 자동 추출 (Upstage Information Extract)
- 🤖 **AI 규정 검증**: Solar Pro 모델을 활용한 회사 규정 자동 대조
- 🔍 **신뢰도 검증**: Groundedness Check로 AI 판단의 근거 검증
- 👤 **HITL 시스템**: 불확실한 경우 관리자 확인 요청

## 📋 규정 기준

### 금액 한도
- **22시 이전**: 2만원 초과 시 위반
- **22시 이후**: 2만원 초과 허용 (야근 식대/교통비)
- VAT 포함 금액 기준

### 품목 규정
- **주류 절대 금지**: 소주, 맥주, 하이볼, 와인 등 모든 주류
- 검출 시 자동 반려

### 필수 정보
- 가맹점명, 날짜, 시간, 총액, 품목 내역

## 🚀 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 설정

`.env` 파일을 생성하고 Upstage API 키를 설정하세요:

```bash
cp .env.example
# .env 파일을 열어서 실제 API 키로 수정
UPSTAGE_API_KEY=your_actual_api_key_here
```

### 3. 애플리케이션 실행
```bash
streamlit run app.py
```

브라우저가 자동으로 열리며 `http://localhost:8501`에서 애플리케이션에 접근할 수 있습니다.

## 📁 프로젝트 구조

```
expense-checker/
├── app.py                    # Streamlit 메인 애플리케이션
├── config.py                 # 전역 설정 및 상수
├── requirements.txt          # Python 의존성
├── .env.example             # 환경변수 템플릿
│
├── api/                      # API 통합 레이어
│   ├── upstage_client.py    # Upstage API 클라이언트
│   ├── schemas.py           # Pydantic 데이터 모델
│   └── exceptions.py        # 커스텀 예외
│
├── logic/                    # 비즈니스 로직 레이어
│   ├── rules.py             # 규정 검증 로직
│   └── scoring.py           # 신뢰도 점수 계산
│
└── ui/                       # UI 컴포넌트 레이어
    └── components.py        # Streamlit 재사용 컴포넌트
```

## 🔧 설정 커스터마이징

`config.py` 파일에서 다음 설정을 변경할 수 있습니다:

- `TIME_THRESHOLD`: 야근 기준 시간 (기본: 22시)
- `AMOUNT_LIMIT_BEFORE_22`: 22시 이전 한도 (기본: 20,000원)
- `AMOUNT_LIMIT_AFTER_22`: 22시 이후 한도 (기본: 20,000원)
- `ALCOHOL_KEYWORDS`: 주류 검출 키워드 리스트
- `MAX_RETRIES`: API 재시도 횟수 (기본: 3회)

## 📸 사용 방법

1. **영수증 업로드**: JPEG 형식의 영수증 이미지를 업로드합니다.
2. **자동 분석**: OCR → 규정 검증 → 신뢰도 검증 순서로 자동 진행됩니다.
3. **결과 확인**: 
   - 자동 승인: 신뢰도 100% + 규정 통과 시
   - 관리자 확인 필요: 그 외 모든 경우
4. **HITL 결정**: 필요 시 [승인]/[반려]/[보류] 버튼으로 최종 결정

## 🎯 OCR 성공률 향상 팁

- ✅ 영수증이 화면에 꽉 차도록 촬영
- ✅ 조명이 밝은 곳에서 촬영
- ✅ 영수증을 펴서 구김 없이 촬영
- ✅ 흔들림 없이 고정하여 촬영

## 🔐 보안 정책

- 업로드된 이미지는 **메모리상에서만 처리**되며 서버에 저장되지 않습니다.
- 민감한 금융 데이터 보호를 위한 설계입니다.

## 📝 에러 처리

### OCR 실패 시
- 재업로드 요청 (수동 입력 불가 - Groundedness 검증 불가)

### API 호출 실패 시
- 자동 재시도 (최대 3회, 지수 백오프)
- 재시도 실패 시 에러 메시지 표시

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **OCR**: Upstage Information Extract (Receipt)
- **LLM**: Upstage Solar Pro
- **Safety**: Upstage Groundedness Check
- **Data Validation**: Pydantic
- **Retry Logic**: Tenacity

## 📞 문제 해결

### API 키 오류
```
⚠️ UPSTAGE_API_KEY가 설정되지 않았습니다.
```
→ `.env` 파일에 API 키를 설정하고 재시작하세요.

### OCR 실패
```
❌ OCR 추출 실패
```
→ 이미지 품질을 확인하고 재업로드하세요.

### 네트워크 오류
```
API 호출 실패
```
→ 인터넷 연결을 확인하고 잠시 후 재시도하세요.

## 📄 라이선스

이 프로젝트는 회사 내부용 도구로 개발되었습니다.

---

**Powered by Upstage Solar AI** 🚀
