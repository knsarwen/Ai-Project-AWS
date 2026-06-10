"""Status and severity badge components for CIMB RegIntel AI."""

import streamlit as st

CIMB_RED = "#EC1C24"
CIMB_DARK = "#1a1a2e"
CIMB_GOLD = "#C5A572"


# Color mapping for severities
SEVERITY_COLORS = {
    "critical": (CIMB_RED, "#fef2f2", "#fecaca"),
    "high": ("#e74c3c", "#fef2f2", "#fecaca"),
    "medium": ("#f39c12", "#fefce8", "#fde68a"),
    "low": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "info": ("#2563eb", "#eff6ff", "#bfdbfe"),
    "default": ("#64748b", "#f1f5f9", "#cbd5e1"),
}

# Color mapping for statuses
STATUS_COLORS = {
    "open": ("#2563eb", "#eff6ff", "#bfdbfe"),
    "in_progress": ("#f39c12", "#fefce8", "#fde68a"),
    "pending_approval": (CIMB_GOLD, "#fefce8", "#fde68a"),
    "escalated": (CIMB_RED, "#fef2f2", "#fecaca"),
    "closed": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "rejected": (CIMB_RED, "#fef2f2", "#fecaca"),
    "approved": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "under_review": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
    "completed": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "overdue": (CIMB_RED, "#fef2f2", "#fecaca"),
    "expired": (CIMB_RED, "#fef2f2", "#fecaca"),
    "complete": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "active": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "dormant": ("#64748b", "#f1f5f9", "#cbd5e1"),
    "pending": ("#f39c12", "#fefce8", "#fde68a"),
    "missing": (CIMB_RED, "#fef2f2", "#fecaca"),
    "available": ("#16a34a", "#f0fdf4", "#bbf7d0"),
    "not_applicable": ("#64748b", "#f1f5f9", "#cbd5e1"),
}


def render_badge(label: str, text_color: str, bg_color: str, border_color: str) -> str:
    """Render a styled badge as HTML."""
    return f"""
    <span style="
        display: inline-block;
        padding: 3px 10px;
        border-radius: 6px;
        background: {bg_color};
        border: 1px solid {border_color};
        color: {text_color};
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    ">{label}</span>
    """


def render_severity_badge(severity: str) -> str:
    """Render a severity badge (Critical, High, Medium, Low)."""
    sev_lower = severity.lower().strip()
    text_color, bg_color, border_color = SEVERITY_COLORS.get(sev_lower, SEVERITY_COLORS["default"])
    label = severity.upper()
    # Add icon based on severity
    icons = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
    icon = icons.get(sev_lower, "")
    return render_badge(f"{icon} {label}" if icon else label, text_color, bg_color, border_color)


def render_status_badge(status: str) -> str:
    """Render a status badge with color coding."""
    status_lower = status.lower().replace(" ", "_").replace("-", "_").strip()
    text_color, bg_color, border_color = STATUS_COLORS.get(status_lower, STATUS_COLORS["default"])
    label = status.replace("_", " ").title()
    return render_badge(label, text_color, bg_color, border_color)


def render_risk_badge(score: float) -> str:
    """Render a risk score badge based on numeric value (0-1 or 0-100)."""
    if score <= 1.0:
        score = score * 100
    if score >= 80:
        return render_severity_badge("critical")
    elif score >= 60:
        return render_severity_badge("high")
    elif score >= 40:
        return render_severity_badge("medium")
    else:
        return render_severity_badge("low")


def render_sla_badge(days_remaining: int) -> str:
    """Render an SLA badge based on days remaining."""
    if days_remaining < 0:
        return render_badge(f"OVERDUE {abs(days_remaining)}d", CIMB_RED, "#fef2f2", "#fecaca")
    elif days_remaining <= 2:
        return render_badge(f"DUE SOON ({days_remaining}d)", "#e74c3c", "#fef2f2", "#fecaca")
    elif days_remaining <= 5:
        return render_badge(f"{days_remaining}d left", "#f39c12", "#fefce8", "#fde68a")
    else:
        return render_badge(f"{days_remaining}d left", "#16a34a", "#f0fdf4", "#bbf7d0")


def render_kyc_status_badge(status: str) -> str:
    """Render a KYC status badge."""
    status_lower = status.lower().strip()
    mapping = {
        "complete": ("#16a34a", "#f0fdf4", "#bbf7d0"),
        "incomplete": ("#f39c12", "#fefce8", "#fde68a"),
        "expired": (CIMB_RED, "#fef2f2", "#fecaca"),
        "pending_review": ("#2563eb", "#eff6ff", "#bfdbfe"),
        "under_review": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
    }
    text_color, bg_color, border_color = mapping.get(status_lower, STATUS_COLORS["default"])
    label = status.replace("_", " ").title()
    icons = {"complete": "✅", "incomplete": "⚠️", "expired": "❌", "pending_review": "⏳", "under_review": "🔍"}
    icon = icons.get(status_lower, "")
    return render_badge(f"{icon} {label}" if icon else label, text_color, bg_color, border_color)


def render_actor_badge(actor_type: str) -> str:
    """Render an actor type badge (Agent, Human, System)."""
    actor_lower = actor_type.lower().strip()
    mapping = {
        "agent": ("#8b5cf6", "#f5f3ff", "#ddd6fe"),
        "human": ("#2563eb", "#eff6ff", "#bfdbfe"),
        "system": ("#64748b", "#f1f5f9", "#cbd5e1"),
    }
    text_color, bg_color, border_color = mapping.get(actor_lower, STATUS_COLORS["default"])
    icons = {"agent": "🤖", "human": "👤", "system": "⚙️"}
    icon = icons.get(actor_lower, "")
    return render_badge(f"{icon} {actor_type.title()}", text_color, bg_color, border_color)


def render_priority_indicator(priority: str) -> str:
    """Render a priority indicator with colored dot."""
    p_lower = priority.lower().strip()
    colors = {
        "critical": CIMB_RED,
        "high": "#e74c3c",
        "medium": "#f39c12",
        "low": "#16a34a",
    }
    color = colors.get(p_lower, "#64748b")
    return f"""
    <span style="display: inline-flex; align-items: center; gap: 6px;">
        <span style="width: 8px; height: 8px; background: {color}; border-radius: 50%; display: inline-block;"></span>
        <span style="font-size: 12px; font-weight: 500; color: {color};">{priority.title()}</span>
    </span>
    """
