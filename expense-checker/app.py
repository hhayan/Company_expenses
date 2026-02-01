"""
지능형 경비 규정 준수 검사기
Streamlit 메인 애플리케이션
"""

import streamlit as st
from api.upstage_client import UpstageClient
from api.schemas import ComplianceReport
from api.exceptions import APIKeyError, ExtractionError, ReasoningError, GroundednessError
from logic.scoring import calculate_trust_score, make_final_decision
from ui.components import (
    render_extraction_result,
    render_reasoning_result,
    render_trust_score,
    render_hitl_buttons,
    render_error
)
import config

# 페이지 설정
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide"
)

# 헤더
st.title(config.PAGE_TITLE)
st.caption("Upstage Solar AI 기반 자동 검증 시스템")

# 사이드바 - 규정 안내
with st.sidebar:
    st.header("📜 회사 경비 규정")
    st.markdown(f"""
    ### 💰 금액 한도
    - **{config.AMOUNT_LIMIT_BEFORE_22:,}원** (VAT 포함)
    - 22시 이전/이후 동일 적용
    - 22시 이후: 야근 식대/교통비 허용
    
    ### 🚫 금지 품목
    - 주류 **절대 금지** (예외 없음)
    - 검출 키워드: {', '.join(config.ALCOHOL_KEYWORDS[:5])} 등
    
    ### ⚠️ 필수 정보
    - 가맹점명
    - 거래 날짜/시간
    - 총 금액
    - 품목 내역
    """)
    
    st.divider()
    st.caption(f"🔄 API 재시도: 최대 {config.MAX_RETRIES}회")

# Session State 초기화
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "human_decision" not in st.session_state:
    st.session_state.human_decision = None

# 메인 UI
st.markdown("---")

# 파일 업로드
uploaded_file = st.file_uploader(
    "📸 영수증 이미지를 업로드하세요",
    type=["jpg", "jpeg"],
    help="JPEG 형식만 지원됩니다. 스마트폰으로 촬영한 영수증 사진을 업로드하세요."
)

if uploaded_file:
    # 이미지 미리보기
    col1, col2 = st.columns([1, 2])
    with col1:
        st.image(uploaded_file, caption="업로드된 영수증", use_container_width=True)
    
    with col2:
        # 분석 실행 (한 번만)
        if st.session_state.analysis_result is None:
            try:
                # API 키 확인
                if not config.UPSTAGE_API_KEY:
                    st.error("⚠️ UPSTAGE_API_KEY가 설정되지 않았습니다.")
                    st.info("`.env` 파일에 API 키를 설정하고 애플리케이션을 재시작하세요.")
                    st.code("UPSTAGE_API_KEY=your_api_key_here", language="bash")
                    st.stop()
                
                client = UpstageClient()
                
                # 1. OCR 추출
                with st.spinner("📸 영수증 OCR 추출 중..."):
                    image_bytes = uploaded_file.read()
                    extraction = client.extract_receipt(image_bytes)
                    st.success("✅ OCR 추출 완료")
                
                # 2. 규정 검증
                with st.spinner("📋 규정 대조 중..."):
                    reasoning = client.reasoning_check(extraction)
                    st.success("✅ 규정 검증 완료")
                
                # 3. Groundedness 검증
                with st.spinner("🔍 신뢰도 검증 중..."):
                    # Context: OCR 원본 데이터
                    context = f"""
                    가맹점: {extraction.merchant}
                    날짜: {extraction.date}
                    시간: {extraction.time}
                    총액: {extraction.total_amount}원
                    품목: {', '.join([item.name for item in extraction.items])}
                    """
                    
                    # Answer: LLM 판단 근거
                    answer = reasoning.reason
                    
                    safety = client.groundedness_check(context, answer)
                    st.success("✅ 신뢰도 검증 완료")
                
                # 4. 최종 판단
                trust_score = calculate_trust_score(safety.verification_result)
                final_action = make_final_decision(reasoning.status, trust_score)
                
                # 결과 저장
                report = ComplianceReport(
                    extraction=extraction,
                    reasoning=reasoning,
                    safety=safety,
                    trust_score=trust_score,
                    final_action=final_action
                )
                st.session_state.analysis_result = report
                
            except APIKeyError as e:
                render_error(str(e), "API 키")
                st.stop()
                
            except ExtractionError as e:
                render_error(str(e), "OCR")
                st.stop()
                
            except ReasoningError as e:
                render_error(str(e), "규정 검증")
                st.info("💡 **해결 방법**: 이미지를 다시 업로드하거나 잠시 후 재시도하세요.")
                st.stop()
                
            except GroundednessError as e:
                render_error(str(e), "신뢰도 검증")
                st.info("💡 **해결 방법**: 이미지를 다시 업로드하거나 잠시 후 재시도하세요.")
                st.stop()
                
            except Exception as e:
                render_error(str(e), "시스템")
                st.stop()

# 결과 표시
if st.session_state.analysis_result:
    st.markdown("---")
    st.header("📊 분석 결과")
    
    report = st.session_state.analysis_result
    
    # OCR 결과
    render_extraction_result(report.extraction)
    
    st.divider()
    
    # 2열 레이아웃
    col1, col2 = st.columns(2)
    
    with col1:
        # 규정 검증 결과
        render_reasoning_result(report.reasoning)
    
    with col2:
        # 신뢰도 점수
        render_trust_score(report.safety)
    
    st.divider()
    
    # HITL 버튼
    render_hitl_buttons(report)
    
    # 사람의 결정이 내려진 경우
    if st.session_state.human_decision:
        st.markdown("---")
        st.info(f"👤 **관리자 결정**: {st.session_state.human_decision}")
    
    # 새 파일 업로드 버튼
    st.markdown("---")
    if st.button("🔄 새 영수증 분석", use_container_width=True):
        st.session_state.analysis_result = None
        st.session_state.human_decision = None
        st.rerun()

# 푸터
st.markdown("---")
st.caption("🤖 Powered by Upstage Solar AI | 📝 Human-in-the-Loop 기반 지능형 검증 시스템")
