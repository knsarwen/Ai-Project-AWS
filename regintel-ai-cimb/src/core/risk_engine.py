"""Risk scoring engine for compliance assessments."""

import logging
from decimal import Decimal
from typing import Any, Dict, List, Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)


class RiskEngine:
    """Calculates risk scores for customers, transactions, and cases.

    Implements a weighted scoring model based on BNM guidelines
    and CIMB internal risk appetite.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._load_risk_weights()

    def _load_risk_weights(self) -> None:
        """Load risk factor weights from configuration."""
        self.weights = {
            "pep_exposure": 0.25,
            "sanctions_hit": 0.30,
            "adverse_media": 0.20,
            "high_risk_jurisdiction": 0.10,
            "complex_ownership": 0.05,
            "cash_intensive_business": 0.05,
            "incomplete_documentation": 0.05,
        }
        self.thresholds = {
            "low": self.settings.governance.risk_scoring_low_threshold,
            "medium": self.settings.governance.risk_scoring_medium_threshold,
            "high": self.settings.governance.risk_scoring_high_threshold,
        }

    def calculate_customer_risk(self, customer: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive risk score for a customer.

        Args:
            customer: Customer data dictionary.

        Returns:
            Risk assessment with score, level, and factors.
        """
        score = 0.0
        factors = []
        mitigating = []

        # PEP check
        if customer.get("pep_status") not in ("not_pep", None):
            score += self.weights["pep_exposure"]
            factors.append("PEP exposure detected")
        else:
            mitigating.append("No PEP exposure")

        # Sanctions check
        if customer.get("sanctions_status") == "hit":
            score += self.weights["sanctions_hit"]
            factors.append("Sanctions list match")
        else:
            mitigating.append("No sanctions match")

        # Adverse media
        if customer.get("adverse_media_status") == "hit":
            score += self.weights["adverse_media"]
            factors.append("Adverse media coverage")
        else:
            mitigating.append("No adverse media")

        score = min(1.0, score)
        return {
            "risk_score": round(score, 4),
            "risk_level": self._score_to_level(score),
            "risk_factors": factors,
            "mitigating_factors": mitigating,
            "recommended_dd": self._recommend_dd(score),
        }

    def calculate_transaction_risk(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate risk score for a transaction.

        Args:
            transaction: Transaction data dictionary.

        Returns:
            Transaction risk assessment.
        """
        score = 0.0
        indicators = []

        amount = Decimal(str(transaction.get("amount", 0)))
        if amount > Decimal("50000"):
            score += 0.2
            indicators.append("Amount exceeds RM 50,000")
        if transaction.get("is_cross_border"):
            score += 0.15
            indicators.append("Cross-border transaction")
        if transaction.get("is_structured"):
            score += 0.35
            indicators.append("Structuring pattern detected")

        jurisdiction = transaction.get("counterparty_country", "")
        if jurisdiction in ["IR", "KP", "SY"]:
            score += 0.5
            indicators.append("High-risk/sanctioned jurisdiction")

        return {
            "risk_score": round(min(1.0, score), 4),
            "risk_level": self._score_to_level(min(1.0, score)),
            "indicators": indicators,
        }

    def calculate_case_risk(self, case: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall risk for a compliance case.

        Args:
            case: Case data dictionary.

        Returns:
            Case risk assessment.
        """
        return {
            "risk_score": round(case.get("risk_score", 0.0), 4),
            "risk_level": self._score_to_level(case.get("risk_score", 0.0)),
            "indicators": case.get("risk_indicators", []),
        }

    def _score_to_level(self, score: float) -> str:
        if score >= self.thresholds["high"]:
            return "critical"
        elif score >= self.thresholds["medium"]:
            return "high"
        elif score >= self.thresholds["low"]:
            return "medium"
        return "low"

    def _recommend_dd(self, score: float) -> str:
        if score >= 0.6:
            return "enhanced"
        elif score >= 0.3:
            return "standard"
        return "simplified"
