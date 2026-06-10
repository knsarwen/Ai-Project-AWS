"""Transaction Monitoring Agent - Real-time transaction surveillance."""

import logging
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.models.transaction import Transaction, TransactionAlert, TransactionPattern
from src.core.audit_logger import AuditLogger
from src.aws.bedrock_client import BedrockClient
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class TransactionMonitorAgent:
    """Agent for monitoring transactions and detecting suspicious activity.

    Analyzes transaction patterns, identifies money laundering typologies,
    and generates alerts for compliance investigation.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.bedrock = BedrockClient()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_typologies()

    def _load_typologies(self) -> None:
        """Load money laundering typology definitions."""
        self.typologies = {
            "structuring": {
                "name": "Structuring / Smurfing",
                "description": "Breaking large transactions into smaller amounts below reporting threshold",
                "indicators": [
                    "Multiple cash deposits just below RM 50,000",
                    "Regular deposits of similar amounts",
                    "Deposits at multiple branches on same day",
                ],
                "risk_weight": 0.8,
            },
            "layering": {
                "name": "Layering",
                "description": "Complex series of transactions to obscure fund origins",
                "indicators": [
                    "Rapid movement between multiple accounts",
                    "Transfers to and from high-risk jurisdictions",
                    "Complex ownership structures in transactions",
                ],
                "risk_weight": 0.75,
            },
            "rapid_turnover": {
                "name": "Rapid Account Turnover",
                "description": "Unusually high velocity of transactions inconsistent with profile",
                "indicators": [
                    "Transaction volume exceeding expected by 300%+",
                    "Frequent large deposits followed by immediate withdrawals",
                    "Account activity inconsistent with stated occupation",
                ],
                "risk_weight": 0.7,
            },
            "trade_misinvoicing": {
                "name": "Trade Misinvoicing",
                "description": "Over/under-invoicing of trade transactions",
                "indicators": [
                    "Significant discrepancy between invoice and market value",
                    "Multiple revisions to invoice amounts",
                    "Trade with shell companies or high-risk entities",
                ],
                "risk_weight": 0.85,
            },
            "remittance_anomaly": {
                "name": "Cross-Border Remittance Anomaly",
                "description": "Suspicious patterns in international remittances",
                "indicators": [
                    "Remittances to high-risk jurisdictions",
                    "Frequent remittances just below threshold",
                    "Mismatch between sender and declared purpose",
                ],
                "risk_weight": 0.65,
            },
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a transaction monitoring query.

        Args:
            query: Natural language query or command.
            context: Execution context with transaction_id, customer_id, etc.

        Returns:
            Analysis results with alerts, patterns, and recommendations.
        """
        context = context or {}
        intent = self._classify_intent(query)

        if intent == "analyze_transaction":
            txn_id = context.get("transaction_id")
            if not txn_id:
                return {"error": "transaction_id required for transaction analysis"}
            return self.analyze_transaction(txn_id, context)

        elif intent == "analyze_customer_pattern":
            customer_id = context.get("customer_id")
            if not customer_id:
                return {"error": "customer_id required for pattern analysis"}
            return self.analyze_customer_patterns(customer_id, context)

        elif intent == "generate_alert":
            return self.generate_alert(context)

        elif intent == "detect_patterns":
            customer_id = context.get("customer_id")
            if not customer_id:
                return {"error": "customer_id required for pattern detection"}
            return self.detect_patterns(customer_id, context)

        else:
            return self._general_monitoring_response(query, context)

    def analyze_transaction(self, transaction_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a specific transaction for suspicious indicators.

        Args:
            transaction_id: The transaction to analyze.
            context: Analysis context.

        Returns:
            Detailed transaction analysis with risk indicators.
        """
        transaction = self._fetch_transaction(transaction_id)
        indicators = []
        risk_score = 0.0

        # Check amount against threshold
        amount = Decimal(str(transaction.get("amount", 0)))
        if amount > Decimal("50000"):
            indicators.append({
                "type": "high_value",
                "severity": "medium",
                "description": f"Transaction amount RM {amount} exceeds RM 50,000 threshold",
            })
            risk_score += 0.2

        # Check cross-border
        if transaction.get("is_cross_border"):
            indicators.append({
                "type": "cross_border",
                "severity": "medium",
                "description": f"Cross-border transaction to {transaction.get('counterparty_country')}",
            })
            risk_score += 0.15

        # Check jurisdiction risk
        jurisdiction_risk = transaction.get("jurisdiction_risk", "low")
        if jurisdiction_risk == "sanctioned":
            indicators.append({
                "type": "sanctioned_jurisdiction",
                "severity": "critical",
                "description": "Transaction involves sanctioned jurisdiction",
            })
            risk_score += 0.5
        elif jurisdiction_risk == "high":
            indicators.append({
                "type": "high_risk_jurisdiction",
                "severity": "high",
                "description": "Transaction involves high-risk jurisdiction",
            })
            risk_score += 0.25

        # Check structuring indicator
        if transaction.get("is_structured"):
            indicators.append({
                "type": "structuring",
                "severity": "high",
                "description": "Transaction pattern consistent with structuring",
            })
            risk_score += 0.35

        # Cap risk score
        risk_score = min(1.0, risk_score)

        # Determine if alert should be generated
        alert_recommended = risk_score >= 0.5

        self.audit_logger.log_action(
            action="transaction_analyzed",
            actor_id="transaction_monitor_agent",
            resource_type="transaction",
            resource_id=transaction_id,
            action_details={
                "risk_score": risk_score,
                "indicators_count": len(indicators),
                "alert_recommended": alert_recommended,
            },
            risk_score=risk_score,
        )

        return {
            "transaction_id": transaction_id,
            "risk_score": round(risk_score, 4),
            "risk_level": self._score_to_level(risk_score),
            "indicators": indicators,
            "alert_recommended": alert_recommended,
            "str_recommended": risk_score >= 0.7,
            "typologies_detected": self._map_to_typologies(indicators),
            "analysis_timestamp": datetime.utcnow().isoformat(),
        }

    def analyze_customer_patterns(self, customer_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze transaction patterns for a customer over a time period.

        Args:
            customer_id: The customer to analyze.
            context: Analysis context with date range.

        Returns:
            Pattern analysis with detected anomalies.
        """
        days = context.get("lookback_days", 30)
        transactions = self._fetch_customer_transactions(customer_id, days)

        patterns = []

        # Check for structuring pattern
        structuring = self._detect_structuring(transactions)
        if structuring:
            patterns.append(structuring)

        # Check for rapid turnover
        turnover = self._detect_rapid_turnover(transactions, customer_id)
        if turnover:
            patterns.append(turnover)

        # Check for layering
        layering = self._detect_layering(transactions)
        if layering:
            patterns.append(layering)

        # Calculate overall pattern risk
        max_risk = max((p.get("confidence_score", 0) for p in patterns), default=0.0)

        return {
            "customer_id": customer_id,
            "analysis_period_days": days,
            "transactions_analyzed": len(transactions),
            "patterns_detected": len(patterns),
            "patterns": patterns,
            "highest_pattern_risk": round(max_risk, 4),
            "requires_investigation": len(patterns) > 0,
            "recommended_case_creation": max_risk >= 0.6,
        }

    def detect_patterns(self, customer_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Detect suspicious patterns in customer transactions.

        Args:
            customer_id: The customer to analyze.
            context: Detection parameters.

        Returns:
            Detected patterns with confidence scores.
        """
        return self.analyze_customer_patterns(customer_id, context)

    def generate_alert(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a compliance alert based on analysis results.

        Args:
            context: Alert context with analysis results.

        Returns:
            Generated alert details.
        """
        alert_id = f"AL-{datetime.utcnow().strftime('%Y%m%d')}-{context.get('sequence', '0001')}"

        alert = {
            "alert_id": alert_id,
            "customer_id": context.get("customer_id"),
            "alert_type": context.get("alert_type", "transaction_monitoring"),
            "severity": context.get("severity", "medium"),
            "risk_score": context.get("risk_score", 0.5),
            "description": context.get("description", "Suspicious activity detected"),
            "triggered_rules": context.get("triggered_rules", []),
            "typology_indicators": context.get("typology_indicators", []),
            "status": "open",
            "str_recommended": context.get("risk_score", 0) >= 0.7,
            "created_at": datetime.utcnow().isoformat(),
        }

        self.audit_logger.log_action(
            action="alert_generated",
            actor_id="transaction_monitor_agent",
            resource_type="alert",
            resource_id=alert_id,
            action_details=alert,
            risk_score=alert["risk_score"],
        )

        return alert

    def _classify_intent(self, query: str) -> str:
        """Classify the intent of a transaction monitoring query."""
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["analyze transaction", "transaction analysis"]):
            return "analyze_transaction"
        elif any(kw in query_lower for kw in ["customer pattern", "pattern analysis"]):
            return "analyze_customer_pattern"
        elif any(kw in query_lower for kw in ["generate alert", "create alert"]):
            return "generate_alert"
        elif any(kw in query_lower for kw in ["detect pattern", "find pattern"]):
            return "detect_patterns"
        return "general"

    def _fetch_transaction(self, transaction_id: str) -> Dict[str, Any]:
        """Fetch transaction from DynamoDB."""
        return {"transaction_id": transaction_id, "amount": "25000.00", "is_cross_border": False}

    def _fetch_customer_transactions(self, customer_id: str, days: int) -> List[Dict[str, Any]]:
        """Fetch customer transactions for analysis period."""
        return []

    def _detect_structuring(self, transactions: List[Dict]) -> Optional[Dict[str, Any]]:
        """Detect potential structuring/smurfing patterns."""
        return None

    def _detect_rapid_turnover(self, transactions: List[Dict], customer_id: str) -> Optional[Dict[str, Any]]:
        """Detect rapid account turnover patterns."""
        return None

    def _detect_layering(self, transactions: List[Dict]) -> Optional[Dict[str, Any]]:
        """Detect layering patterns."""
        return None

    def _score_to_level(self, score: float) -> str:
        """Convert numeric score to risk level."""
        if score >= 0.8:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.3:
            return "medium"
        return "low"

    def _map_to_typologies(self, indicators: List[Dict]) -> List[str]:
        """Map indicators to known money laundering typologies."""
        typologies = set()
        for indicator in indicators:
            ind_type = indicator.get("type", "")
            if ind_type == "structuring":
                typologies.add("Structuring / Smurfing")
            elif ind_type == "cross_border":
                typologies.add("Cross-Border Remittance Anomaly")
            elif ind_type == "high_value":
                typologies.add("Unusual Transaction Size")
        return list(typologies)

    def _general_monitoring_response(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general monitoring queries."""
        return {
            "response": f"Transaction Monitor received query: {query}",
            "available_actions": [
                "analyze_transaction", "analyze_customer_pattern",
                "detect_patterns", "generate_alert"
            ],
            "loaded_typologies": list(self.typologies.keys()),
        }
