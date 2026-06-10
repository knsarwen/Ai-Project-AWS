"""Evidence display panel with progress tracking."""

import streamlit as st
import pandas as pd
import json
from typing import List, Dict, Optional

CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"


def load_evidence_checklist() -> List[Dict]:
    """Load evidence checklist from JSON file."""
    try:
        with open("/mnt/agents/output/regintel-ai-cimb/data/evidence_checklist.json") as f:
            return json.load(f)
    except Exception:
        return []


def render_evidence_progress(evidence_items: List[Dict], title: str = "Evidence Completeness") -> float:
    """Render evidence progress bar and summary.

    Returns the completion percentage (0-100).
    """
    if not evidence_items:
        st.info("No evidence items found.")
        return 0.0

    total = len(evidence_items)
    available = sum(1 for item in evidence_items if item.get("availability_status", "").lower() in ["available", "complete"])
    pending = sum(1 for item in evidence_items if item.get("availability_status", "").lower() == "pending")
    missing = sum(1 for item in evidence_items if item.get("availability_status", "").lower() in ["missing", "incomplete"])

    completion_pct = (available / total) * 100 if total > 0 else 0

    # Summary cards
    st.markdown(
        f"""
        <div style="margin-bottom: 15px;">
            <div style="font-size: 14px; font-weight: 600; color: {CIMB_DARK}; margin-bottom: 10px;">{title}</div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;">
                <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 10px; text-align: center;">
                    <div style="font-size: 20px; font-weight: 700; color: #16a34a;">{available}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Available</div>
                </div>
                <div style="background: #fefce8; border: 1px solid #fde68a; border-radius: 8px; padding: 10px; text-align: center;">
                    <div style="font-size: 20px; font-weight: 700; color: #ca8a04;">{pending}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Pending</div>
                </div>
                <div style="background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 10px; text-align: center;">
                    <div style="font-size: 20px; font-weight: 700; color: {CIMB_RED};">{missing}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Missing</div>
                </div>
                <div style="background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 10px; text-align: center;">
                    <div style="font-size: 20px; font-weight: 700; color: #2563eb;">{total}</div>
                    <div style="font-size: 10px; color: #64748b; text-transform: uppercase;">Total</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar
    progress_color = "#16a34a" if completion_pct >= 80 else "#f39c12" if completion_pct >= 50 else CIMB_RED
    st.markdown(
        f"""
        <div style="margin: 15px 0;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                <span style="font-size: 12px; color: #64748b;">Completion</span>
                <span style="font-size: 12px; font-weight: 600; color: {progress_color};">{completion_pct:.0f}%</span>
            </div>
            <div style="width: 100%; height: 8px; background: #e2e8f0; border-radius: 4px; overflow: hidden;">
                <div style="width: {completion_pct}%; height: 100%; background: linear-gradient(90deg, {progress_color}, {progress_color}dd); border-radius: 4px; transition: width 0.5s ease;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    return completion_pct


def render_evidence_checklist_table(evidence_items: List[Dict], show_checkboxes: bool = False) -> None:
    """Render evidence items as an expandable table."""
    for i, item in enumerate(evidence_items):
        ev_type = item.get("evidence_type", "Unknown").replace("_", " ")
        status = item.get("availability_status", "Unknown")
        mandatory = item.get("mandatory_flag", False)
        source = item.get("source_system", "Unknown").replace("_", " ")

        # Status styling
        status_colors = {
            "available": ("#16a34a", "#f0fdf4", "#bbf7d0"),
            "complete": ("#16a34a", "#f0fdf4", "#bbf7d0"),
            "pending": ("#ca8a04", "#fefce8", "#fde68a"),
            "missing": (CIMB_RED, "#fef2f2", "#fecaca"),
            "incomplete": (CIMB_RED, "#fef2f2", "#fecaca"),
            "not_applicable": ("#64748b", "#f1f5f9", "#cbd5e1"),
        }
        status_lower = status.lower()
        text_color, bg_color, border_color = status_colors.get(status_lower, ("#64748b", "#f1f5f9", "#cbd5e1"))

        mandatory_badge = "<span style='background: #fecaca; color: #dc2626; padding: 2px 8px; border-radius: 4px; font-size: 10px; font-weight: 600; margin-left: 8px;'>MANDATORY</span>" if mandatory else ""

        expander_label = f"{ev_type} {mandatory_badge} — <span style='color: {text_color}; background: {bg_color}; padding: 2px 8px; border-radius: 4px; font-size: 11px; border: 1px solid {border_color};'>{status}</span>"

        with st.expander(f"📎 {ev_type} — {status}"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Type:** {ev_type}")
                st.markdown(f"**Source System:** {source}")
                st.markdown(f"**Mandatory:** {'Yes' if mandatory else 'No'}")
            with col2:
                st.markdown(
                    f"""
                    <div style="text-align: center; padding: 10px; background: {bg_color}; border-radius: 8px; border: 1px solid {border_color};">
                        <div style="font-size: 11px; color: #64748b;">Status</div>
                        <div style="font-size: 14px; font-weight: 600; color: {text_color};">{status}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            if show_checkboxes:
                checked = status.lower() in ["available", "complete"]
                st.checkbox("Mark as collected", value=checked, key=f"ev_check_{i}")


def render_evidence_panel(evidence_items: Optional[List[Dict]] = None, case_type: Optional[str] = None) -> None:
    """Render complete evidence panel with progress and checklist.

    Args:
        evidence_items: Pre-filtered evidence items, or None to load all
        case_type: If provided, filter evidence by case type
    """
    if evidence_items is None:
        all_items = load_evidence_checklist()
        if case_type:
            evidence_items = [item for item in all_items if item.get("case_type", "") == case_type]
        else:
            evidence_items = all_items

    render_evidence_progress(evidence_items)
    st.markdown("---")
    render_evidence_checklist_table(evidence_items, show_checkboxes=True)


def render_risk_score_gauge(score: float, max_score: float = 100.0) -> None:
    """Render a visual risk score gauge.

    Args:
        score: Risk score value
        max_score: Maximum possible score
    """
    percentage = min(score / max_score * 100, 100)

    if percentage >= 80:
        color = CIMB_RED
        label = "CRITICAL"
    elif percentage >= 60:
        color = "#e74c3c"
        label = "HIGH"
    elif percentage >= 40:
        color = "#f39c12"
        label = "MEDIUM"
    elif percentage >= 20:
        color = "#3498db"
        label = "LOW-MEDIUM"
    else:
        color = "#16a34a"
        label = "LOW"

    st.markdown(
        f"""
        <div style="
            background: white;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.08);
            text-align: center;
        ">
            <div style="font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;">Risk Score</div>
            <div style="
                width: 140px;
                height: 140px;
                margin: 0 auto;
                border-radius: 50%;
                background: conic-gradient({color} {percentage * 3.6}deg, #e2e8f0 0deg);
                display: flex;
                align-items: center;
                justify-content: center;
                position: relative;
            ">
                <div style="
                    width: 110px;
                    height: 110px;
                    border-radius: 50%;
                    background: white;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                ">
                    <div style="font-size: 32px; font-weight: 800; color: {color};">{score:.0f}</div>
                    <div style="font-size: 10px; color: #64748b;">/ {max_score:.0f}</div>
                </div>
            </div>
            <div style="
                margin-top: 12px;
                display: inline-block;
                padding: 4px 16px;
                border-radius: 20px;
                background: {color}15;
                border: 1px solid {color}40;
                color: {color};
                font-size: 14px;
                font-weight: 700;
            ">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
