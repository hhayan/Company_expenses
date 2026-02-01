"""
Streamlit 재사용 가능 UI 컴포넌트
"""

import streamlit as st
from api.schemas import ComplianceReport

def render_extraction_result(extraction):
    """OCR 추출 결과 표시"""
    with st.expander("📸 영수증 OCR 결과", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.metric("🏪 가맹점", extraction.merchant)
            st.metric("📅 날짜", extraction.date)
        with col2:
            st.metric("🕐 시간", extraction.time)
            st.metric("💰 총액", f"{extraction.total_amount:,}원")
        
        if extraction.items:
            st.subheader("📋 품목 내역")
            for item in extraction.items:
                st.write(f"• **{item.name}**: {item.price:,}원 × {item.quantity}")

def render_reasoning_result(reasoning):
    """규정 검증 결과 표시"""
    st.subheader("📋 규정 준수 검증")
    
    # 상태 배지
    if reasoning.status == "PASS":
        st.success("✅ 승인 가능")
    elif reasoning.status == "REJECT":
        st.error("❌ 반려")
    else:
        st.warning("⚠️ 검토 필요")
    
    # 판단 근거
    st.info(f"**근거**: {reasoning.reason}")
    
    if reasoning.violation_type != "NONE":
        st.caption(f"위반 유형: {reasoning.violation_type}")

def render_trust_score(safety):
    """신뢰도 점수 표시"""
    st.subheader("🔍 AI 신뢰도 검증")
    
    score = safety.groundedness_score
    
    # 프로그레스 바 색상 결정
    if score == 1.0:
        st.success(f"✅ 신뢰도: {score:.0%}")
    else:
        st.error(f"⚠️ 신뢰도: {score:.0%}")
    
    st.progress(score)
    st.caption(f"검증 결과: {safety.verification_result}")

def render_hitl_buttons(report: ComplianceReport):
    """HITL 승인/반려 버튼"""
    if report.final_action == "REQUIRE_REVIEW":
        st.divider()
        st.subheader("👤 관리자 확인 필요")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("✅ 승인", type="primary", use_container_width=True):
                st.session_state.human_decision = "APPROVED"
                st.success("✅ 승인되었습니다!")
                st.balloons()
        with col2:
            if st.button("❌ 반려", type="secondary", use_container_width=True):
                st.session_state.human_decision = "REJECTED"
                st.error("❌ 반려되었습니다!")
        with col3:
            if st.button("📝 보류", use_container_width=True):
                st.session_state.human_decision = "PENDING"
                st.warning("📝 보류되었습니다!")
    else:
        st.success("🤖 자동 승인되었습니다!")
        st.balloons()

def render_error(error_message: str, error_type: str = "OCR"):
    """에러 메시지 표시"""
    st.error(f"❌ {error_type} 오류 발생")
    st.code(error_message)
    
    if error_type == "OCR":
        st.warning("💡 **재업로드 안내**: 이미지를 다시 업로드해주세요.")
        st.info("""
        **OCR 성공률을 높이는 팁:**
        - 영수증이 화면에 꽉 차도록 촬영
        - 조명이 밝은 곳에서 촬영
        - 영수증이 구겨지지 않도록 펴서 촬영
        - 흔들림 없이 촬영
        """)
