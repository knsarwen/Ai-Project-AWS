"""Case Dashboard page with filterable table, charts, and SLA tracking."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
DATA_DIR = "/mnt/agents/output/regintel-ai-cimb/data"


def load_cases() -> pd.DataFrame:
    """Load cases data from CSV."""
    return pd.read_csv(f"{DATA_DIR}/cases.csv")


def severity_badge_html(severity: str) -> str:
    """Generate HTML for severity badge."""
    colors = {
        "Critical": (CIMB_RED, "#fef2f2", "#fecaca"),
        "High": ("#e74c3c", "#fef2f2", "#fecaca"),
        "Medium": ("#f39c12", "#fefce8", "#fde68a"),
        "Low": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    }
    text_color, bg_color, border_color = colors.get(severity, ("#64748b", "#f1f5f9", "#cbd5e1"))
    return f"<span style='display: inline-block; padding: 3px 10px; border-radius: 6px; background: {bg_color}; border: 1px solid {border_color}; color: {text_color}; font-size: 11px; font-weight: 600; text-transform: uppercase;'>{severity}</span>"


def status_badge_html(status: str) -> str:
    """Generate HTML for status badge."""
    colors = {
        "Open": ("#2563eb", "#eff6ff", "#bfdbfe"),
        "In_Progress": ("#f39c12", "#fefce8", "#fde68a"),
        "Pending_Approval": (CIMB_GOLD, "#fefce8", "#fde68a"),
        "Escalated": (CIMB_RED, "#fef2f2", "#fecaca"),
        "Closed": ("#16a34a", "#f0fdf4", "#bbf7d0"),
        "Under_Review": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
    }
    text_color, bg_color, border_color = colors.get(status, ("#64748b", "#f1f5f9", "#cbd5e1"))
    label = status.replace("_", " ").title()
    return f"<span style='display: inline-block; padding: 3px 10px; border-radius: 6px; background: {bg_color}; border: 1px solid {border_color}; color: {text_color}; font-size: 11px; font-weight: 600;'>{label}</span>"


def sla_indicator(due_date: str) -> str:
    """Generate SLA indicator HTML."""
    try:
        due = pd.to_datetime(due_date)
        now = pd.Timestamp.now()
        days = (due - now).days
        if days < 0:
            return f"<span style='color: {CIMB_RED}; font-weight: 700;'>OVERDUE {abs(days)}d</span>"
        elif days <= 2:
            return f"<span style='color: #e74c3c; font-weight: 600;'>{days}d left</span>"
        elif days <= 5:
            return f"<span style='color: #f39c12; font-weight: 600;'>{days}d left</span>"
        else:
            return f"<span style='color: #16a34a;'>{days}d left</span>"
    except Exception:
        return "<span style='color: #94a3b8;'>N/A</span>"


# ---------------------------------------------------------------------------
# Main Render
# ---------------------------------------------------------------------------
def render() -> None:
    """Render the Case Dashboard page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Compliance Operations</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">📊 Case Dashboard</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">View, filter, and manage all compliance cases</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cases_df = load_cases()
    cases_df['created_at'] = pd.to_datetime(cases_df['created_at'], errors='coerce')
    cases_df['due_date'] = pd.to_datetime(cases_df['due_date'], errors='coerce')
    cases_df['updated_at'] = pd.to_datetime(cases_df['updated_at'], errors='coerce')

    # Summary metrics
    total = len(cases_df)
    open_cases = len(cases_df[cases_df['status'].isin(['Open', 'In_Progress'])])
    escalated = len(cases_df[cases_df['status'] == 'Escalated'])
    closed_this_month = len(cases_df[(cases_df['status'] == 'Closed') & (cases_df['updated_at'] >= pd.Timestamp.now() - pd.Timedelta(days=30))])
    overdue = len(cases_df[cases_df['due_date'] < pd.Timestamp.now()])
    critical = len(cases_df[cases_df['severity'] == 'Critical'])

    cols = st.columns(6)
    metrics = [
        ("Total Cases", total, "📁", CIMB_DARK),
        ("Open", open_cases, "📂", "#2563eb"),
        ("Escalated", escalated, "⬆️", CIMB_RED),
        ("Closed (30d)", closed_this_month, "✅", "#16a34a"),
        ("Overdue", overdue, "⚠️", "#f39c12"),
        ("Critical", critical, "🔴", CIMB_RED),
    ]
    for col, (label, value, icon, color) in zip(cols, metrics):
        col.markdown(
            f"""
            <div style="background: white; border-radius: 10px; padding: 14px; box-shadow: 0 1px 6px rgba(0,0,0,0.06); text-align: center; border-top: 3px solid {color};">
                <div style="font-size: 20px;">{icon}</div>
                <div style="font-size: 22px; font-weight: 700; color: {CIMB_DARK};">{value}</div>
                <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-bottom: 15px;'></div>", unsafe_allow_html=True)

    # Filters
    st.markdown("<div style='font-size: 12px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px;'>Filters</div>", unsafe_allow_html=True)
    f_col1, f_col2, f_col3, f_col4 = st.columns(4)
    with f_col1:
        status_filter = st.multiselect("Status", cases_df['status'].unique().tolist(), default=[], placeholder="All Statuses")
    with f_col2:
        severity_filter = st.multiselect("Severity", cases_df['severity'].unique().tolist(), default=[], placeholder="All Severities")
    with f_col3:
        type_filter = st.multiselect("Case Type", cases_df['case_type'].unique().tolist(), default=[], placeholder="All Types")
    with f_col4:
        owner_filter = st.multiselect("Owner", cases_df['owner'].dropna().unique().tolist(), default=[], placeholder="All Owners")

    # Apply filters
    filtered = cases_df.copy()
    if status_filter:
        filtered = filtered[filtered['status'].isin(status_filter)]
    if severity_filter:
        filtered = filtered[filtered['severity'].isin(severity_filter)]
    if type_filter:
        filtered = filtered[filtered['case_type'].isin(type_filter)]
    if owner_filter:
        filtered = filtered[filtered['owner'].isin(owner_filter)]

    st.markdown(f"<div style='font-size: 12px; color: #64748b; margin-bottom: 10px;'>Showing <strong>{len(filtered)}</strong> of {total} cases</div>", unsafe_allow_html=True)

    # Cases table with styled HTML
    display_df = filtered[['case_id', 'customer_id', 'case_type', 'severity', 'status', 'owner', 'risk_score', 'created_at', 'due_date']].copy()

    st.markdown("#### Case List")
    for _, row in display_df.iterrows():
        st.markdown(
            f"""
            <div style="background: white; border-radius: 10px; padding: 14px 18px; margin-bottom: 8px; box-shadow: 0 1px 6px rgba(0,0,0,0.04); border-left: 4px solid {'#e74c3c' if row['severity'] in ['Critical', 'High'] else '#f39c12' if row['severity'] == 'Medium' else '#16a34a'};">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <div>
                            <div style="font-size: 13px; font-weight: 700; color: {CIMB_DARK};">{row['case_id']}</div>
                            <div style="font-size: 11px; color: #64748b;">{row['customer_id']} | {row['case_type'].replace('_', ' ')}</div>
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 8px;">
                        {severity_badge_html(row['severity'])}
                        {status_badge_html(row['status'])}
                    </div>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 8px; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; gap: 15px;">
                        <span style="font-size: 11px; color: #64748b;">👤 {row['owner']}</span>
                        <span style="font-size: 11px; color: #64748b;">📅 {row['created_at'].strftime('%Y-%m-%d') if pd.notna(row['created_at']) else 'N/A'}</span>
                        <span style="font-size: 11px; color: #64748b;">Risk: {row['risk_score']}</span>
                    </div>
                    <div style="font-size: 11px;">{sla_indicator(row['due_date'])}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Detail expanders for each case
    for _, row in filtered.head(5).iterrows():
        with st.expander(f"View details for {row['case_id']} — {row['description'][:80]}..."):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Case ID:** {row['case_id']}")
                st.markdown(f"**Customer:** {row['customer_id']}")
                st.markdown(f"**Type:** {row['case_type'].replace('_', ' ')}")
                st.markdown(f"**Severity:** {row['severity']}")
            with c2:
                st.markdown(f"**Status:** {row['status'].replace('_', ' ')}")
                st.markdown(f"**Owner:** {row['owner']}")
                st.markdown(f"**Risk Score:** {row['risk_score']}")
                st.markdown(f"**Due Date:** {row['due_date']}")
            st.markdown(f"**Description:** {row['description']}")
            st.markdown(f"**Root Cause:** {row['root_cause']}")
            st.markdown(f"**Recommended Action:** {row['recommended_action']}")

    st.markdown("---")

    # Charts
    st.markdown("### Analytics")
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("#### Cases by Type")
        type_counts = cases_df['case_type'].value_counts()
        fig = go.Figure(data=[go.Bar(
            x=type_counts.values,
            y=[t.replace('_', ' ') for t in type_counts.index],
            orientation='h',
            marker=dict(color=[CIMB_RED, '#e74c3c', '#f39c12', '#3498db', '#8b5cf6', '#16a34a'][:len(type_counts)]),
        )])
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=250,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11),
            showlegend=False,
            xaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig, use_container_width=True, key="case_dashboard_type_chart")

    with chart_col2:
        st.markdown("#### Cases by Severity")
        sev_counts = cases_df['severity'].value_counts()
        colors_map = {"Critical": CIMB_RED, "High": "#e74c3c", "Medium": "#f39c12", "Low": "#16a34a"}
        fig2 = go.Figure(data=[go.Pie(
            labels=sev_counts.index,
            values=sev_counts.values,
            hole=0.55,
            marker=dict(colors=[colors_map.get(s, '#3498db') for s in sev_counts.index]),
            textinfo='label+percent',
            textfont=dict(size=11),
        )])
        fig2.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            height=250,
            paper_bgcolor='rgba(0,0,0,0)',
            showlegend=False,
            annotations=[dict(text='Cases', x=0.5, y=0.5, font_size=12, showarrow=False)],
        )
        st.plotly_chart(fig2, use_container_width=True, key="case_dashboard_severity_chart")

    # Status distribution bar chart
    st.markdown("#### Case Status Distribution")
    status_counts = cases_df['status'].value_counts()
    status_colors_map = {
        "Open": "#2563eb", "In_Progress": "#f39c12", "Pending_Approval": CIMB_GOLD,
        "Escalated": CIMB_RED, "Closed": "#16a34a", "Under_Review": "#8b5cf6"
    }
    fig3 = go.Figure(data=[go.Bar(
        x=[s.replace('_', ' ') for s in status_counts.index],
        y=status_counts.values,
        marker=dict(color=[status_colors_map.get(s, '#64748b') for s in status_counts.index]),
    )])
    fig3.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        height=220,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11),
        showlegend=False,
        yaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
        xaxis=dict(showgrid=False),
    )
    st.plotly_chart(fig3, use_container_width=True, key="case_dashboard_status_chart")


if __name__ == "__main__":
    render()
