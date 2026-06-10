"""Output formatting functions."""

from decimal import Decimal
from typing import Any, Dict, List


def format_currency(amount: Decimal, currency: str = "MYR") -> str:
    """Format amount as currency string."""
    return f"{currency} {amount:,.2f}"


def format_risk_score(score: float) -> str:
    """Format risk score with level."""
    if score >= 0.8:
        level = "CRITICAL"
    elif score >= 0.6:
        level = "HIGH"
    elif score >= 0.3:
        level = "MEDIUM"
    else:
        level = "LOW"
    return f"{score:.2f} ({level})"


def format_table(data: List[Dict[str, Any]], columns: List[str]) -> str:
    """Format data as text table."""
    if not data:
        return "No data"
    lines = [" | ".join(columns), "-" * 40]
    for row in data:
        lines.append(" | ".join(str(row.get(c, "")) for c in columns))
    return "\n".join(lines)
