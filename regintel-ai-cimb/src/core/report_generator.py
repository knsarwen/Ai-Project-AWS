"""Report template engine for regulatory reporting."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates regulatory reports with structured templates.

    Produces STR, CTR, and internal compliance reports with
    proper formatting and BNM-mandated sections.
    """

    def __init__(self) -> None:
        self.settings = get_settings()

    def generate_str(self, case_data: Dict[str, Any], narrative: str) -> Dict[str, Any]:
        """Generate a Suspicious Transaction Report.

        Args:
            case_data: Case details.
            narrative: Generated narrative text.

        Returns:
            Complete STR document.
        """
        report_id = f"STR-{datetime.utcnow().strftime('%Y%m%d')}-{case_data.get('case_id', '0000').split('-')[-1]}"
        return {
            "report_id": report_id,
            "type": "STR",
            "status": "draft",
            "reporting_entity": self.settings.bank_name,
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "subject": case_data.get("customer_id"),
            "narrative": narrative,
            "requires_approval": True,
        }

    def generate_executive_summary(self, case_data: Dict[str, Any]) -> str:
        """Generate executive summary for a case."""
        return (
            f"Case {case_data.get('case_id')} involves {case_data.get('case_type')} "
            f"with risk score {case_data.get('risk_score', 0):.2f}. "
            f"STR filing {'recommended' if case_data.get('risk_score', 0) >= 0.7 else 'under consideration'}."
        )

    def generate_narrative(self, case_data: Dict[str, Any], evidence: List[Dict]) -> str:
        """Generate STR narrative section."""
        return f"Narrative for case {case_data.get('case_id')}: Suspicious activity detected involving {len(evidence)} evidence items."
