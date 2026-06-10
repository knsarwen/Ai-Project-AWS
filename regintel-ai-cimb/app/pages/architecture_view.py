"""GLOE & Architecture View page.

Mermaid architecture diagram, GLOE lifecycle phases, agent architecture,
MCP tool inventory, and cost estimation.
"""

import streamlit as st
import pandas as pd

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"


def render() -> None:
    """Render the Architecture View page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Platform Engineering</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">🏗️ Architecture & GLOE</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">RegIntel AI platform architecture, GLOE lifecycle, and agent orchestration</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # GLOE Lifecycle
    st.markdown("### GLOE Lifecycle Phases")
    st.markdown("<div style='font-size: 11px; color: #64748b; margin-bottom: 12px;'>Governed Line of Enquiry — Phase-gate compliance for AI deployment in regulated environments</div>", unsafe_allow_html=True)

    phase_cols = st.columns(4)
    phases = [
        ("Development", "✅ Complete", "#16a34a", "Agent development, unit testing, prompt engineering, KB indexing. All agents validated against BNM policy requirements."),
        ("Pre-Production", "✅ Complete", "#16a34a", "Integration testing, security validation, bias assessment, guardrail calibration, HITL workflow testing."),
        ("Production", "🟢 Active", "#2563eb", "Live deployment with full monitoring, automated rollback, human-in-the-loop validation, continuous guardrail enforcement."),
        ("Continuous Improvement", "⏳ In Progress", "#f39c12", "Model drift monitoring, policy update propagation, feedback loop integration, performance optimization."),
    ]
    for col, (name, status, color, desc) in zip(phase_cols, phases):
        col.markdown(
            f"""
            <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); border-top: 4px solid {color}; height: 200px;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div style="font-size: 14px; font-weight: 700; color: {CIMB_DARK};">{name}</div>
                    <div style="font-size: 11px; color: {color}; font-weight: 600;">{status}</div>
                </div>
                <div style="font-size: 11px; color: #64748b; line-height: 1.5;">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # AWS Architecture Diagram (ASCII art styled)
    st.markdown("### AWS Architecture Overview")
    st.markdown(
        """
        ```
        ┌─────────────────────────────────────────────────────────────────────────────┐
        │                         PRESENTATION LAYER                                 │
        │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐                 │
        │  │  Streamlit   │  │  API Gateway │  │  Cognito Auth    │                 │
        │  │  Dashboard   │  │   (REST)     │  │  (RBAC/HITL)     │                 │
        │  └──────┬───────┘  └──────┬───────┘  └──────────────────┘                 │
        └─────────┼─────────────────┼─────────────────────────────────┘
                  │                 │
        ┌─────────▼─────────────────▼─────────────────────────────────┐
        │              AGENT ORCHESTRATION LAYER                       │
        │  ┌──────────────────────────────────────────────────────┐   │
        │  │         Compliance Coordinator Agent                 │   │
        │  │     (Amazon Bedrock │ Claude 3.5 Sonnet)            │   │
        │  └──────┬──────┬──────┬──────┬──────┬──────┬──────┬───┘   │
        │         │      │      │      │      │      │      │         │
        │  ┌──────▼──┐┌─▼────┐┌─▼────┐┌─▼────┐┌─▼────┐┌─▼───┐┌─▼───┐│
        │  │  KYC    ││ TXN  ││Policy││Evd.  ││Report││Work-││ KB  ││
        │  │ Review  ││Monitor││ RAG  ││Valid.││ Gen. ││ flow││ Asst││
        │  │ Agent   ││Agent ││Agent ││Agent ││Agent ││Agent││Agent││
        │  └─────────┘└──────┘└──────┘└──────┘└──────┘└─────┘└─────┘│
        └─────────────────────────────────────────────────────────────┘
                  │
        ┌─────────▼──────────────────────────────────────────────────┐
        │              GOVERNANCE & MCP LAYER                         │
        │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
        │  │Guardrails│ │   HITL   │ │   RBAC   │ │ MCP Server   │  │
        │  │ (Content)│ │(Review)  │ │(Access)  │ │ & Tools      │  │
        │  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
        └────────────────────────────────────────────────────────────┘
                  │
        ┌─────────▼──────────────────────────────────────────────────┐
        │                   AWS SERVICES LAYER                        │
        │  ┌────────┐ ┌────────┐ ┌──────┐ ┌──────────┐ ┌─────────┐ │
        │  │Bedrock │ │DynamoDB│ │  S3  ││Step Func │ │EventBr. │ │
        │  │        │ │        │ │      ││          │ │         │ │
        │  └────────┘ └────────┘ └──────┘ └──────────┘ └─────────┘ │
        │  ┌────────┐ ┌────────┐ ┌──────────────┐ ┌────────────┐   │
        │  │Cognito │ │CloudW. │ │   FAISS      │ │  Lambda    │   │
        │  │        │ │        │ │  (RAG KB)    │ │            │   │
        │  └────────┘ └────────┘ └──────────────┘ └────────────┘   │
        └────────────────────────────────────────────────────────────┘
        ```
        """
    )

    st.markdown("---")

    # Agent Architecture Detail
    st.markdown("### Agent Architecture — 8 Specialized Agents")

    agents = [
        {
            "name": "Coordinator Agent",
            "icon": "👑",
            "role": "Orchestration Hub",
            "description": "Central dispatcher that receives compliance tasks, decomposes them into sub-tasks, and routes to specialized agents. Maintains session context and coordinates multi-agent workflows.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["RouteTask", "CollectResults", "HITLRequest", "StatusTracker"],
            "status": "Active",
        },
        {
            "name": "KYC Review Agent",
            "icon": "🔍",
            "role": "Customer Due Diligence",
            "description": "Analyzes KYC documents, validates expiry dates, checks PEP/sanctions status, and flags deficiencies. Integrates with core banking for customer data retrieval.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["KYCLookup", "DocumentValidator", "PEPScreen", "SanctionsCheck"],
            "status": "Active",
        },
        {
            "name": "Transaction Monitor",
            "icon": "💰",
            "role": "Anomaly Detection",
            "description": "Analyzes transaction patterns for structuring, layering, and integration indicators. Flags high-amount transactions, rapid movement patterns, and unusual counterparty relationships.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["TXNAnalyzer", "PatternDetector", "RiskScorer", "AlertGenerator"],
            "status": "Active",
        },
        {
            "name": "Policy RAG Agent",
            "icon": "📖",
            "role": "Policy Retrieval",
            "description": "Retrieves relevant policy sections from the vector knowledge base using semantic search. Provides cited references to AML Policy, KYC Policy, EDD SOP, and STR SOP.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["SemanticSearch", "KBRetriever", "CitationFormatter", "PolicyMapper"],
            "status": "Active",
        },
        {
            "name": "Evidence Validator",
            "icon": "📎",
            "role": "Evidence Management",
            "description": "Validates evidence completeness against case-type checklists. Checks document authenticity, chain of custody, and regulatory compliance requirements.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["ChecklistVerifier", "DocumentChecker", "ChainOfCustody", "SOFVerifier"],
            "status": "Active",
        },
        {
            "name": "Reporting Agent",
            "icon": "📝",
            "role": "Report Generation",
            "description": "Generates regulatory reports including STR drafts, KYC deficiency reports, and management summaries. Enforces formatting standards and BNM submission requirements.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["STRFormatter", "ReportGenerator", "BNMValidator", "goAMLSerializer"],
            "status": "Active",
        },
        {
            "name": "Workflow Agent",
            "icon": "⚙️",
            "role": "Process Automation",
            "description": "Manages case lifecycle workflows including assignment, escalation, approval routing, and SLA monitoring. Integrates with Step Functions for long-running processes.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["CaseManager", "EscalationRouter", "SLAEnforcer", "ApprovalTracker"],
            "status": "Active",
        },
        {
            "name": "KB Assistant Agent",
            "icon": "🤖",
            "role": "Policy Q&A",
            "description": "Provides conversational access to compliance knowledge base. Answers natural language questions about policies, procedures, and regulatory requirements with source citations.",
            "model": "Claude 3.5 Sonnet",
            "tools": ["QARetriever", "CitationGenerator", "ConfidenceScorer", "HistoryTracker"],
            "status": "Active",
        },
    ]

    for agent in agents:
        with st.expander(f"{agent['icon']} {agent['name']} — {agent['role']}"):
            c1, c2 = st.columns([3, 2])
            with c1:
                st.markdown(f"**Description:** {agent['description']}")
                st.markdown(f"**Model:** `{agent['model']}`")
                st.markdown(f"**Status:** <span style='color: #16a34a; font-weight: 600;'>● {agent['status']}</span>", unsafe_allow_html=True)
            with c2:
                st.markdown("**MCP Tools:**")
                for tool in agent['tools']:
                    st.markdown(f"<code style='background: #f1f5f9; padding: 2px 8px; border-radius: 4px; font-size: 11px;'>{tool}</code>", unsafe_allow_html=True)

    st.markdown("---")

    # MCP Tool Inventory
    st.markdown("### MCP Tool Inventory")
    tools_data = [
        ("KYCLookup", "KYC Document Retrieval", "Active", "High", "KYC_System"),
        ("DocumentValidator", "Document Authenticity Check", "Active", "High", "KYC_System"),
        ("PEPScreen", "PEP Database Screening", "Active", "Critical", "PEP_Database"),
        ("SanctionsCheck", "Sanctions List Screening", "Active", "Critical", "Sanctions_Lists"),
        ("TXNAnalyzer", "Transaction Pattern Analysis", "Active", "High", "Transaction_Monitoring"),
        ("PatternDetector", "ML Pattern Detection", "Active", "High", "ML_Engine"),
        ("RiskScorer", "Composite Risk Scoring", "Active", "Critical", "Risk_Engine"),
        ("SemanticSearch", "Vector KB Search", "Active", "High", "FAISS_VectorDB"),
        ("ChecklistVerifier", "Evidence Checklist Validation", "Active", "Medium", "Case_Management"),
        ("STRFormatter", "STR Report Formatting", "Active", "High", "Reporting_Platform"),
        ("CaseManager", "Case Lifecycle Management", "Active", "High", "Case_Management"),
        ("EscalationRouter", "Approval Workflow Routing", "Active", "Critical", "Workflow_Engine"),
        ("HITLRequest", "Human-in-the-Loop Request", "Active", "Critical", "HITL_Queue"),
        ("QARetriever", "Question-Answer Retrieval", "Active", "Medium", "FAISS_VectorDB"),
        ("GuardrailChecker", "Content Safety Validation", "Active", "Critical", "Guardrails"),
        ("AuditLogger", "Immutable Audit Logging", "Active", "Critical", "DynamoDB_Audit"),
    ]
    tools_df = pd.DataFrame(tools_data, columns=["Tool Name", "Description", "Status", "Criticality", "Source System"])

    # Color criticality
    def criticality_color(val):
        colors = {"Critical": f"color: {CIMB_RED}; font-weight: 600;", "High": "color: #f39c12; font-weight: 600;", "Medium": "color: #2563eb;"}
        return colors.get(val, "")

    styled_df = tools_df.style.map(criticality_color, subset=["Criticality"])
    st.dataframe(styled_df, use_container_width=True, hide_index=True)

    st.markdown("---")

    # Key Metrics
    st.markdown("### Platform Key Metrics")
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    metrics = [
        ("Agent Response Time", "< 3s", "Average Bedrock inference latency", "#16a34a"),
        ("KB Coverage", "8 Documents", "372 KB of indexed policy content", "#2563eb"),
        ("HITL Resolution", "4.2 hrs", "Average human review turnaround", "#f39c12"),
        ("Guardrail Blocks", "12/mo", "Unauthorized actions prevented", CIMB_RED),
    ]
    for col, (label, value, desc, color) in zip([m_col1, m_col2, m_col3, m_col4], metrics):
        col.markdown(
            f"""
            <div style="background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); border-left: 4px solid {color};">
                <div style="font-size: 11px; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 6px;">{label}</div>
                <div style="font-size: 28px; font-weight: 700; color: {color}; margin-bottom: 4px;">{value}</div>
                <div style="font-size: 11px; color: #94a3b8;">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # Cost Estimation
    st.markdown("### Monthly Cost Estimation (AWS)")
    cost_data = [
        ("Amazon Bedrock (Claude 3.5 Sonnet)", "8 agents, ~10K requests/day", "~$2,400/mo", "Primary inference costs"),
        ("Amazon DynamoDB", "Cases, audit logs, sessions", "~$180/mo", "On-demand capacity"),
        ("Amazon S3", "Document storage, evidence files", "~$85/mo", "~500GB storage"),
        ("AWS Step Functions", "Workflow orchestration", "~$120/mo", "~50K state transitions"),
        ("Amazon Cognito", "User authentication", "~$55/mo", "~200 MAU"),
        ("AWS Lambda", "MCP server, utilities", "~$90/mo", "~2M invocations"),
        ("Amazon EventBridge", "Event routing", "~$20/mo", "~100K events"),
        ("CloudWatch & X-Ray", "Monitoring and tracing", "~$150/mo", "Logs and metrics"),
    ]
    cost_df = pd.DataFrame(cost_data, columns=["Service", "Usage", "Est. Cost", "Notes"])
    st.dataframe(cost_df, use_container_width=True, hide_index=True)

    total_cost = sum(int(c.replace("~$", "").replace("/mo", "").replace(",", "")) for c in cost_df["Est. Cost"])
    st.markdown(
        f"""
        <div style="background: white; border-radius: 12px; padding: 16px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); margin-top: 10px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="font-size: 14px; font-weight: 600; color: {CIMB_DARK};">Total Estimated Monthly Cost</div>
                <div style="font-size: 24px; font-weight: 700; color: {CIMB_RED};">~${total_cost:,}/mo</div>
            </div>
            <div style="font-size: 11px; color: #94a3b8; margin-top: 4px;">Based on production workload estimates. Actual costs vary with usage patterns and reserved capacity.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    render()
