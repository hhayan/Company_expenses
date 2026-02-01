"""
전역 설정 및 상수 관리
"""

import os
from dotenv import load_dotenv

load_dotenv()

# === API 설정 ===
UPSTAGE_API_KEY = os.getenv("UPSTAGE_API_KEY")
UPSTAGE_BASE_URL = "https://api.upstage.ai/v1"

# API 엔드포인트
ENDPOINT_RECEIPT_EXTRACT = f"{UPSTAGE_BASE_URL}/document-ai/receipt-extraction"
ENDPOINT_CHAT = f"{UPSTAGE_BASE_URL}/solar/chat/completions"
ENDPOINT_GROUNDEDNESS = f"{UPSTAGE_BASE_URL}/groundedness"

# 모델 이름
MODEL_SOLAR_PRO = "solar-pro"
MODEL_GROUNDEDNESS = "groundedness-check"

# === 비즈니스 규칙 상수 ===
TIME_THRESHOLD = 22  # 22시 기준
AMOUNT_LIMIT_BEFORE_22 = 20000  # 22시 이전 한도 (원, VAT 포함)
AMOUNT_LIMIT_AFTER_22 = 20000   # 22시 이후 한도 (야근 식대/교통비 허용)

# 주류 키워드 (정규식에 사용)
ALCOHOL_KEYWORDS = [
    "소주", "맥주", "하이볼", "와인", "위스키", 
    "막걸리", "청하", "사케", "칵테일", "양주",
    "술", "주류"
]

# === Groundedness 점수 임계값 ===
TRUST_SCORE_THRESHOLD = 1.0  # 완전 신뢰만 자동 승인

# === API 재시도 설정 ===
MAX_RETRIES = 3
RETRY_WAIT_MULTIPLIER = 2  # 지수 백오프 승수

# === UI 설정 ===
PAGE_TITLE = "🧾 지능형 경비 규정 준수 검사기"
PAGE_ICON = "🧾"
