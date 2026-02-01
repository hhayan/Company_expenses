"""커스텀 예외 클래스"""

class ExpenseCheckerError(Exception):
    """Base exception for expense checker"""
    pass

class APIKeyError(ExpenseCheckerError):
    """API 키 관련 에러"""
    pass

class ExtractionError(ExpenseCheckerError):
    """OCR 추출 실패 에러"""
    pass

class ReasoningError(ExpenseCheckerError):
    """규정 검증 실패 에러"""
    pass

class GroundednessError(ExpenseCheckerError):
    """Groundedness 검증 실패 에러"""
    pass
