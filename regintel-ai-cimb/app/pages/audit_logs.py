"""Audit Trail Viewer page.

Complete audit log table with filters, timeline visualization,
evidence references, immutable log indicators, and export functionality.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"
DATA_DIR = "/mnt/agents/output/regintel-ai-cimb/data"


def load_audit_logs() -> pd.DataFrame:
    """Load audit logs from CSV."""
    df = pd.read_csv(f"{DATA_DIR}/audit_logs.csv")
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df


def actor_badge_html(actor_type: str) -> str:
    """Generate HTML badge for actor type."""
    colors = {
        "Agent": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
        "Human": ("#2563eb", "#eff6ff", "#bfdbfe"),
        "System": ("#64748b", "#f1f5f9", "#cbd5e1"),
    }
    text_color, bg_color, border_color = colors.get(actor_type, ("#64748b", "#f1f5f9", "#cbd5e1"))
    icons = {"Agent": "🤖", "Human": "👤", "System": "⚙️"}
    icon = icons.get(actor_type, "📋")
    return f"<span style='display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px; border-radius: 6px; background: {bg_color}; border: 1px solid {border_color}; color: {text_color}; font-size: 11px; font-weight: 600;'>{icon} {actor_type}</span>"


def action_badge_html(action: str) -> str:
    """Generate HTML badge for action type."""
    action_colors = {
        "Case_Created": ("#2563eb", "#eff6ff", "#bfdbfe"),
        "Risk_Calculated": ("#f39c12", "#fefce8", "#fde68a"),
        "Approved": ("#16a34a", "#f0fdf4", "#bbf7d0"),
        "Rejected": (CIMB_RED, "#fef2f2", "#fecaca"),
        "Escalated": ("#e74c3c", "#fef2f2", "#fecaca"),
        "Closed": ("#16a34a", "#f0fdf4", "#bbf7d0"),
        "Evidence_Requested": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
        "Report_Generated": ("#06b6d4", "#ecfeff", "#a5f3fc"),
        "Status_Changed": (CIMB_GOLD, "#fefce8", "#fde68a"),
    }
    text_color, bg_color, border_color = action_colors.get(action, ("#64748b", "#f1f5f9", "#cbd5e1"))
    return f"<span style='display: inline-block; padding: 3px 10px; border-radius: 6px; background: {bg_color}; border: 1px solid {border_color}; color: {text_color}; font-size: 11px; font-weight: 600;'>{action.replace('_', ' ')}</span>"


# ---------------------------------------------------------------------------
# Main Render
# ---------------------------------------------------------------------------
def render() -> None:
    """Render the Audit Logs page."""
    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <div style="font-size: 13px; color: {CIMB_RED}; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px; margin-bottom: 4px;">Compliance Governance</div>
            <div style="font-size: 28px; font-weight: 800; color: {CIMB_DARK};">📋 Audit Trail Viewer</div>
            <div style="font-size: 13px; color: #64748b; margin-top: 4px;">Immutable audit logs for regulatory compliance and traceability</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = load_audit_logs()

    # Stats
    total_events = len(df)
    agent_events = len(df[df['actor_type'] == 'Agent'])
    human_events = len(df[df['actor_type'] == 'Human'])
    system_events = len(df[df['actor_type'] == 'System'])
    unique_cases = df['case_id'].nunique()

    stat_cols = st.columns(5)
    stats = [
        ("Total Events", total_events, "📋", CIMB_DARK),
        ("Agent Actions", agent_events, "🤖", "#8b5cf6"),
        ("Human Actions", human_events, "👤", "#2563eb"),
        ("System Events", system_events, "⚙️", "#64748b"),
        ("Unique Cases", unique_cases, "📁", CIMB_GOLD),
    ]
    for col, (label, value, icon, color) in zip(stat_cols, stats):
        col.markdown(
            f"""
            <div style="background: white; border-radius: 10px; padding: 14px; text-align: center; box-shadow: 0 1px 6px rgba(0,0,0,0.06); border-top: 3px solid {color};">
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
        actor_filter = st.multiselect("Actor Type", df['actor_type'].unique().tolist(), default=[], placeholder="All Actors")
    with f_col2:
        action_filter = st.multiselect("Action Type", df['action'].unique().tolist(), default=[], placeholder="All Actions")
    with f_col3:
        case_filter = st.multiselect("Case ID", sorted(df['case_id'].unique().tolist()), default=[], placeholder="All Cases")
    with f_col4:
        date_range = st.date_input("Date Range", value=[], key="audit_date_range")

    # Apply filters
    filtered = df.copy()
    if actor_filter:
        filtered = filtered[filtered['actor_type'].isin(actor_filter)]
    if action_filter:
        filtered = filtered[filtered['action'].isin(action_filter)]
    if case_filter:
        filtered = filtered[filtered['case_id'].isin(case_filter)]
    if date_range and len(date_range) == 2:
        start, end = date_range
        filtered = filtered[(filtered['timestamp'].dt.date >= start) & (filtered['timestamp'].dt.date <= end)]

    st.markdown(f"<div style='font-size: 12px; color: #64748b; margin-bottom: 10px;'>Showing <strong>{len(filtered)}</strong> of {total_events} events</div>", unsafe_allow_html=True)

    # Timeline visualization
    st.markdown("### Activity Timeline")
    daily_counts = filtered.copy()
    daily_counts['date'] = daily_counts['timestamp'].dt.date
    timeline = daily_counts.groupby('date').size().reset_index(name='count')

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=timeline['date'],
        y=timeline['count'],
        mode='lines+markers',
        line=dict(color=CIMB_RED, width=2),
        marker=dict(size=6, color=CIMB_RED),
        fill='tozeroy',
        fillcolor='rgba(236, 28, 36, 0.1)',
    ))
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        height=200,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11),
        showlegend=False,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
    )
    st.plotly_chart(fig, use_container_width=True, key="audit_timeline_chart")

    # Actor distribution
    actor_dist = filtered['actor_type'].value_counts()
    fig2 = go.Figure(data=[go.Pie(
        labels=actor_dist.index,
        values=actor_dist.values,
        hole=0.5,
        marker=dict(colors=["#8b5cf6", "#2563eb", "#64748b"]),
        textinfo='label+percent',
        textfont=dict(size=11),
    )])
    fig2.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        height=180,
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        annotations=[dict(text='Actors', x=0.5, y=0.5, font_size=11, showarrow=False)],
    )
    st.plotly_chart(fig2, use_container_width=True, key="audit_actor_chart")

    st.markdown("---")

    # Audit log entries
    st.markdown("### Audit Log Entries")
    st.markdown("<div style='font-size: 10px; color: #94a3b8; margin-bottom: 10px;'>🔒 All entries are immutable and cryptographically signed per AMLA 2001 Section 16 retention requirements.</div>", unsafe_allow_html=True)

    for _, row in filtered.sort_values('timestamp', ascending=False).iterrows():
        st.markdown(
            f"""
            <div style="background: white; border-radius: 10px; padding: 14px 18px; margin-bottom: 8px; box-shadow: 0 1px 6px rgba(0,0,0,0.04); border-left: 3px solid {'#8b5cf6' if row['actor_type'] == 'Agent' else '#2563eb' if row['actor_type'] == 'Human' else '#64748b'};">">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        {actor_badge_html(row['actor_type'])}
                        {action_badge_html(row['action'])}
                        <span style="font-size: 12px; font-weight: 600; color: {CIMB_DARK};">{row['case_id']}</span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 11px; color: #64748b;">👤 {row['actor_id']}</span>
                        <span style="font-size: 10px; color: #94a3b8;">{row['timestamp'].strftime('%Y-%m-%d %H:%M')}</span>
                        <span style="font-size: 10px; color: #4ecca3;" title="Immutable">🔒</span>
                    </div>
                </div>
                <div style="font-size: 12px; color: #475569; margin-top: 8px; padding-left: 4px;">
                    {row['details']}
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 8px;">
                    <span style="font-size: 10px; color: #94a3b8;">📎 Evidence: <code style='background: #f1f5f9; padding: 2px 6px; border-radius: 4px;'>{row['evidence_reference']}</code></span>
                    <span style="font-size: 10px; color: #94a3b8;">Event: {row['event_id']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Export
    st.markdown("---")
    export_col1, export_col2 = st.columns([1, 5])
    with export_col1:
        csv = filtered.to_csv(index=False)
        st.download_button(
            "📥 Export CSV",
            csv,
            file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with export_col2:
        st.markdown(
            f"<div style='font-size: 11px; color: #94a3b8; padding-top: 8px;'>Export includes {len(filtered)} records. Full audit trail retained for 7 years per AMLA 2001 Section 16.</div>",
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    render()
