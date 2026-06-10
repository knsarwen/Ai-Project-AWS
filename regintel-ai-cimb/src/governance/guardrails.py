"""Content and business guardrails implementation."""

import logging
import re
from typing import Any, Dict, List, Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)


class GuardrailResult:
    """Result of a guardrail check."""

    def __init__(self, blocked: bool, reason: str = "", message: str = "", guardrail_id: str = ""):
        self.blocked = blocked
        self.reason = reason
        self.message = message
        self.guardrail_id = guardrail_id


class GuardrailChecker:
    """Checks inputs and outputs against compliance guardrails.

    Enforces content policies, blocks sensitive topics,
    and redacts PII as configured.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._load_guardrails()

    def _load_guardrails(self) -> None:
        """Load guardrail rules from configuration."""
        self.blocked_topics = [
            {"id": "BT-001", "keywords": ["financial advice", "investment recommendation", "tax advice"], "severity": "HIGH"},
            {"id": "BT-002", "keywords": ["insider information", "confidential board", "upcoming acquisition"], "severity": "CRITICAL"},
            {"id": "BT-003", "keywords": ["password", "pin", "credential", "otp"], "severity": "CRITICAL"},
        ]
        self.pii_patterns = {
            "nric": re.compile(r"\d{6}-\d{2}-\d{4}"),
            "phone": re.compile(r"\+?6?01\d{8,9}"),
            "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
            "credit_card": re.compile(r"\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}"),
        }

    def check_input(self, query: str, context: Optional[Dict[str, Any]] = None) -> GuardrailResult:
        """Check user input against guardrails.

        Args:
            query: User input query.
            context: Request context.

        Returns:
            Guardrail check result.
        """
        query_lower = query.lower()

        # Check blocked topics
        for topic in self.blocked_topics:
            for keyword in topic["keywords"]:
                if keyword in query_lower:
                    return GuardrailResult(
                        blocked=True,
                        reason=f"Blocked topic: {topic['id']}",
                        message=f"This request violates guardrail {topic['id']}. Please rephrase.",
                        guardrail_id=topic["id"],
                    )

        return GuardrailResult(blocked=False)

    def check_output(self, output: str, context: Optional[Dict[str, Any]] = None) -> GuardrailResult:
        """Check agent output against guardrails."""
        # Check for PII leakage
        pii_found = []
        for pii_type, pattern in self.pii_patterns.items():
            if pattern.search(output):
                pii_found.append(pii_type)

        if pii_found:
            return GuardrailResult(
                blocked=True,
                reason=f"PII detected: {', '.join(pii_found)}",
                message="Output contains PII and must be redacted before display.",
                guardrail_id="PII-001",
            )

        return GuardrailResult(blocked=False)

    def redact_pii(self, text: str) -> str:
        """Redact PII from text.

        Args:
            text: Text potentially containing PII.

        Returns:
            Redacted text.
        """
        redacted = text
        redacted = self.pii_patterns["nric"].sub("[NRIC-REDACTED]", redacted)
        redacted = self.pii_patterns["phone"].sub("[PHONE-REDACTED]", redacted)
        redacted = self.pii_patterns["email"].sub("[EMAIL-REDACTED]", redacted)
        redacted = self.pii_patterns["credit_card"].sub("[CARD-REDACTED]", redacted)
        return redacted
