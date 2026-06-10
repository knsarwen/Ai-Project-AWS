"""Navigation sidebar component with CIMB branding."""

import streamlit as st
from datetime import datetime


CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"


def render_sidebar() -> str:
    """Render the navigation sidebar with CIMB branding and role selector.

    Returns the selected navigation page.
    """
    with st.sidebar:
        # CIMB Brand Header
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, {CIMB_DARK} 0%, #16213e 100%);
                padding: 20px 15px;
                border-radius: 10px;
                margin-bottom: 15px;
                border-left: 4px solid {CIMB_RED};
            ">
                <div style="font-size: 12px; color: {CIMB_GOLD}; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 5px;">CIMB Bank Berhad</div>
                <div style="font-size: 22px; font-weight: 800; color: white; letter-spacing: 1px;">RegIntel AI</div>
                <div style="font-size: 11px; color: #8892b0; margin-top: 5px;">Agentic Compliance Intelligence</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # System Status
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 15px; padding: 8px 12px; background: #0f3460; border-radius: 6px;">
                <div style="width: 8px; height: 8px; background: #4ecca3; border-radius: 50%; animation: pulse 2s infinite;"></div>
                <span style="font-size: 12px; color: #ccd6f6;">All Systems Operational</span>
            </div>
            <style>@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }</style>
            """,
            unsafe_allow_html=True,
        )

        # Role Selector
        st.markdown("<div style='font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 5px;'>Select Role</div>", unsafe_allow_html=True)

        role_options = [
            "Compliance Analyst",
            "Compliance Officer",
            "AML Manager",
            "Auditor",
        ]
        role_icons = {"Compliance Analyst": "👤", "Compliance Officer": "🛡️", "AML Manager": "👑", "Auditor": "📋"}

        selected_role = st.selectbox(
            "Role",
            role_options,
            label_visibility="collapsed",
            key="role_selector",
        )

        # Store role in session state
        st.session_state.user_role = selected_role

        st.markdown(
            f"""
            <div style="padding: 8px 12px; background: #16213e; border-radius: 6px; margin: 10px 0 15px 0; border: 1px solid #0f3460;">
                <span style="font-size: 13px;">{role_icons[selected_role]}</span>
                <span style="font-size: 12px; color: #ccd6f6; margin-left: 6px;">{selected_role}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        # Navigation
        st.markdown("<div style='font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;'>Navigation</div>", unsafe_allow_html=True)

        nav_options = [
            "🏠 Home",
            "📚 KB Assistant",
            "🔍 Investigation Console",
            "📊 Case Dashboard",
            "📋 Case Detail",
            "📝 Reporting Workspace",
            "📋 Audit Logs",
            "🏗️ Architecture",
        ]

        selected_page = st.radio(
            "Navigation",
            nav_options,
            label_visibility="collapsed",
            key="nav_radio",
        )

        st.markdown("---")

        # Quick Stats in Sidebar
        st.markdown("<div style='font-size: 11px; color: #8892b0; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;'>Quick Stats</div>", unsafe_allow_html=True)

        # Load data for quick stats
        try:
            import pandas as pd
            cases_df = pd.read_csv("/mnt/agents/output/regintel-ai-cimb/data/cases.csv")
            open_cases = len(cases_df[cases_df['status'].isin(['Open', 'In_Progress', 'Escalated'])])
            high_risk = len(cases_df[cases_df['severity'].isin(['Critical', 'High'])])

            st.markdown(
                f"""
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 15px;">
                    <div style="background: #16213e; padding: 10px; border-radius: 6px; text-align: center; border: 1px solid #0f3460;">
                        <div style="font-size: 18px; font-weight: 700; color: {CIMB_RED};">{open_cases}</div>
                        <div style="font-size: 10px; color: #8892b0;">Open Cases</div>
                    </div>
                    <div style="background: #16213e; padding: 10px; border-radius: 6px; text-align: center; border: 1px solid #0f3460;">
                        <div style="font-size: 18px; font-weight: 700; color: #f39c12;">{high_risk}</div>
                        <div style="font-size: 10px; color: #8892b0;">High Risk</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        except Exception:
            pass

        # Footer
        st.markdown("---")
        st.markdown(
            f"""
            <div style="text-align: center; color: #8892b0; font-size: 10px;">
                <div>RegIntel AI v2.1.0</div>
                <div style="margin-top: 3px;">CIMB Bank Berhad</div>
                <div style="margin-top: 3px;">{datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected_page
