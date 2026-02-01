"""
경비 규정 검증 로직
"""

import re
from datetime import datetime
from typing import Tuple, List
import config

def validate_time_amount_rule(time_str: str, amount: int) -> Tuple[bool, str]:
    """
    시간/금액 규정 검증
    
    Args:
        time_str: 시간 문자열 (HH:MM:SS)
        amount: 금액 (원)
    
    Returns:
        (is_valid, violation_message)
    """
    try:
        # 시간 파싱
        time_obj = datetime.strptime(time_str, "%H:%M:%S")
        hour = time_obj.hour
        
        # 22시 기준 판단
        if hour < config.TIME_THRESHOLD:
            # 22시 이전 - 2만원 초과 시 위반
            if amount > config.AMOUNT_LIMIT_BEFORE_22:
                return False, f"22시 이전 {config.AMOUNT_LIMIT_BEFORE_22:,}원 초과 ({amount:,}원)"
        else:
            # 22시 이후 - 야근 식대/교통비 허용 (동일 한도 적용)
            if amount > config.AMOUNT_LIMIT_AFTER_22:
                return False, f"22시 이후 {config.AMOUNT_LIMIT_AFTER_22:,}원 초과 ({amount:,}원)"
        
        return True, ""
        
    except ValueError:
        return False, "시간 형식 오류"

def detect_alcohol(items: List[dict]) -> Tuple[bool, List[str]]:
    """
    주류 검출 (절대적 금지)
    
    Args:
        items: 품목 리스트
    
    Returns:
        (has_alcohol, detected_items)
    """
    detected = []
    
    # 정규식 패턴 생성
    pattern = "|".join(config.ALCOHOL_KEYWORDS)
    regex = re.compile(pattern, re.IGNORECASE)
    
    for item in items:
        item_name = item.get("name", "")
        if regex.search(item_name):
            detected.append(item_name)
    
    return len(detected) > 0, detected

def check_required_fields(data: dict) -> Tuple[bool, List[str]]:
    """
    필수 필드 검증
    
    Args:
        data: 검증할 데이터 딕셔너리
    
    Returns:
        (all_present, missing_fields)
    """
    required = ["merchant", "date", "time", "total_amount"]
    missing = []
    
    for field in required:
        value = data.get(field)
        if not value or (isinstance(value, str) and not value.strip()):
            missing.append(field)
    
    return len(missing) == 0, missing
