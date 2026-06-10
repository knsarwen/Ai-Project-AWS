"""Demo 2: Compliance Investigation Console.

Chat-like interface for investigating customers with simulated agent responses
showing risk profiles, transaction anomalies, KYC status, policy references,
evidence checklist, and risk score gauge.
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
DATA_DIR = "/mnt/agents/output/regintel-ai-cimb/data"
KB_DIR = "/mnt/agents/output/regintel-ai-cimb/knowledge_base"


def load_customer_data(customer_id: str) -> dict:
    """Load customer data from CSV."""
    df = pd.read_csv(f"{DATA_DIR}/customers.csv")
    row = df[df['customer_id'] == customer_id]
    if row.empty:
        return None
    return row.iloc[0].to_dict()


def load_kyc_data(customer_id: str) -> pd.DataFrame:
    """Load KYC documents for a customer."""
    df = pd.read_csv(f"{DATA_DIR}/kyc_documents.csv")
    return df[df['customer_id'] == customer_id]


def load_transactions(customer_id: str) -> pd.DataFrame:
    """Load transactions for a customer."""
    df = pd.read_csv(f"{DATA_DIR}/transactions.csv")
    return df[df['customer_id'] == customer_id]


def load_cases(customer_id: str) -> pd.DataFrame:
    """Load cases for a customer."""
    df = pd.read_csv(f"{DATA_DIR}/cases.csv")
    return df[df['customer_id'] == customer_id]


def load_evidence() -> list:
    """Load evidence checklist."""
    with open(f"{DATA_DIR}/evidence_checklist.json") as f:
        return json.load(f)


def compute_risk_score(customer_id: str) -> float:
    """Compute composite risk score (0-100) for a customer."""
    customer = load_customer_data(customer_id)
    if not customer:
        return 0.0

    score = 0.0
    base_risk = {"Low": 20, "Medium": 50, "High": 80, "Critical": 95}
    score += base_risk.get(customer.get("risk_rating", "Low"), 20)

    # KYC factor
    kyc_df = load_kyc_data(customer_id)
    expired_count = len(kyc_df[kyc_df['document_status'] == 'Expired'])
    score += min(expired_count * 5, 20)

    # Transaction factor
    txn_df = load_transactions(customer_id)
    if not txn_df.empty:
        risk_txn = txn_df[txn_df['risk_flags'].apply(lambda x: x != '[]')]
        score += min(len(risk_txn) * 3, 15)

    # PEP/sanctions
    if customer.get("pep_flag"):
        score += 10
    if customer.get("sanctions_flag"):
        score += 25

    return min(score, 100)


def render_customer_profile_card(customer: dict) -> None:
    """Render a customer risk profile card."""
    risk_rating = customer.get("risk_rating", "Unknown")
    risk_colors = {"Low": "#16a34a", "Medium": "#f39c12", "High": "#e74c3c", "Critical": CIMB_RED}
    risk_color = risk_colors.get(risk_rating, "#64748b")

    kyc_status = customer.get("kyc_status", "Unknown")
    kyc_colors = {"Complete": "#16a34a", "Incomplete": "#f39c12", "Expired": CIMB_RED}
    kyc_color = kyc_colors.get(kyc_status, "#64748b")

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 15px;">
                <div>
                    <div style="font-size: 20px; font-weight: 700; color: {CIMB_DARK};">{customer.get('full_name', 'N/A')}</div>
                    <div style="font-size: 12px; color: #64748b; margin-top: 2px;">{customer.get('customer_id', 'N/A')} | {customer.get('nationality', 'N/A')}</div>
                </div>
                <div style="text-align: right;">
                    <span style="display: inline-block; padding: 4px 12px; border-radius: 6px; background: {risk_color}15; border: 1px solid {risk_color}40; color: {risk_color}; font-size: 12px; font-weight: 700;">{risk_rating.upper()} RISK</span>
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 12px;">
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Occupation</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('occupation', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Employer</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('employer_name', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Income Range</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('annual_income_range', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">KYC Status</div>
                    <div style="font-size: 13px; font-weight: 600; color: {kyc_color};">{kyc_status}</div>
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 12px; margin-top: 10px;">
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Segment</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('customer_segment', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">DD Level</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('due_diligence_level', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Onboarded</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('onboarding_date', 'N/A')}</div>
                </div>
                <div style="background: #f8fafc; padding: 10px; border-radius: 8px;">
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Account</div>
                    <div style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{customer.get('account_status', 'N/A')}</div>
                </div>
            </div>
            <div style="display: flex; gap: 15px; margin-top: 12px;">
                <div style="font-size: 11px;">PEP: {'<span style="color: #e74c3c; font-weight: 600;">YES</span>' if customer.get('pep_flag') else '<span style="color: #16a34a;">No</span>'}</div>
                <div style="font-size: 11px;">Sanctions: {'<span style="color: #e74c3c; font-weight: 600;">YES</span>' if customer.get('sanctions_flag') else '<span style="color: #16a34a;">No</span>'}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_anomaly_detection(txn_df: pd.DataFrame) -> None:
    """Render transaction anomaly detection results."""
    if txn_df.empty:
        st.info("No transaction data available.")
        return

    risk_txns = txn_df[txn_df['risk_flags'].apply(lambda x: x != '[]')]
    total = len(txn_df)
    risk_count = len(risk_txns)

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
            <div style="font-size: 16px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">Transaction Anomaly Detection</div>
            <div style="display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 10px; margin-bottom: 15px;">
                <div style="background: #fef2f2; padding: 12px; border-radius: 8px; text-align: center; border: 1px solid #fecaca;">
                    <div style="font-size: 22px; font-weight: 700; color: {CIMB_RED};">{total}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Total Txns</div>
                </div>
                <div style="background: #fef2f2; padding: 12px; border-radius: 8px; text-align: center; border: 1px solid #fecaca;">
                    <div style="font-size: 22px; font-weight: 700; color: #e74c3c;">{risk_count}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Flagged Txns</div>
                </div>
                <div style="background: #f0fdf4; padding: 12px; border-radius: 8px; text-align: center; border: 1px solid #bbf7d0;">
                    <div style="font-size: 22px; font-weight: 700; color: #16a34a;">{total - risk_count}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Clean Txns</div>
                </div>
                <div style="background: #eff6ff; padding: 12px; border-radius: 8px; text-align: center; border: 1px solid #bfdbfe;">
                    <div style="font-size: 22px; font-weight: 700; color: #2563eb;">{txn_df['amount'].sum():,.0f}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Total Volume</div>
                </div>
            </div>
        """,
        unsafe_allow_html=True,
    )

    if not risk_txns.empty:
        st.markdown("<div style='font-size: 12px; font-weight: 600; color: #e74c3c; margin-bottom: 8px;'>⚠️ Flagged Transactions</div>", unsafe_allow_html=True)
        for _, txn in risk_txns.iterrows():
            flags = txn['risk_flags'].replace('["', '').replace('"]', '').replace('"', '')
            st.markdown(
                f"""
                <div style="background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 10px 14px; margin-bottom: 6px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="font-size: 12px; font-weight: 600; color: {CIMB_DARK};">{txn['transaction_id']}</span>
                            <span style="font-size: 11px; color: #64748b; margin-left: 8px;">{txn['transaction_type']} — {txn['counterparty_name']}</span>
                        </div>
                        <div style="text-align: right;">
                            <span style="font-size: 13px; font-weight: 700; color: {CIMB_RED};">{txn['amount']:,.2f} {txn['currency']}</span>
                        </div>
                    </div>
                    <div style="margin-top: 4px;">
                        <span style="font-size: 10px; background: #fecaca; color: #dc2626; padding: 2px 8px; border-radius: 4px;">{flags}</span>
                        <span style="font-size: 10px; color: #94a3b8; margin-left: 8px;">{txn['counterparty_country']}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)


def render_kyc_status(kyc_df: pd.DataFrame) -> None:
    """Render KYC document status with badges."""
    if kyc_df.empty:
        st.info("No KYC documents found.")
        return

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
            <div style="font-size: 16px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">KYC Document Status</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for _, doc in kyc_df.iterrows():
        status = doc['document_status']
        if status == 'Expired':
            color = CIMB_RED
            bg = "#fef2f2"
            border = "#fecaca"
        elif status == 'Valid':
            color = "#16a34a"
            bg = "#f0fdf4"
            border = "#bbf7d0"
        else:
            color = "#f39c12"
            bg = "#fefce8"
            border = "#fde68a"

        st.markdown(
            f"""
            <div style="background: {bg}; border: 1px solid {border}; border-radius: 8px; padding: 12px 16px; margin-bottom: 6px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-size: 13px; font-weight: 600; color: {CIMB_DARK};">{doc['document_type'].replace('_', ' ')}</span>
                        <span style="font-size: 10px; background: {color}20; color: {color}; padding: 2px 8px; border-radius: 4px; margin-left: 8px; font-weight: 600;">{status.upper()}</span>
                    </div>
                    <div style="font-size: 11px; color: #64748b;">
                        Exp: {doc['expiry_date']}
                    </div>
                </div>
                <div style="font-size: 10px; color: #94a3b8; margin-top: 4px;">
                    Verified: {doc['last_verified_date']} via {doc['verification_method']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_policy_references() -> None:
    """Render expandable policy reference sections."""
    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
            <div style="font-size: 16px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">Relevant Policy References</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    policies = [
        ("AML Policy (CIMB-AML-POL-001)", "Section 4.2 — Enhanced Due Diligence triggers for high-risk customers. Requires senior officer approval for PEP accounts. Mandatory ongoing monitoring at 6-month intervals.", "aml_policy.md"),
        ("KYC Policy (CIMB-KYC-POL-002)", "Article 3.1 — Customer identification and verification. Expired documents must be renewed within 30 days. Non-compliance triggers account restriction.", "kyc_policy.md"),
        ("STR SOP (CIMB-STR-SOP-004)", "Section 2.3 — Suspicious transaction reporting thresholds. Wire transfers exceeding RM 50,000 to high-risk jurisdictions require enhanced scrutiny.", "str_sop.md"),
        ("EDD SOP (CIMB-EDD-SOP-003)", "Section 2.1 — EDD mandatory for: (a) PEPs, (b) High-risk jurisdictions, (c) Complex ownership structures. Evidence must include source of wealth documentation.", "edd_sop.md"),
    ]

    for title, content, source in policies:
        with st.expander(f"📖 {title}"):
            st.markdown(f"{content}")
            st.markdown(f"<div style='font-size: 10px; color: #94a3b8; margin-top: 5px;'>Source: {KB_DIR}/{source}</div>", unsafe_allow_html=True)


def render_evidence_section(case_type: str = "AML_Alert") -> None:
    """Render evidence checklist with progress bar."""
    evidence_items = load_evidence()
    filtered = [e for e in evidence_items if e.get("case_type") == case_type]
    if not filtered:
        filtered = evidence_items[:10]

    total = len(filtered)
    available = sum(1 for e in filtered if e.get("availability_status") in ["Available", "Complete"])
    pending = sum(1 for e in filtered if e.get("availability_status") == "Pending")
    missing = sum(1 for e in filtered if e.get("availability_status") in ["Missing", "Incomplete"])
    pct = (available / total * 100) if total else 0

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
            <div style="font-size: 16px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">Evidence Checklist</div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px;">
                <div style="background: #f0fdf4; padding: 10px; border-radius: 6px; text-align: center;">
                    <div style="font-size: 18px; font-weight: 700; color: #16a34a;">{available}</div>
                    <div style="font-size: 10px; color: #64748b;">Available</div>
                </div>
                <div style="background: #fefce8; padding: 10px; border-radius: 6px; text-align: center;">
                    <div style="font-size: 18px; font-weight: 700; color: #ca8a04;">{pending}</div>
                    <div style="font-size: 10px; color: #64748b;">Pending</div>
                </div>
                <div style="background: #fef2f2; padding: 10px; border-radius: 6px; text-align: center;">
                    <div style="font-size: 18px; font-weight: 700; color: {CIMB_RED};">{missing}</div>
                    <div style="font-size: 10px; color: #64748b;">Missing</div>
                </div>
                <div style="background: #eff6ff; padding: 10px; border-radius: 6px; text-align: center;">
                    <div style="font-size: 18px; font-weight: 700; color: #2563eb;">{total}</div>
                    <div style="font-size: 10px; color: #64748b;">Total</div>
                </div>
            </div>
            <div style="margin-bottom: 15px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <span style="font-size: 11px; color: #64748b;">Progress</span>
                    <span style="font-size: 11px; font-weight: 600; color: {'#16a34a' if pct >= 80 else '#f39c12'}">{pct:.0f}%</span>
                </div>
                <div style="width: 100%; height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden;">
                    <div style="width: {pct}%; height: 100%; background: {'#16a34a' if pct >= 80 else '#f39c12'}; border-radius: 4px;"></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for item in filtered:
        ev_type = item.get("evidence_type", "Unknown").replace("_", " ")
        status = item.get("availability_status", "Unknown")
        mandatory = item.get("mandatory_flag", False)

        if status == "Available":
            icon, color = "✅", "#16a34a"
        elif status == "Pending":
            icon, color = "⏳", "#f39c12"
        elif status == "Missing":
            icon, color = "❌", CIMB_RED
        else:
            icon, color = "➖", "#94a3b8"

        mand_badge = "<span style='background: #fecaca; color: #dc2626; padding: 1px 6px; border-radius: 3px; font-size: 9px; font-weight: 600; margin-left: 6px;'>MANDATORY</span>" if mandatory else ""

        st.markdown(
            f"""
            <div style="display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px solid #f1f5f9;">
                <div>
                    <span style="color: {color};">{icon}</span>
                    <span style="font-size: 12px; color: {CIMB_DARK}; margin-left: 4px;">{ev_type}</span>
                    {mand_badge}
                </div>
                <span style="font-size: 11px; color: {color}; font-weight: 500;">{status}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_risk_gauge(score: float) -> None:
    """Render a risk score gauge."""
    pct = min(score, 100)
    if pct >= 80:
        color = CIMB_RED
        label = "CRITICAL"
    elif pct >= 60:
        color = "#e74c3c"
        label = "HIGH"
    elif pct >= 40:
        color = "#f39c12"
        label = "MEDIUM"
    else:
        color = "#16a34a"
        label = "LOW"

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); text-align: center;">
            <div style="font-size: 14px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">Composite Risk Score</div>
            <div style="width: 140px; height: 140px; margin: 0 auto; border-radius: 50%; background: conic-gradient({color} {pct * 3.6}deg, #e2e8f0 0deg); display: flex; align-items: center; justify-content: center; position: relative;">
                <div style="width: 110px; height: 110px; border-radius: 50%; background: white; display: flex; flex-direction: column; align-items: center; justify-content: center;">
                    <div style="font-size: 32px; font-weight: 800; color: {color};">{pct:.0f}</div>
                    <div style="font-size: 10px; color: #64748b;">/ 100</div>
                </div>
            </div>
            <div style="margin-top: 12px; display: inline-block; padding: 4px 16px; border-radius: 20px; background: {color}15; border: 1px solid {color}40; color: {color}; font-size: 14px; font-weight: 700;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def generate_investigation_response(customer_id: str) -> dict:
    """Generate a simulated agent investigation response."""
    customer = load_customer_data(customer_id)
    kyc_df = load_kyc_data(customer_id)
    txn_df = load_transactions(customer_id)
    score = compute_risk_score(customer_id)

    expired_docs = kyc_df[kyc_df['document_status'] == 'Expired'] if not kyc_df.empty else pd.DataFrame()
    expired_list = ", ".join(expired_docs['document_type'].tolist()) if not expired_docs.empty else "None"

    risk_txns = txn_df[txn_df['risk_flags'].apply(lambda x: x != '[]')] if not txn_df.empty else pd.DataFrame()

    content = f"""
**Investigation Complete for {customer.get('full_name', customer_id)}**

**Findings Summary:**
- **Customer Risk Rating:** {customer.get('risk_rating', 'N/A')} ({customer.get('due_diligence_level', 'N/A')})
- **Expired KYC Documents:** {len(expired_docs)} document(s) — {expired_list}
- **Flagged Transactions:** {len(risk_txns)} of {len(txn_df)} total transactions
- **PEP Status:** {'Flagged' if customer.get('pep_flag') else 'Not a PEP'}
- **Sanctions Match:** {'MATCH FOUND' if customer.get('sanctions_flag') else 'No match'}

**Key Risk Indicators:**
1. Customer has **{len(expired_docs)} expired KYC document(s)** requiring immediate renewal
2. **{len(risk_txns)} transactions** triggered risk flags (high amount, high-risk countries)
3. Transactions involving **{txn_df['counterparty_country'].nunique() if not txn_df.empty else 0} countries** including high-risk jurisdictions
4. Total transaction volume: **{txn_df['amount'].sum():,.2f}** across multiple currencies

**Recommended Actions:**
- Initiate Enhanced Due Diligence review
- Request updated KYC documentation within 14 days
- File STR if suspicious patterns confirmed
- Escalate to Compliance Officer for approval
"""
    return {
        "content": content,
        "customer": customer,
        "kyc_df": kyc_df,
        "txn_df": txn_df,
        "score": score,
    }


# ---------------------------------------------------------------------------
# Main Render Function
# ---------------------------------------------------------------------------
def render() -> None:
    """Render the Investigation Console page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Demo 2 — Compliance Investigation</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">🔍 Investigation Console</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">AI-powered customer investigation with multi-agent orchestration</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Investigation input
    col1, col2 = st.columns([3, 1])
    with col1:
        search_query = st.text_input(
            "Search Customer",
            value="Investigate customer C-104",
            placeholder="Enter 'Investigate customer C-XXX'...",
            key="investigation_search",
        )
    with col2:
        investigation_type = st.selectbox(
            "Investigation Type",
            ["Transaction Monitoring", "KYC Review", "Sanctions Screening", "Adverse Media", "Comprehensive"],
            key="investigation_type",
        )

    # Parse customer ID from query
    customer_id = "C-104"
    if "C-" in search_query:
        import re
        match = re.search(r'C-\d+', search_query)
        if match:
            customer_id = match.group(0)

    st.session_state.selected_customer_id = customer_id

    # Initialize investigation messages
    if "investigation_messages" not in st.session_state:
        st.session_state.investigation_messages = []

    # Investigate button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 4])
    with col_btn1:
        if st.button("🔍 Start Investigation", type="primary", use_container_width=True):
            result = generate_investigation_response(customer_id)
            st.session_state.investigation_result = result
            st.session_state.investigation_messages.append({
                "role": "user",
                "content": f"Investigate customer {customer_id}",
            })
            st.session_state.investigation_messages.append({
                "role": "assistant",
                "content": result["content"],
            })
            st.rerun()
    with col_btn2:
        if st.button("🗑️ Clear", type="secondary", use_container_width=True):
            st.session_state.investigation_messages = []
            st.session_state.investigation_result = None
            st.rerun()

    st.markdown("---")

    # Display investigation results
    if hasattr(st.session_state, 'investigation_result') and st.session_state.investigation_result:
        result = st.session_state.investigation_result

        # Chat history
        for msg in st.session_state.investigation_messages:
            if msg["role"] == "user":
                st.markdown(
                    f"""
                    <div style="display: flex; gap: 10px; margin-bottom: 12px;">
                        <div style="width: 32px; height: 32px; border-radius: 50%; background: #f1f5f9; border: 2px solid #cbd5e1; display: flex; align-items: center; justify-content: center; font-size: 14px;">👤</div>
                        <div style="flex: 1; background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 10px; padding: 10px 14px; font-size: 13px; color: #1e293b;">{msg['content']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div style="display: flex; gap: 10px; margin-bottom: 12px;">
                        <div style="width: 32px; height: 32px; border-radius: 50%; background: #fef2f2; border: 2px solid {CIMB_RED}; display: flex; align-items: center; justify-content: center; font-size: 14px;">🤖</div>
                        <div style="flex: 1; background: #fef2f2; border: 1px solid {CIMB_RED}; border-radius: 10px; padding: 12px 16px; font-size: 13px; color: #1e293b; line-height: 1.6;">{msg['content']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        # Dashboard layout
        col_left, col_right = st.columns([3, 1])

        with col_left:
            # Customer Profile
            if result.get("customer"):
                render_customer_profile_card(result["customer"])

            # Tabs for different sections
            tab1, tab2, tab3, tab4 = st.tabs(["💰 Transactions", "📎 KYC Documents", "📖 Policy References", "📋 Evidence"])

            with tab1:
                if result.get("txn_df") is not None:
                    render_anomaly_detection(result["txn_df"])
                    st.markdown("#### All Transactions")
                    display_df = result["txn_df"][['transaction_id', 'timestamp', 'transaction_type', 'amount', 'currency', 'counterparty_country', 'status', 'risk_flags']].copy()
                    display_df['risk_flags'] = display_df['risk_flags'].str.replace('["', '').str.replace('"]', '').str.replace('"', '')
                    st.dataframe(display_df, use_container_width=True, hide_index=True)

            with tab2:
                if result.get("kyc_df") is not None:
                    render_kyc_status(result["kyc_df"])

            with tab3:
                render_policy_references()

            with tab4:
                render_evidence_section()

        with col_right:
            # Risk Score Gauge
            render_risk_gauge(result["score"])

            st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

            # Quick Actions
            st.markdown(
                f"""
                <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08);">
                    <div style="font-size: 13px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 10px;">Actions</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("📋 Create Case", type="primary", use_container_width=True):
                st.success(f"Case created for {customer_id}! Case ID: CASE-{customer_id.replace('C-', '')}-2025")
            if st.button("📝 Generate STR Draft", use_container_width=True):
                st.info("STR Draft generated. Redirecting to Reporting Workspace...")
            if st.button("⬆️ Escalate to Officer", use_container_width=True):
                st.warning("Case escalated to Compliance Officer for review.")
            if st.button("📧 Request Evidence", use_container_width=True):
                st.info("Evidence request sent to customer.")

            # Agent Activity Log
            st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)
            st.markdown(
                f"""
                <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08);">
                    <div style="font-size: 13px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 10px;">Agent Orchestration</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> Coordinator Agent — dispatched</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> Transaction Monitor — analyzed</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> KYC Review Agent — validated</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> Policy RAG Agent — referenced</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> Evidence Validator — checked</div>
                    <div style="font-size: 11px; margin-bottom: 6px;"><span style="color: #16a34a;">✅</span> Risk Engine — scored</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    else:
        # Show prompt to start investigation
        st.markdown(
            """
            <div style="text-align: center; padding: 60px 20px; background: white; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06);">
                <div style="font-size: 48px; margin-bottom: 16px;">🔍</div>
                <div style="font-size: 18px; font-weight: 700; color: #1e293b; margin-bottom: 8px;">Start an Investigation</div>
                <div style="font-size: 13px; color: #64748b; margin-bottom: 20px;">Enter a customer ID and click "Start Investigation" to begin the AI-powered analysis.</div>
                <div style="font-size: 12px; color: #94a3b8;">Try investigating <strong>customer C-104</strong> — our demo case with expired KYC, high-risk transactions, and multiple risk indicators.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# Run if called directly
if __name__ == "__main__":
    render()
