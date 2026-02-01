"""
신뢰도 점수 계산 및 최종 결정 로직
"""

import config

def calculate_trust_score(groundedness_result: str) -> float:
    """
    Groundedness 결과를 신뢰도 점수로 변환
    
    Args:
        groundedness_result: "grounded" | "not_grounded" | "unsure"
    
    Returns:
        신뢰도 점수 (0.0 ~ 1.0)
    """
    if groundedness_result == "grounded":
        return 1.0
    else:
        # unsure 또는 not_grounded는 보수적으로 0.0 처리
        return 0.0

def make_final_decision(reasoning_status: str, trust_score: float) -> str:
    """
    최종 승인/검토 결정
    
    Args:
        reasoning_status: "PASS" | "REJECT" | "REVIEW_NEEDED"
        trust_score: 신뢰도 점수
    
    Returns:
        "AUTO_APPROVE" | "REQUIRE_REVIEW"
    """
    # 완전 신뢰 (1.0) AND 규정 통과(PASS)일 때만 자동 승인
    if trust_score >= config.TRUST_SCORE_THRESHOLD and reasoning_status == "PASS":
        return "AUTO_APPROVE"
    else:
        # 그 외 모든 경우 HITL 검토 필요
        return "REQUIRE_REVIEW"
