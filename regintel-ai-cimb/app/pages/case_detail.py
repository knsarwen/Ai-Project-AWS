"""Case Detail View page.

Comprehensive case view with customer profile, transaction timeline,
KYC document status, evidence checklist, policy references, audit trail,
risk gauge, and action buttons.
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
DATA_DIR = "/mnt/agents/output/regintel-ai-cimb/data"
KB_DIR = "/mnt/agents/output/regintel-ai-cimb/knowledge_base"


def load_all_data():
    """Load all data files."""
    cases = pd.read_csv(f"{DATA_DIR}/cases.csv")
    customers = pd.read_csv(f"{DATA_DIR}/customers.csv")
    transactions = pd.read_csv(f"{DATA_DIR}/transactions.csv")
    kyc = pd.read_csv(f"{DATA_DIR}/kyc_documents.csv")
    audit = pd.read_csv(f"{DATA_DIR}/audit_logs.csv")
    with open(f"{DATA_DIR}/evidence_checklist.json") as f:
        evidence = json.load(f)
    return cases, customers, transactions, kyc, audit, evidence


def render() -> None:
    """Render the Case Detail page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Case Management</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">📋 Case Detail View</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cases_df, customers_df, transactions_df, kyc_df, audit_df, evidence = load_all_data()

    # Case selector
    case_options = [f"{row['case_id']} — {row['customer_id']} ({row['case_type'].replace('_', ' ')})" for _, row in cases_df.iterrows()]
    selected = st.selectbox("Select Case", case_options, key="case_detail_selector")
    selected_case_id = selected.split(" — ")[0]

    case = cases_df[cases_df['case_id'] == selected_case_id].iloc[0].to_dict() if not cases_df[cases_df['case_id'] == selected_case_id].empty else None
    if not case:
        st.error("Case not found.")
        return

    customer_id = case['customer_id']
    customer = customers_df[customers_df['customer_id'] == customer_id].iloc[0].to_dict() if not customers_df[customers_df['customer_id'] == customer_id].empty else {}
    case_txns = transactions_df[transactions_df['customer_id'] == customer_id]
    case_kyc = kyc_df[kyc_df['customer_id'] == customer_id]
    case_audit = audit_df[audit_df['case_id'] == selected_case_id]
    case_evidence = [e for e in evidence if e.get('case_type') == case.get('case_type', '')]
    if not case_evidence:
        case_evidence = evidence[:8]

    # Case Header
    severity = case.get('severity', 'Medium')
    sev_colors = {"Critical": CIMB_RED, "High": "#e74c3c", "Medium": "#f39c12", "Low": "#16a34a"}
    sev_color = sev_colors.get(severity, "#64748b")

    status = case.get('status', 'Open')
    status_colors = {"Open": "#2563eb", "In_Progress": "#f39c12", "Escalated": CIMB_RED, "Closed": "#16a34a", "Pending_Approval": CIMB_GOLD}
    status_color = status_colors.get(status, "#64748b")

    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px;">
                <div>
                    <div style="font-size: 22px; font-weight: 800; color: {CIMB_DARK};">{case['case_id']}</div>
                    <div style="font-size: 13px; color: #64748b; margin-top: 4px;">{case.get('description', '')[:120]}{'...' if len(case.get('description', '')) > 120 else ''}</div>
                </div>
                <div style="display: flex; gap: 8px;">
                    <span style="display: inline-block; padding: 4px 14px; border-radius: 6px; background: {sev_color}15; border: 1px solid {sev_color}40; color: {sev_color}; font-size: 12px; font-weight: 700;">{severity.upper()}</span>
                    <span style="display: inline-block; padding: 4px 14px; border-radius: 6px; background: {status_color}15; border: 1px solid {status_color}40; color: {status_color}; font-size: 12px; font-weight: 700;">{status.replace('_', ' ').upper()}</span>
                </div>
            </div>
            <div style="display: flex; gap: 20px; margin-top: 12px; flex-wrap: wrap;">
                <span style="font-size: 12px; color: #64748b;">👤 Owner: <strong style="color: {CIMB_DARK};">{case.get('owner', 'Unassigned')}</strong></span>
                <span style="font-size: 12px; color: #64748b;">🎯 Risk Score: <strong style="color: {sev_color};">{case.get('risk_score', 'N/A')}</strong></span>
                <span style="font-size: 12px; color: #64748b;">📅 Created: <strong>{case.get('created_at', 'N/A')}</strong></span>
                <span style="font-size: 12px; color: #64748b;">⏰ Due: <strong>{case.get('due_date', 'N/A')}</strong></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Top metrics + risk gauge
    m_col1, m_col2, m_col3, m_risk = st.columns([1, 1, 1, 1])
    with m_col1:
        st.markdown(f"<div style='background: white; border-radius: 10px; padding: 16px; text-align: center; box-shadow: 0 1px 6px rgba(0,0,0,0.06);'><div style='font-size: 24px; font-weight: 700; color: {CIMB_DARK};'>{len(case_txns)}</div><div style='font-size: 10px; color: #64748b; text-transform: uppercase;'>Transactions</div></div>", unsafe_allow_html=True)
    with m_col2:
        st.markdown(f"<div style='background: white; border-radius: 10px; padding: 16px; text-align: center; box-shadow: 0 1px 6px rgba(0,0,0,0.06);'><div style='font-size: 24px; font-weight: 700; color: {CIMB_RED};'>{len(case_kyc[case_kyc['document_status'] == 'Expired'])}</div><div style='font-size: 10px; color: #64748b; text-transform: uppercase;'>Expired KYC</div></div>", unsafe_allow_html=True)
    with m_col3:
        st.markdown(f"<div style='background: white; border-radius: 10px; padding: 16px; text-align: center; box-shadow: 0 1px 6px rgba(0,0,0,0.06);'><div style='font-size: 24px; font-weight: 700; color: #f39c12;'>{len(case_audit)}</div><div style='font-size: 10px; color: #64748b; text-transform: uppercase;'>Audit Events</div></div>", unsafe_allow_html=True)
    with m_risk:
        risk_score = float(case.get('risk_score', 50))
        pct = min(risk_score, 100)
        color = CIMB_RED if pct >= 80 else "#e74c3c" if pct >= 60 else "#f39c12" if pct >= 40 else "#16a34a"
        st.markdown(
            f"""
            <div style="background: white; border-radius: 10px; padding: 12px; text-align: center; box-shadow: 0 1px 6px rgba(0,0,0,0.06);">
                <div style="font-size: 11px; color: #64748b; text-transform: uppercase; margin-bottom: 4px;">Risk Score</div>
                <div style="font-size: 24px; font-weight: 800; color: {color};">{pct:.0f}</div>
                <div style="width: 100%; height: 6px; background: #e2e8f0; border-radius: 3px; margin-top: 4px;">
                    <div style="width: {pct}%; height: 100%; background: {color}; border-radius: 3px;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

    # Main tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["👤 Customer Profile", "💰 Transactions", "📎 KYC Documents", "📋 Evidence", "📖 Policies", "📋 Audit Trail"])

    with tab1:
        if customer:
            col_l, col_r = st.columns([3, 1])
            with col_l:
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08);">
                        <div style="font-size: 18px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 15px;">{customer.get('full_name', 'N/A')}</div>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Customer ID</div><div style="font-size: 13px; font-weight: 600;">{customer.get('customer_id', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Nationality</div><div style="font-size: 13px; font-weight: 600;">{customer.get('nationality', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Occupation</div><div style="font-size: 13px; font-weight: 600;">{customer.get('occupation', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Employer</div><div style="font-size: 13px; font-weight: 600;">{customer.get('employer_name', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Income Range</div><div style="font-size: 13px; font-weight: 600;">{customer.get('annual_income_range', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Segment</div><div style="font-size: 13px; font-weight: 600;">{customer.get('customer_segment', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">DD Level</div><div style="font-size: 13px; font-weight: 600;">{customer.get('due_diligence_level', 'N/A')}</div></div>
                            <div><div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Account Status</div><div style="font-size: 13px; font-weight: 600;">{customer.get('account_status', 'N/A')}</div></div>
                        </div>
                        <div style="margin-top: 12px;">
                            <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Address / ID</div>
                            <div style="font-size: 12px; color: {CIMB_DARK};">{customer.get('id_type', 'N/A')}: {customer.get('id_number', 'N/A')}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with col_r:
                risk = customer.get('risk_rating', 'Low')
                risk_c = {"Low": "#16a34a", "Medium": "#f39c12", "High": "#e74c3c"}.get(risk, "#64748b")
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); text-align: center; margin-bottom: 12px;">
                        <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Risk Rating</div>
                        <div style="font-size: 20px; font-weight: 700; color: {risk_c}; margin-top: 4px;">{risk}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); text-align: center; margin-bottom: 12px;">
                        <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">KYC Status</div>
                        <div style="font-size: 14px; font-weight: 600; color: {CIMB_DARK}; margin-top: 4px;">{customer.get('kyc_status', 'N/A')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                pep_color = "#e74c3c" if customer.get('pep_flag') else "#16a34a"
                sanc_color = "#e74c3c" if customer.get('sanctions_flag') else "#16a34a"
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); text-align: center;">
                        <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Screening</div>
                        <div style="font-size: 12px; margin-top: 6px;">PEP: <strong style="color: {pep_color};">{'YES' if customer.get('pep_flag') else 'No'}</strong></div>
                        <div style="font-size: 12px; margin-top: 2px;">Sanctions: <strong style="color: {sanc_color};">{'MATCH' if customer.get('sanctions_flag') else 'No Match'}</strong></div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.warning("Customer data not found.")

    with tab2:
        if not case_txns.empty:
            st.markdown(f"**{len(case_txns)} transactions** totaling **{case_txns['amount'].sum():,.2f}** across **{case_txns['currency'].nunique()}** currencies")

            # Timeline
            st.markdown("#### Transaction Timeline")
            display_txns = case_txns.sort_values('timestamp')
            for _, txn in display_txns.iterrows():
                flags = txn['risk_flags'].replace('["', '').replace('"]', '').replace('"', '')
                is_risky = flags != ''
                flag_html = f"<span style='font-size: 10px; background: #fecaca; color: #dc2626; padding: 2px 8px; border-radius: 4px; margin-left: 8px;'>{flags}</span>" if is_risky else ""
                border_color = CIMB_RED if is_risky else "#e2e8f0"
                st.markdown(
                    f"""
                    <div style="background: white; border-left: 3px solid {border_color}; padding: 10px 14px; margin-bottom: 6px; border-radius: 0 8px 8px 0; box-shadow: 0 1px 4px rgba(0,0,0,0.04);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <span style="font-size: 12px; font-weight: 600; color: {CIMB_DARK};">{txn['transaction_type']}</span>
                                <span style="font-size: 10px; color: #64748b; margin-left: 6px;">{txn['timestamp'][:10]}</span>
                                {flag_html}
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 14px; font-weight: 700; color: {CIMB_RED if is_risky else CIMB_DARK};">{txn['amount']:,.2f} {txn['currency']}</div>
                                <div style="font-size: 10px; color: #64748b;">{txn['counterparty_name'][:25]} — {txn['counterparty_country']}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Transaction table
            st.markdown("#### Transaction Details")
            show_df = case_txns[['transaction_id', 'timestamp', 'transaction_type', 'amount', 'currency', 'counterparty_name', 'counterparty_country', 'channel', 'status', 'risk_flags']].copy()
            show_df['risk_flags'] = show_df['risk_flags'].str.replace('["', '').str.replace('"]', '').str.replace('"', '')
            st.dataframe(show_df, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions found for this customer.")

    with tab3:
        if not case_kyc.empty:
            st.markdown(f"**{len(case_kyc)} KYC documents** on file")

            kyc_cols = st.columns(min(len(case_kyc), 4))
            for i, (_, doc) in enumerate(case_kyc.iterrows()):
                status = doc['document_status']
                if status == 'Expired':
                    color, bg, icon = CIMB_RED, "#fef2f2", "❌"
                elif status == 'Valid':
                    color, bg, icon = "#16a34a", "#f0fdf4", "✅"
                else:
                    color, bg, icon = "#f39c12", "#fefce8", "⚠️"

                with kyc_cols[i % 4]:
                    st.markdown(
                        f"""
                        <div style="background: {bg}; border-radius: 10px; padding: 14px; border: 1px solid {color}30; margin-bottom: 10px;">
                            <div style="font-size: 20px; margin-bottom: 6px;">{icon}</div>
                            <div style="font-size: 12px; font-weight: 600; color: {CIMB_DARK};">{doc['document_type'].replace('_', ' ')}</div>
                            <div style="font-size: 11px; color: {color}; font-weight: 600; margin-top: 2px;">{status}</div>
                            <div style="font-size: 10px; color: #94a3b8; margin-top: 4px;">Exp: {doc['expiry_date']}</div>
                            <div style="font-size: 10px; color: #94a3b8;">Verified: {doc['last_verified_date']}</div>
                            <div style="font-size: 10px; color: #94a3b8;">Via: {doc['verification_method']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("No KYC documents found.")

    with tab4:
        # Evidence completeness
        total_ev = len(case_evidence)
        available = sum(1 for e in case_evidence if e.get('availability_status') in ['Available', 'Complete'])
        pending = sum(1 for e in case_evidence if e.get('availability_status') == 'Pending')
        missing = sum(1 for e in case_evidence if e.get('availability_status') in ['Missing', 'Incomplete'])
        pct = (available / total_ev * 100) if total_ev else 0

        st.markdown(
            f"""
            <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-bottom: 15px;">
                <div style="font-size: 16px; font-weight: 700; color: {CIMB_DARK}; margin-bottom: 12px;">Evidence Completeness</div>
                <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 12px;">
                    <div style="background: #f0fdf4; padding: 10px; border-radius: 8px; text-align: center;"><div style="font-size: 20px; font-weight: 700; color: #16a34a;">{available}</div><div style="font-size: 10px; color: #64748b;">Available</div></div>
                    <div style="background: #fefce8; padding: 10px; border-radius: 8px; text-align: center;"><div style="font-size: 20px; font-weight: 700; color: #ca8a04;">{pending}</div><div style="font-size: 10px; color: #64748b;">Pending</div></div>
                    <div style="background: #fef2f2; padding: 10px; border-radius: 8px; text-align: center;"><div style="font-size: 20px; font-weight: 700; color: {CIMB_RED};">{missing}</div><div style="font-size: 10px; color: #64748b;">Missing</div></div>
                    <div style="background: #eff6ff; padding: 10px; border-radius: 8px; text-align: center;"><div style="font-size: 20px; font-weight: 700; color: #2563eb;">{total_ev}</div><div style="font-size: 10px; color: #64748b;">Total</div></div>
                </div>
                <div style="width: 100%; height: 10px; background: #e2e8f0; border-radius: 5px; overflow: hidden;">
                    <div style="width: {pct}%; height: 100%; background: {'#16a34a' if pct >= 80 else '#f39c12'}; border-radius: 5px;"></div>
                </div>
                <div style="text-align: right; font-size: 11px; color: {'#16a34a' if pct >= 80 else '#f39c12'}; font-weight: 600; margin-top: 4px;">{pct:.0f}% Complete</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Checklist with checkboxes
        st.markdown("#### Evidence Checklist")
        for i, item in enumerate(case_evidence):
            ev_type = item.get('evidence_type', 'Unknown').replace('_', ' ')
            status = item.get('availability_status', 'Unknown')
            mandatory = item.get('mandatory_flag', False)
            checked = status in ['Available', 'Complete']

            col_cb, col_info = st.columns([1, 6])
            with col_cb:
                st.checkbox("", value=checked, key=f"ev_{selected_case_id}_{i}", disabled=True)
            with col_info:
                mand_tag = "<span style='background: #fecaca; color: #dc2626; padding: 1px 6px; border-radius: 3px; font-size: 9px; font-weight: 600; margin-left: 6px;'>MANDATORY</span>" if mandatory else ""
                status_color = {"Available": "#16a34a", "Complete": "#16a34a", "Pending": "#f39c12", "Missing": CIMB_RED, "Incomplete": CIMB_RED}.get(status, "#64748b")
                st.markdown(f"**{ev_type}**{mand_tag} — <span style='color: {status_color}; font-size: 12px;'>{status}</span>", unsafe_allow_html=True)

    with tab5:
        policies = [
            ("AML Policy (CIMB-AML-POL-001 v4.2)", "Anti-Money Laundering framework — customer due diligence, risk classification, and suspicious transaction reporting obligations under AMLA 2001 and BNM guidelines."),
            ("KYC Policy (CIMB-KYC-POL-002 v3.8)", "Know Your Customer standards — identification, verification, ongoing monitoring, and beneficial ownership requirements for all customer relationships."),
            ("EDD SOP (CIMB-EDD-SOP-003 v4.0)", "Enhanced Due Diligence procedures — triggers, evidence requirements, approval hierarchy, and ongoing monitoring for high-risk categories including PEPs."),
            ("STR SOP (CIMB-STR-SOP-004 v5.1)", "Suspicious Transaction Review — detection, investigation, evaluation, reporting, and post-reporting management under AMLA 2001 Section 14A."),
            ("Evidence Checklist (CIMB-EVD-CHK-005 v3.5)", "Standardized evidence framework — mandatory and optional evidence types, source systems, validation criteria by case category."),
        ]
        for title, desc in policies:
            with st.expander(f"📖 {title}"):
                st.markdown(desc)
                st.markdown(f"<div style='font-size: 10px; color: #94a3b8;'>Source: {KB_DIR}</div>", unsafe_allow_html=True)

    with tab6:
        if not case_audit.empty:
            st.markdown(f"**{len(case_audit)} audit events** for this case")
            case_audit_sorted = case_audit.sort_values('timestamp', ascending=False)
            for _, ev in case_audit_sorted.iterrows():
                actor_icon = "🤖" if ev['actor_type'] == 'Agent' else "👤" if ev['actor_type'] == 'Human' else "⚙️"
                st.markdown(
                    f"""
                    <div style="background: white; border-radius: 8px; padding: 12px 16px; margin-bottom: 6px; box-shadow: 0 1px 4px rgba(0,0,0,0.04);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <span style="font-size: 14px;">{actor_icon}</span>
                                <span style="font-size: 12px; font-weight: 600; color: {CIMB_DARK}; margin-left: 6px;">{ev['action'].replace('_', ' ')}</span>
                            </div>
                            <span style="font-size: 10px; color: #94a3b8;">{ev['timestamp']}</span>
                        </div>
                        <div style="font-size: 11px; color: #64748b; margin-top: 4px; padding-left: 26px;">{ev['details']}</div>
                        <div style="font-size: 10px; color: #94a3b8; margin-top: 2px; padding-left: 26px;">Ref: {ev['evidence_reference']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No audit events for this case.")

    # Action buttons
    st.markdown("---")
    st.markdown("### Actions")
    a_col1, a_col2, a_col3, a_col4, a_col5 = st.columns(5)
    with a_col1:
        if st.button("📧 Request Evidence", use_container_width=True):
            st.success("Evidence request notification sent.")
    with a_col2:
        if st.button("📝 Generate Report", use_container_width=True):
            st.info("Report generation initiated...")
    with a_col3:
        if st.button("⬆️ Escalate", use_container_width=True, type="primary"):
            st.warning("Case escalated to senior compliance officer.")
    with a_col4:
        if st.button("✅ Approve", use_container_width=True):
            if case.get('severity') in ['Critical', 'High']:
                st.error("Critical/High severity cases require dual approval.")
            else:
                st.success("Case approved and closed.")
    with a_col5:
        if st.button("❌ Reject", use_container_width=True):
            st.error("Case rejected. Reason required for rejection.")

    # Report Preview
    st.markdown("---")
    with st.expander("📝 Report Preview"):
        report_md = f"""# Investigation Report

**Case ID:** {case['case_id']}
**Customer:** {customer.get('full_name', 'N/A')} ({customer_id})
**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Investigator:** {st.session_state.get('user_role', 'Compliance Analyst')}
**Status:** {case.get('status', 'N/A')}

## Executive Summary
{case.get('description', 'No description available.')}

## Customer Profile
- **Name:** {customer.get('full_name', 'N/A')}
- **Risk Rating:** {customer.get('risk_rating', 'N/A')}
- **Occupation:** {customer.get('occupation', 'N/A')}
- **Employer:** {customer.get('employer_name', 'N/A')}
- **Income Range:** {customer.get('annual_income_range', 'N/A')}
- **PEP Status:** {'Yes' if customer.get('pep_flag') else 'No'}
- **Sanctions Match:** {'Yes' if customer.get('sanctions_flag') else 'No'}

## Risk Assessment
- **Overall Risk Score:** {case.get('risk_score', 'N/A')}/100
- **Severity:** {case.get('severity', 'N/A')}
- **Root Cause:** {case.get('root_cause', 'N/A')}

## Findings
- **Transactions Reviewed:** {len(case_txns)}
- **Flagged Transactions:** {len(case_txns[case_txns['risk_flags'].apply(lambda x: x != '[]')]) if not case_txns.empty else 0}
- **Expired KYC Documents:** {len(case_kyc[case_kyc['document_status'] == 'Expired']) if not case_kyc.empty else 0}
- **Evidence Completeness:** {pct:.0f}%

## Recommendation
{case.get('recommended_action', 'No recommendation available.')}

---
*Generated by RegIntel AI — CIMB Bank Berhad*
"""
        st.markdown(report_md)


if __name__ == "__main__":
    render()
