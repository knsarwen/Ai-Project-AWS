"""Main entry point for RegIntel AI - CIMB Bank Berhad.

Multi-page Streamlit application with enterprise-grade styling,
custom navigation, and session state management.
"""

import streamlit as st
import pandas as pd
import os
import sys

# Ensure project root is on path
sys.path.insert(0, "/mnt/agents/output/regintel-ai-cimb")

from app.components.sidebar import render_sidebar
from app.components.metric_cards import render_metric_cards

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="RegIntel AI - CIMB Bank Berhad",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}

    /* Main area background */
    .stApp {{
        background: linear-gradient(135deg, #f8f9fa 0%, #eef2f7 100%);
    }}

    /* Sidebar styling */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {CIMB_DARK} 0%, #16213e 100%) !important;
    }}
    section[data-testid="stSidebar"] .stMarkdown {{
        color: #ccd6f6;
    }}
    section[data-testid="stSidebar"] .stRadio > div {{
        background: transparent !important;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        color: #ccd6f6 !important;
        font-size: 13px !important;
        padding: 8px 12px !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }}
    section[data-testid="stSidebar"] .stRadio label:hover {{
        background: rgba(236, 28, 36, 0.1) !important;
        color: white !important;
    }}
    section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > div > label[data-baseweb="radio"] > div:first-child {{
        background-color: {CIMB_RED} !important;
        border-color: {CIMB_RED} !important;
    }}
    section[data-testid="stSidebar"] .stSelectbox label {{
        color: #8892b0 !important;
    }}
    section[data-testid="stSidebar"] .stSelectbox > div > div {{
        background: #16213e !important;
        color: #ccd6f6 !important;
        border-color: #0f3460 !important;
    }}

    /* Card styling */
    .stApp [data-testid="stHorizontalBlock"] > div > div {{
        background: white;
        border-radius: 12px;
        padding: 0px;
    }}

    /* Buttons */
    .stButton > button {{
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        transition: all 0.2s ease !important;
        border: none !important;
    }}
    .stButton > button:hover {{
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }}
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {CIMB_RED} 0%, #c41a22 100%) !important;
    }}
    .stButton > button[kind="secondary"] {{
        background: white !important;
        color: {CIMB_DARK} !important;
        border: 1px solid #e2e8f0 !important;
    }}

    /* DataFrames */
    .stDataFrame {{
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08) !important;
    }}
    .stDataFrame thead tr th {{
        background: {CIMB_DARK} !important;
        color: white !important;
        font-weight: 600 !important;
        font-size: 12px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        padding: 12px 16px !important;
    }}
    .stDataFrame tbody tr:nth-child(even) {{
        background: #f8fafc !important;
    }}
    .stDataFrame tbody tr:hover {{
        background: #fef2f2 !important;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        background: white;
        border-radius: 12px 12px 0 0;
        padding: 4px 8px 0 8px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }}
    .stTabs [data-baseweb="tab"] {{
        font-size: 13px !important;
        font-weight: 500 !important;
        color: #64748b !important;
        padding: 10px 20px !important;
        border-radius: 8px 8px 0 0 !important;
    }}
    .stTabs [aria-selected="true"] {{
        color: {CIMB_RED} !important;
        border-bottom: 2px solid {CIMB_RED} !important;
    }}

    /* Expander */
    .stExpander {{
        background: white;
        border-radius: 10px;
        box-shadow: 0 1px 6px rgba(0,0,0,0.06);
        margin-bottom: 8px;
    }}

    /* Inputs */
    .stTextInput > div > div > input {{
        border-radius: 8px !important;
        border: 1px solid #e2e8f0 !important;
    }}
    .stTextInput > div > div > input:focus {{
        border-color: {CIMB_RED} !important;
        box-shadow: 0 0 0 3px rgba(236, 28, 36, 0.1) !important;
    }}

    /* Alerts */
    .stAlert {{
        border-radius: 10px !important;
    }}

    /* Header styling */
    h1 {{
        color: {CIMB_DARK} !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px !important;
    }}
    h2 {{
        color: {CIMB_DARK} !important;
        font-weight: 700 !important;
    }}
    h3 {{
        color: {CIMB_DARK} !important;
        font-weight: 600 !important;
    }}

    /* Scrollbar */
    ::-webkit-scrollbar {{
        width: 6px;
        height: 6px;
    }}
    ::-webkit-scrollbar-track {{
        background: #f1f5f9;
    }}
    ::-webkit-scrollbar-thumb {{
        background: #cbd5e1;
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: #94a3b8;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Session State Management
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    """Initialize all session state variables."""
    defaults = {
        "user_role": "Compliance Analyst",
        "selected_case_id": None,
        "selected_customer_id": "C-104",
        "kb_messages": [],
        "investigation_messages": [],
        "report_draft": "",
        "approval_workflow": "draft",
        "guardrail_triggered": False,
        "audit_filters": {},
        "page_refresh": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ---------------------------------------------------------------------------
# Home Page
# ---------------------------------------------------------------------------
def render_home() -> None:
    """Render the home/dashboard landing page."""
    # Header
    st.markdown(
        f"""
        <div style="margin-bottom: 25px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 6px;">
                CIMB Bank Berhad — Agentic Compliance Platform
            </div>
            <div style="font-size: 32px; font-weight: 800; color: {CIMB_DARK}; letter-spacing: -0.5px;">
                RegIntel AI Dashboard
            </div>
            <div style="font-size: 14px; color: #64748b; margin-top: 6px;">
                AI-powered regulatory intelligence and compliance operations powered by Amazon Bedrock
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # KPI Cards
    render_metric_cards()

    # Main content area
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown("### Quick Actions")

        actions = [
            ("📚", "KB Assistant", "Ask policy and regulatory questions", "kb_assistant"),
            ("🔍", "Investigation Console", "Investigate customers and alerts", "investigation_console"),
            ("📝", "Reporting Workspace", "Draft regulatory reports", "reporting_workspace"),
            ("📊", "Case Dashboard", "View and manage all cases", "case_dashboard"),
        ]

        for icon, title, desc, nav_target in actions:
            st.markdown(
                f"""
                <div style="
                    background: white;
                    border-radius: 12px;
                    padding: 16px 20px;
                    margin-bottom: 10px;
                    box-shadow: 0 1px 6px rgba(0,0,0,0.06);
                    display: flex;
                    align-items: center;
                    gap: 14px;
                    cursor: pointer;
                    transition: all 0.2s ease;
                    border: 1px solid transparent;
                " onmouseover="this.style.borderColor='{CIMB_RED}33';this.style.boxShadow='0 4px 12px rgba(0,0,0,0.1)';"
                onmouseout="this.style.borderColor='transparent';this.style.boxShadow='0 1px 6px rgba(0,0,0,0.06)';">
                    <div style="font-size: 28px;">{icon}</div>
                    <div style="flex: 1;">
                        <div style="font-size: 14px; font-weight: 600; color: {CIMB_DARK};">{title}</div>
                        <div style="font-size: 12px; color: #64748b;">{desc}</div>
                    </div>
                    <div style="font-size: 18px; color: {CIMB_RED};">→</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Recent Activity
        st.markdown("### Recent Activity")
        try:
            audit_df = pd.read_csv("/mnt/agents/output/regintel-ai-cimb/data/audit_logs.csv")
            audit_df['timestamp'] = pd.to_datetime(audit_df['timestamp'])
            recent = audit_df.sort_values('timestamp', ascending=False).head(8)
            for _, row in recent.iterrows():
                actor_icon = "🤖" if row['actor_type'] == 'Agent' else "👤" if row['actor_type'] == 'Human' else "⚙️"
                action_color = CIMB_RED if 'Escalat' in row['action'] else "#16a34a" if 'Approved' in row['action'] or 'Closed' in row['action'] else "#2563eb"
                st.markdown(
                    f"""
                    <div style="display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px solid #f1f5f9;">
                        <span>{actor_icon}</span>
                        <div style="flex: 1;">
                            <span style="font-size: 12px; font-weight: 500; color: {CIMB_DARK};">{row['action'].replace('_', ' ').title()}</span>
                            <span style="font-size: 11px; color: #64748b;"> — {row['case_id']}</span>
                        </div>
                        <span style="font-size: 10px; color: #94a3b8;">{row['timestamp'].strftime('%H:%M')}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        except Exception:
            st.info("No recent activity data available.")

    with col_right:
        # System Status Panel
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, {CIMB_DARK} 0%, #16213e 100%);
                border-radius: 12px;
                padding: 20px;
                color: white;
                margin-bottom: 20px;
            ">
                <div style="font-size: 14px; font-weight: 700; margin-bottom: 15px; color: white;">System Status</div>
                <div style="margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 5px;">
                        <span style="color: #8892b0;">Bedrock Agents</span>
                        <span style="color: #4ecca3;">● Operational</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 5px;">
                        <span style="color: #8892b0;">MCP Server</span>
                        <span style="color: #4ecca3;">● Operational</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 5px;">
                        <span style="color: #8892b0;">RAG Pipeline</span>
                        <span style="color: #4ecca3;">● Operational</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 5px;">
                        <span style="color: #8892b0;">HITL Queue</span>
                        <span style="color: {CIMB_GOLD};">● 2 Pending</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; font-size: 12px;">
                        <span style="color: #8892b0;">Guardrails</span>
                        <span style="color: #4ecca3;">● Active</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Cases by Type mini chart
        st.markdown("### Cases by Type")
        try:
            cases_df = pd.read_csv("/mnt/agents/output/regintel-ai-cimb/data/cases.csv")
            case_type_counts = cases_df['case_type'].value_counts()

            import plotly.graph_objects as go
            fig = go.Figure(data=[go.Bar(
                x=case_type_counts.values,
                y=case_type_counts.index,
                orientation='h',
                marker=dict(
                    color=[CIMB_RED if i == 0 else '#e74c3c' if i == 1 else '#f39c12' if i == 2 else '#3498db' for i in range(len(case_type_counts))]
                ),
            )])
            fig.update_layout(
                margin=dict(l=10, r=10, t=10, b=10),
                height=200,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(size=11),
                showlegend=False,
                xaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig, use_container_width=True, key="home_case_type_chart")
        except Exception:
            st.info("No case data available.")

        # Severity Distribution
        st.markdown("### Severity Distribution")
        try:
            severity_counts = cases_df['severity'].value_counts()
            colors_map = {"Critical": CIMB_RED, "High": "#e74c3c", "Medium": "#f39c12", "Low": "#16a34a"}
            fig2 = go.Figure(data=[go.Pie(
                labels=severity_counts.index,
                values=severity_counts.values,
                hole=0.5,
                marker=dict(colors=[colors_map.get(s, '#3498db') for s in severity_counts.index]),
                textinfo='label+percent',
                textfont=dict(size=10),
            )])
            fig2.update_layout(
                margin=dict(l=10, r=10, t=10, b=10),
                height=220,
                paper_bgcolor='rgba(0,0,0,0)',
                showlegend=False,
                annotations=[dict(text='Cases', x=0.5, y=0.5, font_size=12, showarrow=False)],
            )
            st.plotly_chart(fig2, use_container_width=True, key="home_severity_chart")
        except Exception:
            st.info("No severity data available.")


# ---------------------------------------------------------------------------
# Page Router
# ---------------------------------------------------------------------------
def route_page(page_name: str) -> None:
    """Route to the appropriate page module."""
    page_map = {
        "🏠 Home": render_home,
        "📚 KB Assistant": "app.pages.kb_assistant",
        "🔍 Investigation Console": "app.pages.investigation_console",
        "📊 Case Dashboard": "app.pages.case_dashboard",
        "📋 Case Detail": "app.pages.case_detail",
        "📝 Reporting Workspace": "app.pages.reporting_workspace",
        "📋 Audit Logs": "app.pages.audit_logs",
        "🏗️ Architecture": "app.pages.architecture_view",
    }

    if page_name == "🏠 Home":
        render_home()
    else:
        module_name = page_map.get(page_name)
        if module_name:
            try:
                module = __import__(module_name, fromlist=["render"])
                module.render()
            except Exception as e:
                st.error(f"Error loading page '{page_name}': {e}")
                st.info("Please check that the page module exists and has a `render()` function.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    """Main entry point."""
    init_session_state()

    # Render sidebar and get selected page
    selected_page = render_sidebar()

    # Route to selected page
    route_page(selected_page)


if __name__ == "__main__":
    main()
