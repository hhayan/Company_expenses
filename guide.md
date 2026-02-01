# [최종 기획안] Solar 기반 지능형 경비 규정 준수 검사기 (Human-in-the-Loop)

## 1. 프로젝트 개요

### 1.1. 기획 배경 (Problem)

* **기존 OCR의 한계:** 현재 시스템은 영수증의 글자를 읽을 뿐(Read), 그 의미를 해석하지 못합니다.
* **Context 부재:** "식대 2만 원 한도", "심야 택시비 허용" 같은 회사의 **내규(Policy)**를 AI가 몰라 사람이 일일이 대조해야 합니다.
* **신뢰성 문제:** LLM을 도입하려 해도 할루시네이션(거짓 답변) 위험 때문에 실무 적용이 꺼려집니다.

### 1.2. 프로젝트 목표 (Solution)

Upstage의 Solar, Document Parse, Information Extract API 등을 활용한 AI Agent 서비스 기획 및 구현 

**1. Context-Aware Reasoning (문맥 기반 추론)**
* 단순히 영수증의 글자(Text)를 읽는 것을 넘어, 회사의 **내규(Policy)와 영수증 정보(Fact)를 비교·분석**할 수 있는 지능형 에이전트를 구축한다.

**2. Quantified Reliability (신뢰도 정량화)**
* AI의 판단 근거를 **0.0~1.0의 점수(Score)로 수치화**하여, 블랙박스 형태의 AI가 아닌 설명 가능하고 측정 가능한 신뢰성을 확보한다.

**3. Zero-Tolerance Safety (무결점 안전장치)**
* 신뢰도 점수가 1.0(완벽)이 아니거나 규정 위반이 의심되는 모든 건을 사람에게 이관하는 **Human-in-the-Loop(HITL)** 파이프라인을 통해, 오판으로 인한 금융 리스크를 원천 차단한다.

* **Fact Extraction:** Upstage IE API로 영수증에서 팩트(날짜, 금액, 상호)를 정확히 추출합니다.
* **Reasoning Agent:** Solar Pro 3가 회사의 규정과 팩트를 비교하여 위반 여부를 추론합니다.
* **Safety Layer (HITL):** 판단의 근거를 점수화(Scoring)하여, **100% 확실한 경우만 자동 처리**하고 나머지는 사람에게 넘기는 안전장치를 구축합니다.

## 2. 핵심 기술 및 모델 선정 (Upstage Tech Stack)

| 역할 | 사용 모델 | 선정 이유 |
| --- | --- | --- |
| **1. 데이터 추출**<br>

<br>(Extraction) | **Information Extract (Receipt)** | • 영수증 특화 모델 (정확도 99%)<br>

<br>• 별도 학습 없이 Auto-schema로 즉시 적용 가능 |
| **2. 규정 판단**<br>

<br>(Reasoning) | **Solar Pro 3** (`solar-pro-3-001`) | • 복잡한 사규(시간/품목/한도)의 다단계 추론에 최적화<br>

<br>• Pro 2 대비 Reasoning 능력 대폭 향상 |
| **3. 신뢰 검증**<br>

<br>(Safety) | **Solar Mini Groundedness** | • AI의 판단이 원본 영수증(Fact)에 기반했는지 검증<br>

<br>• **HITL(관리자 개입) 여부를 결정하는 핵심 트리거** |

---

## 3. 시스템 아키텍처 및 워크플로우

Python + Streamlit으로 구축하며, **신뢰도 점수(Trust Score)** 기반의 엄격한 게이트키퍼(Gatekeeper) 로직을 적용합니다.

### [Detailed Logic Flow]

1. **Input:** 사용자 영수증 업로드 (Streamlit).
2. **Extraction:** `IE Receipt API`가 JSON 데이터 추출 (날짜, 금액, 상호, 시간).
3. **Reasoning (Solar Pro 3):** 규정 위반 여부(`Pass/Reject`)와 이유(`Reason`) 생성.
4. **Scoring (Safety Layer):** `Groundedness Check` 모델이 Reasoning 결과의 근거를 검증하여 점수 부여.
* `Grounded` (근거 확실) → **1.0점**
* `Unsure` (불확실) → **0.5점**
* `Not Grounded` (거짓) → **0.0점**


5. **Action (Gatekeeper):**
* **✅ 자동 승인:** Score가 **1.0 (Perfect)**이고, 규정 위반이 없을 때.
* **⚠️ 관리자 검토:** Score가 **1.0 미만**이거나, 규정 위반/검토 필요 상태일 때.



---

## 4. 구현 상세 가이드 (AI 코딩 툴 입력용)

아래 프롬프트를 복사하여 AI 코딩 툴(Cursor, Claude Code)에 순서대로 입력하세요.

### Phase 1. 환경 설정 및 팩트 추출 (30분)

> "Python Streamlit을 사용해 영수증 이미지 업로더를 만들어줘.
> 사용자가 이미지를 올리면 `upstage.document_parse` 패키지의 `Information Extract (Receipt)` 모델을 호출해서 결과를 JSON 형식으로 화면에 출력해줘.
> API 키는 `.env`에서 로드하고, `amount`, `date`, `merchant_name`, `time` 정보를 파싱해줘."

### Phase 2. 규정 검증 로직 구현 (60분)

> "Upstage `solar-pro-3-001` 모델을 사용해 경비 규정 검사 함수를 짜줘.
> **System Prompt:** 너는 꼼꼼한 회계 감사관이야. 아래 [규정]을 엄격히 적용해.
> [규정]
> 1. 22시 이전 결제 건 중 2만원 초과는 위반.
> 2. 22시 이후는 '야근 교통비'로 분류하며 2만원 초과 허용.
> 3. 품목에 술 이름(맥주, 소주 등)이 있으면 무조건 반려.
> 
> 
> **User Input:** 앞에서 추출한 영수증 JSON 데이터.
> **Output Format (JSON):**
> `{ 'status': 'PASS' | 'REJECT' | 'REVIEW_NEEDED', 'reason': '구체적인 사유' }`"

### Phase 3. 신뢰도 점수 기반 HITL UI 구현 (핵심)

> "Solar Pro 3의 응답이 실제 영수증 데이터(Fact)에 기반했는지 검증하는 로직을 추가해.
> Upstage의 `solar-1-mini-groundedness-check` 모델을 사용하고, 결과에 따라 **신뢰도 점수(Trust Score)**를 부여하는 파이썬 함수를 작성해.
> **1. 점수 매핑 로직 (Scoring):**
> Groundedness 모델의 응답(`result`)에 따라 `trust_score` 변수에 점수를 할당해.
> * `grounded` 일 경우: **1.0**
> * `not_grounded` 또는 `unsure` 일 경우: **0.0** (보수적 접근)
> 
> 
> **2. 조건부 UI 렌더링 (Gatekeeper):**
> `trust_score`가 **1.0 미만**이거나, Solar Pro의 판단(`status`)이 'PASS'가 아니라면 **예외 처리 모드**로 진입해.
> * **UI 표시:**
> * 화면 상단에 '신뢰도 점수: 0.X'를 **Streamlit Progress Bar**로 표시해.
> * 점수가 1.0 미만이면 빨간색 경고 문구 출력: *'⚠️ AI 판단의 근거가 부족합니다. 관리자 확인이 필요합니다.'*
> * 그 아래에 사람이 직접 누를 수 있는 **[승인] / [반려] 버튼**을 만들어줘.
> 
> 
> * **자동 승인:**
> * 점수가 정확히 1.0이고 `status`가 'PASS'면 버튼 없이 '✅ 자동 승인 완료' 메시지만 띄워."
> 
> 
> 
> 

---

## 5. 기대 효과 및 차별점 (발표용 포인트)

**1. Zero-Tolerance Policy (무관용 원칙 - 신규 추가)**

> "돈과 관련된 경비 처리는 실수가 용납되지 않습니다. 저희 시스템은 신뢰도가 **1.0(Perfect)**인 경우에만 자동 승인하고, 0.99라도 의심스러우면 무조건 사람에게 넘기는 **Conservative Agent(보수적 에이전트)**로 설계되었습니다."

**2. Quantified Reliability (정량화된 신뢰성 - 신규 추가)**

> "단순히 '믿을 수 없다'가 아니라, Groundedness Check를 통해 신뢰도를 **수치화(Scoring)**하여 보여줌으로써 관리자의 의사결정 시간을 단축시킵니다."

**3. Agentic Workflow & Scalability**

> "단순 OCR을 넘어 추론(Reasoning) 능력을 갖춘 에이전트입니다. 이 구조는 추후 계약서 검토, 보험 심사 등 규정과 팩트 대조가 필요한 모든 금융/법률 도메인으로 확장 가능합니다."