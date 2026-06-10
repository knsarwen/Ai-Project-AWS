"""Demo 1: Internal Compliance KB Assistant.

Chat interface for policy questions with simulated RAG responses
sourced from knowledge base markdown files, with source citations
and confidence scores.
"""

import streamlit as st
import os
import re
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
KB_DIR = "/mnt/agents/output/regintel-ai-cimb/knowledge_base"

# Pre-built Q&A responses sourced from knowledge base documents
KB_RESPONSES = {
    "What evidence is required for enhanced due diligence?": {
        "content": """For Enhanced Due Diligence (EDD), the following evidence is **mandatory** under CIMB-EDD-SOP-003:

**Core Evidence (Mandatory for all EDD cases):**
1. **Source of Wealth (SOW) Documentation** — Employment contracts, business ownership records, investment portfolios, inheritance documents, or sale of property documentation
2. **Source of Funds (SOF) Verification** — Bank statements for the last 6 months, traced to legitimate sources
3. **EDD Questionnaire** — Completed Enhanced Due Diligence questionnaire (Form EDD-001)
4. **Adverse Media Search Results** — Dated screenshot or report from approved adverse media screening tool
5. **PEP Screening Result** — If applicable, PEP database screening result with risk classification

**Conditional Mandatory Evidence:**
- **Legal Opinion** — Required when beneficial ownership is unclear or involves complex structures
- **Third-Party Verification** — For high-risk jurisdictions or when documents are foreign-issued
- **Business Registration Documents** — For corporate entities: Form 9, Form 24, Form 49 (or foreign equivalents)
- **UBO Declaration** — Ultimate Beneficial Owner declaration for ownership ≥ 25%

**Validation Requirements:**
- All documents must be dated within 3 months of the case date
- Identity documents must be within their validity period
- All mandatory evidence must be present before case can proceed to approval

**Approval Matrix:**
- EDD cases require approval by Senior Compliance Officer or above
- PEP-related EDD requires MLRO sign-off""",
        "sources": ["CIMB-EDD-SOP-003", "CIMB-EVD-CHK-005", "CIMB-AML-POL-001"],
        "confidence": 95,
    },
    "What are the STR filing requirements?": {
        "content": """Under the **Suspicious Transaction Review SOP (CIMB-STR-SOP-004)**, the STR filing requirements are:

**Filing Timeline:**
- STRs must be filed with NAFCC via the **goAML portal** within **24 hours** of the suspicion being formed
- For cases requiring MLRO consultation: within 24 hours of MLRO's determination
- No transaction shall be delayed solely for STR filing purposes (tipping off prohibition under AMLA 2001 Section 14)

**Mandatory STR Contents:**
1. **Reporting Entity Information** — CIMB Bank Berhad's registration details and MLRO contact
2. **Subject Information** — Full customer details, account numbers, beneficial owners
3. **Transaction Details** — All relevant transaction data including dates, amounts, counterparties
4. **Suspicion Narrative** — Detailed description of why the transaction is suspicious, referencing specific indicators
5. **Supporting Documentation** — All evidence collected during investigation

**Categories of Suspicious Transactions:**
- **Structuring ("Smurfing")** — Breaking up large transactions below RM 50,000 threshold
- **Layering** — Rapid movement through multiple accounts within 24-48 hours
- **Integration** — Use of legitimate businesses to integrate illicit funds
- **Unusual Wire Transfers** — Transfers to high-risk jurisdictions without commercial rationale
- **PEP-Related Suspicious Activity** — Transactions inconsistent with known legitimate income

**Quality Standards (BNM/RH/STD 028-9 Paragraphs 87-95):**
- Narrative must be specific, factual, and avoid generic language
- All identified indicators must be documented with evidence references
- The STR must demonstrate the reasoning process that led to suspicion

**Post-Filing Requirements:**
- Account monitoring continues for minimum 6 months post-STR
- Any new suspicious activity on the same account requires a supplementary STR
- Annual review of all active STR subjects""",
        "sources": ["CIMB-STR-SOP-004", "CIMB-REG-RPT-007", "AMLA 2001 Section 14A"],
        "confidence": 93,
    },
    "What triggers enhanced due diligence?": {
        "content": """Enhanced Due Diligence (EDD) is **mandatory** when any of the following conditions are present (per CIMB-EDD-SOP-003 Section 2.1):

**1. Politically Exposed Person (PEP) Status:**
- Domestic PEPs (Malaysian ministers, MPs, judges, chief secretary, etc.)
- Foreign PEPs (equivalent roles in foreign countries)
- International Organisation PEPs (UN, World Bank, IMF, ASEAN officials)
- Family members and close associates of any PEP category
- **Post-PEP EDD continues for minimum 12 months** after leaving office

**2. High-Risk Jurisdiction Connection:**
- **FATF Black List** countries (DPRK, Iran) — Prohibition on new relationships
- **FATF Grey List** countries (Nigeria, Philippines, South Africa, etc.) — Full EDD required
- **BNM Designated High-Risk Jurisdictions** — As published in BNM circulars
- Jurisdictions with strategic deficiencies per APG mutual evaluations

**3. Complex Ownership or Control Structure:**
- Legal persons with ≥ 3 layers of ownership
- Use of nominee shareholders or directors
- Bearer shares or bearer share warrants
- Legal arrangements (trusts, foundations) as beneficial owners
- Shell companies or entities with no apparent business activity

**4. High-Risk Business Activities:**
- Money service businesses (MSBs) and remittance agents
- Casinos and gambling operations
- Precious metals and gemstone dealers
- Real estate with unclear funding sources
- Cryptocurrency/virtual asset service providers

**5. Other Triggers:**
- Customer risk rating of **High (Tier 1)**
- Unusual transaction patterns inconsistent with profile
- Negative adverse media findings
- Sanctions screening matches requiring further review

**Note:** The FATF Grey List is updated in February, June, and October. Compliance Division updates jurisdiction risk tables within 5 business days.""",
        "sources": ["CIMB-EDD-SOP-003", "CIMB-AML-POL-001", "BNM/RH/STD 028-9"],
        "confidence": 97,
    },
    "What is the KYC review frequency for high-risk customers?": {
        "content": """Per **CIMB-KYC-POL-002 Section 4.3**, the KYC review frequency is based on risk rating:

| Risk Rating | Review Frequency | EDD Required |
|-------------|-----------------|--------------|
| **High (Tier 1)** | **Every 6 months** | Yes |
| **Medium (Tier 2)** | **Every 12 months** | Risk-based |
| **Low (Tier 3)** | **Every 36 months** | No |
| **New Relationship** | Within 3 months of onboarding | Risk-based |

**High-Risk Customer Review Requirements:**
1. **Full KYC refresh** every 6 months including:
   - Updated identity documents (must be valid)
   - Refreshed adverse media screening
   - Re-confirmed PEP status
   - Updated sanctions screening
   - Reviewed transaction profile vs. expected activity

2. **Enhanced ongoing monitoring:**
   - Transaction monitoring alerts reviewed within 24 hours
   - Quarterly behavior analysis report
   - Annual site visit for corporate high-risk customers

3. **Triggers for ad-hoc KYC review:**
   - Material change in customer circumstances (new business, change of ownership)
   - Significant deviation from expected transaction profile (>200% of expected volume)
   - New adverse media hits
   - Changes to sanctions or PEP status
   - Request for new products or services

**Documentation Requirements:**
- Each review must be documented in the KYC system with reviewer name, date, and findings
- Any deficiencies must be escalated within 2 business days
- Customer must be notified within 14 days if documentation updates are required
- Account restrictions may be applied for non-compliance after 30-day grace period

**Regulatory Basis:**
- BNM/RH/STD 028-9 Paragraphs 42-48: Ongoing due diligence requirements
- AMLA 2001 Section 16: Record keeping obligations
- FATF Recommendation 10: Ongoing CDD requirements""",
        "sources": ["CIMB-KYC-POL-002", "BNM/RH/STD 028-9", "AMLA 2001 Section 16"],
        "confidence": 94,
    },
}


def get_kb_answer(question: str) -> dict:
    """Get KB answer for a question using fuzzy matching."""
    question_lower = question.lower().strip()

    # Exact match
    for q, answer in KB_RESPONSES.items():
        if q.lower() == question_lower:
            return answer

    # Keyword matching
    keywords_map = {
        "What evidence is required for enhanced due diligence?": ["evidence", "edd", "enhanced due diligence", "required", "document"],
        "What are the STR filing requirements?": ["str", "suspicious transaction", "filing", "report", "goaml", "nafcc"],
        "What triggers enhanced due diligence?": ["trigger", "edd", "enhanced due diligence", "when", "what"],
        "What is the KYC review frequency for high-risk customers?": ["kyc review", "frequency", "high risk", "review period", "how often"],
    }

    best_match = None
    best_score = 0
    for q, keywords in keywords_map.items():
        score = sum(1 for kw in keywords if kw in question_lower)
        if score > best_score:
            best_score = score
            best_match = q

    if best_match and best_score >= 2:
        return KB_RESPONSES[best_match]

    # Generic response
    return {
        "content": f"""Based on the CIMB Compliance Knowledge Base, I found relevant information regarding your question about **{question}**.

The knowledge base contains comprehensive policy documentation covering:
- **AML Policy (CIMB-AML-POL-001)** — Anti-money laundering framework
- **KYC Policy (CIMB-KYC-POL-002)** — Customer identification and verification
- **EDD SOP (CIMB-EDD-SOP-003)** — Enhanced due diligence procedures
- **STR SOP (CIMB-STR-SOP-004)** — Suspicious transaction reporting
- **Evidence Checklist (CIMB-EVD-CHK-005)** — Evidence requirements by case type
- **Regulatory Reporting Guide (CIMB-REG-RPT-007)** — BNM reporting obligations

For more specific information, please try one of the pre-built questions or rephrase your query with more specific keywords related to EDD, STR, KYC, or evidence requirements.""",
        "sources": ["CIMB Compliance Knowledge Base"],
        "confidence": 65,
    }


def render() -> None:
    """Render the KB Assistant page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Demo 1 — Internal Compliance KB</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">📚 Knowledge Base Assistant</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">AI-powered policy assistant with RAG — ask about BNM policies, CIMB procedures, and regulatory requirements</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Initialize chat messages
    if "kb_messages" not in st.session_state:
        st.session_state.kb_messages = []

    if "kb_history" not in st.session_state:
        st.session_state.kb_history = []

    # Layout
    col_main, col_side = st.columns([4, 1])

    with col_side:
        # Settings
        st.markdown(
            f"""
            <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 1px 6px rgba(0,0,0,0.06); margin-bottom: 15px;">
                <div style="font-size: 13px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 10px;">⚙️ Settings</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.selectbox("Policy Category", ["All", "AML/CFT", "KYC", "EDD", "STR", "Reporting", "Evidence"], key="kb_category")
        st.slider("Response Detail", 1, 5, 3, key="kb_detail")
        st.checkbox("Show Citations", value=True, key="kb_citations")
        st.checkbox("Show Confidence", value=True, key="kb_confidence")

        st.markdown("---")

        # Search History
        st.markdown("<div style='font-size: 12px; font-weight: 600; color: #64748b; margin-bottom: 8px;'>Search History</div>", unsafe_allow_html=True)
        if st.session_state.kb_history:
            for i, h in enumerate(reversed(st.session_state.kb_history[-10:])):
                if st.button(h[:35] + "..." if len(h) > 35 else h, key=f"kb_hist_{i}"):
                    answer = get_kb_answer(h)
                    st.session_state.kb_messages.append({"role": "user", "content": h})
                    st.session_state.kb_messages.append({
                        "role": "assistant",
                        "content": answer["content"],
                        "sources": answer["sources"] if st.session_state.kb_citations else None,
                        "confidence": answer["confidence"] if st.session_state.kb_confidence else None,
                    })
                    st.rerun()
        else:
            st.markdown("<div style='font-size: 11px; color: #94a3b8;'>No searches yet</div>", unsafe_allow_html=True)

        # Knowledge Base Status
        st.markdown("---")
        st.markdown("<div style='font-size: 12px; font-weight: 600; color: #64748b; margin-bottom: 8px;'>KB Status</div>", unsafe_allow_html=True)
        kb_files = [f for f in os.listdir(KB_DIR) if f.endswith('.md')]
        st.markdown(
            f"""
            <div style="background: #f0fdf4; border-radius: 8px; padding: 10px; margin-bottom: 6px;">
                <div style="font-size: 11px; color: #16a34a; font-weight: 600;">● {len(kb_files)} Documents Indexed</div>
            </div>
            <div style="background: #f0fdf4; border-radius: 8px; padding: 10px; margin-bottom: 6px;">
                <div style="font-size: 11px; color: #16a34a; font-weight: 600;">● RAG Pipeline Active</div>
            </div>
            <div style="background: #f0fdf4; border-radius: 8px; padding: 10px;">
                <div style="font-size: 11px; color: #16a34a; font-weight: 600;">● Last Updated: 2025-01-15</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_main:
        # Chat interface header
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, {CIMB_DARK} 0%, #16213e 100%);
                border-radius: 12px;
                padding: 18px 22px;
                margin-bottom: 20px;
                display: flex;
                align-items: center;
                gap: 14px;
            ">
                <span style="font-size: 32px;">🤖</span>
                <div>
                    <div style="font-size: 16px; font-weight: 700; color: white;">RegIntel KB Assistant</div>
                    <div style="font-size: 11px; color: {CIMB_GOLD};">Retrieval-Augmented Generation powered by Amazon Bedrock</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Pre-built question buttons
        st.markdown("<div style='font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;'>Quick Questions</div>", unsafe_allow_html=True)
        q_cols = st.columns(2)
        example_questions = [
            "What evidence is required for enhanced due diligence?",
            "What are the STR filing requirements?",
            "What triggers enhanced due diligence?",
            "What is the KYC review frequency for high-risk customers?",
        ]
        for i, q in enumerate(example_questions):
            with q_cols[i % 2]:
                if st.button(q, key=f"kb_q_{i}", use_container_width=True, type="secondary"):
                    if q not in st.session_state.kb_history:
                        st.session_state.kb_history.append(q)
                    answer = get_kb_answer(q)
                    st.session_state.kb_messages.append({"role": "user", "content": q})
                    st.session_state.kb_messages.append({
                        "role": "assistant",
                        "content": answer["content"],
                        "sources": answer["sources"] if st.session_state.get("kb_citations", True) else None,
                        "confidence": answer["confidence"] if st.session_state.get("kb_confidence", True) else None,
                    })
                    st.rerun()

        st.markdown("---")

        # Chat messages display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.kb_messages:
                st.markdown(
                    """
                    <div style="text-align: center; padding: 50px 20px; background: white; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); margin: 20px 0;">
                        <div style="font-size: 40px; margin-bottom: 12px;">📚</div>
                        <div style="font-size: 16px; font-weight: 600; color: #1e293b; margin-bottom: 6px;">Compliance Knowledge Base</div>
                        <div style="font-size: 13px; color: #64748b; margin-bottom: 16px;">Ask questions about CIMB policies, BNM regulations, and compliance procedures.</div>
                        <div style="font-size: 12px; color: #94a3b8;">Select a quick question above or type your own query below.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                for msg in st.session_state.kb_messages:
                    if msg["role"] == "user":
                        st.markdown(
                            f"""
                            <div style="display: flex; gap: 12px; margin-bottom: 16px; animation: fadeIn 0.3s ease;">
                                <div style="width: 36px; height: 36px; border-radius: 50%; background: #f1f5f9; border: 2px solid #cbd5e1; display: flex; align-items: center; justify-content: center; font-size: 16px; flex-shrink: 0;">👤</div>
                                <div style="flex: 1; background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 12px; padding: 12px 16px; font-size: 14px; color: #1e293b;">{msg['content']}</div>
                            </div>
                            <style>@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}</style>
                            """,
                            unsafe_allow_html=True,
                        )
                    else:
                        sources_html = ""
                        if msg.get("sources"):
                            sources_list = " • ".join([f"<code style='background: #f1f5f9; padding: 2px 8px; border-radius: 4px; font-size: 10px; color: #475569;'>{s}</code>" for s in msg["sources"]])
                            sources_html = f"<div style='margin-top: 10px; font-size: 11px; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 8px;'>Sources: {sources_list}</div>"

                        confidence_html = ""
                        if msg.get("confidence") is not None:
                            c = msg["confidence"]
                            c_color = "#16a34a" if c >= 80 else "#f39c12" if c >= 60 else "#e74c3c"
                            confidence_html = f"<div style='margin-top: 8px;'><span style='font-size: 11px; color: {c_color}; font-weight: 600;'>Confidence: {c}%</span></div>"

                        st.markdown(
                            f"""
                            <div style="display: flex; gap: 12px; margin-bottom: 16px; animation: fadeIn 0.3s ease;">
                                <div style="width: 36px; height: 36px; border-radius: 50%; background: #fef2f2; border: 2px solid {CIMB_RED}; display: flex; align-items: center; justify-content: center; font-size: 16px; flex-shrink: 0;">🤖</div>
                                <div style="flex: 1; background: #fef2f2; border: 1px solid {CIMB_RED}; border-radius: 12px; padding: 14px 18px; font-size: 13px; color: #1e293b; line-height: 1.7;">
                                    {msg['content'].replace(chr(10), '<br>')}
                                    {confidence_html}
                                    {sources_html}
                                </div>
                            </div>
                            <style>@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}</style>
                            """,
                            unsafe_allow_html=True,
                        )

        # Chat input
        st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)
        if prompt := st.chat_input("Ask about policies, procedures, or regulations...", key="kb_chat_input"):
            if prompt not in st.session_state.kb_history:
                st.session_state.kb_history.append(prompt)
            answer = get_kb_answer(prompt)
            st.session_state.kb_messages.append({"role": "user", "content": prompt})
            st.session_state.kb_messages.append({
                "role": "assistant",
                "content": answer["content"],
                "sources": answer["sources"] if st.session_state.get("kb_citations", True) else None,
                "confidence": answer["confidence"] if st.session_state.get("kb_confidence", True) else None,
            })
            st.rerun()


if __name__ == "__main__":
    render()
