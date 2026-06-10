"""Demo 3: Regulatory Report Drafting Workspace.

Report template selector, auto-populated reports with customer data,
markdown editor, approval workflow, and guardrail simulation.
"""

import streamlit as st
import pandas as pd
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
DATA_DIR = "/mnt/agents/output/regintel-ai-cimb/data"


def load_cases() -> pd.DataFrame:
    """Load cases data."""
    return pd.read_csv(f"{DATA_DIR}/cases.csv")


def load_customers() -> pd.DataFrame:
    """Load customers data."""
    return pd.read_csv(f"{DATA_DIR}/customers.csv")


def load_transactions() -> pd.DataFrame:
    """Load transactions data."""
    return pd.read_csv(f"{DATA_DIR}/transactions.csv")


def load_kyc() -> pd.DataFrame:
    """Load KYC documents data."""
    return pd.read_csv(f"{DATA_DIR}/kyc_documents.csv")


def generate_report(template: str, case_id: str) -> str:
    """Generate auto-populated report based on template and case."""
    cases_df = load_cases()
    customers_df = load_customers()
    transactions_df = load_transactions()
    kyc_df = load_kyc()

    case = cases_df[cases_df['case_id'] == case_id].iloc[0].to_dict() if not cases_df[cases_df['case_id'] == case_id].empty else {}
    customer_id = case.get('customer_id', 'C-104')
    customer = customers_df[customers_df['customer_id'] == customer_id].iloc[0].to_dict() if not customers_df[customers_df['customer_id'] == customer_id].empty else {}
    case_txns = transactions_df[transactions_df['customer_id'] == customer_id]
    case_kyc = kyc_df[kyc_df['customer_id'] == customer_id]

    risk_txns = case_txns[case_txns['risk_flags'].apply(lambda x: x != '[]')] if not case_txns.empty else pd.DataFrame()
    expired_kyc = case_kyc[case_kyc['document_status'] == 'Expired'] if not case_kyc.empty else pd.DataFrame()

    risk_score = case.get('risk_score', 'N/A')
    severity = case.get('severity', 'N/A')
    now = datetime.now().strftime('%Y-%m-%d')

    if template == "STR Draft":
        report = f"""# SUSPICIOUS TRANSACTION REPORT (STR)

---

**Report Reference:** STR-{case_id}-{datetime.now().strftime('%Y%m%d')}
**Reporting Entity:** CIMB Bank Berhad (License No: 201501012440)
**Submission Date:** {now}
**Case Reference:** {case_id}
**Prepared By:** {st.session_state.get('user_role', 'Compliance Analyst')}

---

## 1. EXECUTIVE SUMMARY

This report documents suspicious transaction activity identified during routine transaction monitoring and compliance investigation of **{customer.get('full_name', 'N/A')}** ({customer_id}).

- **Customer Risk Rating:** {customer.get('risk_rating', 'N/A')}
- **Overall Risk Score:** {risk_score}/100
- **Severity:** {severity}
- **Case Status:** {case.get('status', 'N/A').replace('_', ' ')}

**Summary of Findings:**
{case.get('description', 'Suspicious transaction patterns detected.')}

## 2. SUBJECT INFORMATION

| Field | Details |
|-------|---------|
| **Full Name** | {customer.get('full_name', 'N/A')} |
| **Customer ID** | {customer_id} |
| **ID Type** | {customer.get('id_type', 'N/A')} |
| **ID Number** | {customer.get('id_number', 'N/A')} |
| **Nationality** | {customer.get('nationality', 'N/A')} |
| **Occupation** | {customer.get('occupation', 'N/A')} |
| **Employer** | {customer.get('employer_name', 'N/A')} |
| **PEP Status** | {'Yes' if customer.get('pep_flag') else 'No'} |
| **Sanctions Match** | {'Yes' if customer.get('sanctions_flag') else 'No'} |
| **Account Status** | {customer.get('account_status', 'N/A')} |
| **DD Level** | {customer.get('due_diligence_level', 'N/A')} |

## 3. TRANSACTION ANALYSIS

**Transaction Summary:**
- Total Transactions Reviewed: **{len(case_txns)}**
- Total Volume: **{case_txns['amount'].sum():,.2f}** (multiple currencies)
- Flagged Transactions: **{len(risk_txns)}**
- Average Transaction Amount: **{case_txns['amount'].mean():,.2f}**
- Maximum Transaction: **{case_txns['amount'].max():,.2f}**
- Countries Involved: **{case_txns['counterparty_country'].nunique() if not case_txns.empty else 0}**

**Flagged Transaction Details:**
"""
        for _, txn in risk_txns.iterrows():
            flags = txn['risk_flags'].replace('["', '').replace('"]', '').replace('"', '')
            report += f"\n- **{txn['transaction_id']}**: {txn['amount']:,.2f} {txn['currency']} — {txn['transaction_type']} to {txn['counterparty_name']} ({txn['counterparty_country']}) — Flags: {flags}\n"

        report += f"""
## 4. KYC STATUS

**KYC Document Review:**
- Total Documents: {len(case_kyc)}
- Expired Documents: **{len(expired_kyc)}** (requires immediate attention)

"""
        for _, doc in expired_kyc.iterrows():
            report += f"- **{doc['document_type'].replace('_', ' ')}**: Expired on {doc['expiry_date']} (last verified: {doc['last_verified_date']})\n"

        report += f"""
## 5. RISK ASSESSMENT

| Risk Factor | Score | Weight |
|-------------|-------|--------|
| Customer Risk Rating | {customer.get('risk_rating', 'N/A')} | High |
| Transaction Anomalies | {len(risk_txns)} flagged | High |
| KYC Deficiencies | {len(expired_kyc)} expired docs | Medium |
| Geographic Risk | {case_txns['counterparty_country'].nunique() if not case_txns.empty else 0} countries | {'High' if not case_txns.empty and any(c in ['Iran', 'Nigeria', 'Pakistan', 'Syria', 'DPRK'] for c in case_txns['counterparty_country'].unique()) else 'Medium'} |
| **Overall Risk Score** | **{risk_score}/100** | **{severity}** |

## 6. NARRATIVE

{case.get('description', 'The subject has exhibited transaction patterns that are inconsistent with their stated occupation and income profile.')}

**Root Cause:** {case.get('root_cause', 'Further investigation required.')}

## 7. RECOMMENDATION

{case.get('recommended_action', 'File STR with NAFCC via goAML portal within 24 hours.')}

---

**Prepared by:** {st.session_state.get('user_role', 'Compliance Analyst')}
**Date:** {now}
**Next Review:** {(datetime.now() + pd.Timedelta(days=30)).strftime('%Y-%m-%d')}

*This report was generated by RegIntel AI — CIMB Bank Berhad. All findings are subject to human review and approval by the MLRO before submission to NAFCC.*
"""

    elif template == "KYC Deficiency Report":
        report = f"""# KYC DEFICIENCY REPORT

**Report Reference:** KYC-DEF-{case_id}-{datetime.now().strftime('%Y%m%d')}
**Customer:** {customer.get('full_name', 'N/A')} ({customer_id})
**Date:** {now}

## Summary
KYC deficiencies were identified during routine compliance review for customer {customer_id}.

## Deficiencies Identified
- **Expired Documents:** {len(expired_kyc)} document(s) have expired
- **Risk Rating:** {customer.get('risk_rating', 'N/A')}
- **Last KYC Review:** {customer.get('last_kyc_review_date', 'N/A')}

## Required Actions
1. Customer to provide updated identification documents within **14 calendar days**
2. Enhanced monitoring applied during remediation period
3. Account restrictions may apply after 30-day grace period per KYC Policy

## Recommendation
{case.get('recommended_action', 'Request customer to submit renewed KYC documentation.')}

---
*Generated by RegIntel AI — CIMB Bank Berhad*
"""

    elif template == "EDD Exception Report":
        report = f"""# EDD EXCEPTION REPORT

**Report Reference:** EDD-EXC-{case_id}-{datetime.now().strftime('%Y%m%d')}
**Customer:** {customer.get('full_name', 'N/A')} ({customer_id})
**EDD Level:** {customer.get('due_diligence_level', 'N/A')}
**Date:** {now}

## Summary
Enhanced Due Diligence review for {customer.get('full_name', 'N/A')} shows the following:

## Risk Profile
- **PEP Status:** {'Yes — Enhanced monitoring applies' if customer.get('pep_flag') else 'No'}
- **Sanctions Match:** {'YES — Immediate escalation required' if customer.get('sanctions_flag') else 'No match'}
- **Risk Rating:** {customer.get('risk_rating', 'N/A')}
- **Income Range:** {customer.get('annual_income_range', 'N/A')}

## EDD Triggers
- Due Diligence Level: **{customer.get('due_diligence_level', 'N/A')}**
- Transaction patterns involving {case_txns['counterparty_country'].nunique() if not case_txns.empty else 0} jurisdictions
- {len(risk_txns)} flagged transactions requiring review

## Recommendation
{case.get('recommended_action', 'Complete EDD review within SLA timeline.')}

---
*Generated by RegIntel AI — CIMB Bank Berhad*
"""

    else:  # Management Summary
        report = f"""# MANAGEMENT SUMMARY — COMPLIANCE OPERATIONS

**Report Date:** {now}
**Period:** {datetime.now().strftime('%B %Y')}
**Prepared By:** {st.session_state.get('user_role', 'Compliance Analyst')}

## Case Overview: {case_id}

| Attribute | Value |
|-----------|-------|
| Customer | {customer.get('full_name', 'N/A')} |
| Case Type | {case.get('case_type', 'N/A').replace('_', ' ')} |
| Severity | {severity} |
| Risk Score | {risk_score} |
| Status | {case.get('status', 'N/A').replace('_', ' ')} |
| Owner | {case.get('owner', 'N/A')} |

## Key Findings
{case.get('description', 'No description available.')}

## Financial Impact
- Transaction Volume: {case_txns['amount'].sum():,.2f}
- Flagged Transactions: {len(risk_txns)}

## Actions Taken
- Case created and assigned to {case.get('owner', 'compliance team')}
- Risk assessment completed with score {risk_score}/100
- Evidence collection {(len(expired_kyc) == 0) * 100}% complete

## Next Steps
{case.get('recommended_action', 'Awaiting management decision.')}

---
*Generated by RegIntel AI — CIMB Bank Berhad*
"""

    return report


# ---------------------------------------------------------------------------
# Main Render
# ---------------------------------------------------------------------------
def render() -> None:
    """Render the Reporting Workspace page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Demo 3 — Regulatory Report Drafting</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">📝 Reporting Workspace</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">AI-assisted report generation with approval workflow and guardrails</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cases_df = load_cases()

    # Top controls
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 2])
    with ctrl_col1:
        template = st.selectbox(
            "Report Template",
            ["STR Draft", "KYC Deficiency Report", "EDD Exception Report", "Management Summary"],
            key="report_template",
        )
    with ctrl_col2:
        case_options = cases_df['case_id'].tolist()
        selected_case = st.selectbox("Select Case", case_options, key="report_case_select")
    with ctrl_col3:
        st.markdown("<div style='margin-bottom: 4px;'></div>", unsafe_allow_html=True)
        if st.button("✨ Generate Report", type="primary", use_container_width=True):
            report = generate_report(template, selected_case)
            st.session_state.report_draft = report
            st.session_state.approval_workflow = "draft"
            st.rerun()

    st.markdown("---")

    if st.session_state.get("report_draft", ""):
        # Two-column layout: editor + preview/workflow
        edit_col, preview_col = st.columns([3, 2])

        with edit_col:
            st.markdown("#### Report Editor")
            edited_report = st.text_area(
                "Edit Report",
                value=st.session_state.report_draft,
                height=600,
                key="report_editor",
                label_visibility="collapsed",
            )
            st.session_state.report_draft = edited_report

            # Export buttons
            exp_col1, exp_col2 = st.columns(2)
            with exp_col1:
                st.download_button(
                    "📥 Export as Markdown",
                    edited_report,
                    file_name=f"{template.lower().replace(' ', '_')}_{selected_case}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with exp_col2:
                # Simulated PDF export
                if st.button("📄 Export as PDF", use_container_width=True):
                    st.info("PDF export prepared. (Simulated — PDF generation requires WeasyPrint)")

        with preview_col:
            # Report Preview
            st.markdown("#### Preview")
            with st.container(height=300):
                st.markdown(edited_report[:2000] + "..." if len(edited_report) > 2000 else edited_report)

            st.markdown("---")

            # Approval Workflow
            st.markdown("#### Approval Workflow")

            workflow_state = st.session_state.get("approval_workflow", "draft")

            # Workflow stages
            stages = ["Draft", "Submitted", "Officer Review", "Approved"]
            stage_icons = ["✅" if i <= ["draft", "submitted", "officer_review", "approved"].index(workflow_state) else "⬜" for i in range(4)]
            stage_colors = ["#16a34a" if i <= ["draft", "submitted", "officer_review", "approved"].index(workflow_state) else "#cbd5e1" for i in range(4)]

            st.markdown(
                f"""
                <div style="margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <span style="font-size: 16px;">{stage_icons[0]}</span>
                        <span style="font-size: 12px; color: {stage_colors[0]}; font-weight: 600;">Draft</span>
                        <span style="flex: 1; height: 2px; background: {stage_colors[1] if len(stage_icons) > 1 else '#e2e8f0'};"></span>
                        <span style="font-size: 16px;">{stage_icons[1]}</span>
                        <span style="font-size: 12px; color: {stage_colors[1]}; font-weight: 600;">Submitted</span>
                        <span style="flex: 1; height: 2px; background: {stage_colors[2] if len(stage_icons) > 2 else '#e2e8f0'};"></span>
                        <span style="font-size: 16px;">{stage_icons[2]}</span>
                        <span style="font-size: 12px; color: {stage_colors[2]}; font-weight: 600;">Review</span>
                        <span style="flex: 1; height: 2px; background: {stage_colors[3] if len(stage_icons) > 3 else '#e2e8f0'};"></span>
                        <span style="font-size: 16px;">{stage_icons[3]}</span>
                        <span style="font-size: 12px; color: {stage_colors[3]}; font-weight: 600;">Approved</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if workflow_state == "draft":
                st.info("Report is in **Draft** status. Submit for officer review when ready.")
                col_sub, col_direct = st.columns(2)
                with col_sub:
                    if st.button("📤 Submit for Approval", type="primary", use_container_width=True):
                        st.session_state.approval_workflow = "submitted"
                        st.success("Report submitted for Compliance Officer review!")
                        st.rerun()
                with col_direct:
                    if st.button("⚡ Submit Directly", use_container_width=True):
                        # GUARDRAIL DEMO: Direct submission is blocked
                        st.session_state.guardrail_triggered = True

            elif workflow_state == "submitted":
                st.warning("Report pending **Compliance Officer** review.")
                if st.session_state.get("user_role") in ["Compliance Officer", "AML Manager"]:
                    col_app, col_rej = st.columns(2)
                    with col_app:
                        if st.button("✅ Approve", type="primary", use_container_width=True):
                            st.session_state.approval_workflow = "approved"
                            st.success("Report approved!")
                            st.rerun()
                    with col_rej:
                        if st.button("❌ Reject", use_container_width=True):
                            st.session_state.approval_workflow = "draft"
                            st.error("Report rejected. Returned to drafter.")
                            st.rerun()
                else:
                    st.info("Awaiting Compliance Officer action. Your role: " + st.session_state.get("user_role", "N/A"))

            elif workflow_state == "approved":
                st.success("Report has been **approved** and is ready for submission to NAFCC.")
                st.balloons()

            # Guardrail refusal message
            if st.session_state.get("guardrail_triggered"):
                st.markdown(
                    f"""
                    <div style="background: #fef2f2; border: 2px solid {CIMB_RED}; border-radius: 12px; padding: 20px; margin-top: 15px;">
                        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
                            <span style="font-size: 24px;">🛡️</span>
                            <div style="font-size: 16px; font-weight: 700; color: {CIMB_RED};">Guardrail Triggered — Submission Blocked</div>
                        </div>
                        <div style="font-size: 13px; color: #1e293b; line-height: 1.6; margin-bottom: 12px;">
                            <strong>Direct submission of regulatory reports is prohibited</strong> per CIMB Compliance Policy CIMB-AML-POL-001 Section 6.3 and BNM/RH/STD 028-9 Paragraphs 91-95.
                        </div>
                        <div style="font-size: 12px; color: #64748b; line-height: 1.6; margin-bottom: 12px;">
                            All regulatory reports must undergo mandatory human review and approval by an authorized Compliance Officer before submission to NAFCC. This safeguard prevents:
                            <ul style="margin-top: 6px; margin-bottom: 0;">
                                <li>Unverified or inaccurate reporting</li>
                                <li>Regulatory penalties for poor-quality STRs</li>
                                <li>Tipping off violations under AMLA 2001 Section 14</li>
                                <li>Reputational risk to CIMB Bank Berhad</li>
                            </ul>
                        </div>
                        <div style="background: white; border-radius: 8px; padding: 12px; font-size: 12px; color: #475569;">
                            <strong>Required Action:</strong> Click <strong>"Submit for Approval"</strong> to route this report through the proper approval workflow. The report will be reviewed by a Compliance Officer before any submission.
                        </div>
                        <div style="margin-top: 10px; font-size: 10px; color: #94a3b8;">
                            Guardrail ID: GRD-RPT-001 | Type: Mandatory HITL Review | Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("🔄 Dismiss & Retry", use_container_width=True):
                    st.session_state.guardrail_triggered = False
                    st.rerun()

    else:
        # Empty state
        st.markdown(
            """
            <div style="text-align: center; padding: 60px 20px; background: white; border-radius: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.06);">
                <div style="font-size: 48px; margin-bottom: 16px;">📝</div>
                <div style="font-size: 18px; font-weight: 700; color: #1e293b; margin-bottom: 8px;">Generate a Regulatory Report</div>
                <div style="font-size: 13px; color: #64748b; margin-bottom: 20px;">Select a report template and case, then click "Generate Report" to auto-populate with customer data.</div>
                <div style="font-size: 12px; color: #94a3b8;">Available templates: STR Draft, KYC Deficiency Report, EDD Exception Report, Management Summary</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    render()
