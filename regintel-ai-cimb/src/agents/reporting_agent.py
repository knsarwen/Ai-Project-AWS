"""Reporting Agent - Regulatory report generation (STR, CTR, internal reports)."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.core.audit_logger import AuditLogger
from src.aws.bedrock_client import BedrockClient
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class ReportingAgent:
    """Agent for generating regulatory reports and compliance documentation.

    Auto-generates Suspicious Transaction Reports (STR), Cash Threshold
    Reports (CTR), and internal compliance reports with structured templates
    and narratives.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.bedrock = BedrockClient()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_report_templates()

    def _load_report_templates(self) -> None:
        """Load report templates and formatting rules."""
        self.report_types = {
            "str": {
                "name": "Suspicious Transaction Report",
                "recipient": "Financial Intelligence and Enforcement Department (FIED), BNM",
                "deadline_days": 15,
                "required_fields": [
                    "report_reference", "submission_date", "reporting_entity",
                    "subject_information", "suspicious_activity_description",
                    "transaction_details", "supporting_evidence", "risk_assessment",
                ],
                "narrative_required": True,
            },
            "ctr": {
                "name": "Cash Threshold Report",
                "recipient": "BNM",
                "deadline_days": 15,
                "required_fields": [
                    "report_reference", "transaction_date", "cash_amount",
                    "customer_details", "transaction_type", "purpose",
                ],
                "narrative_required": False,
            },
            "cbr": {
                "name": "Cross-Border Report",
                "recipient": "BNM",
                "deadline_days": 15,
                "required_fields": [
                    "report_reference", "transfer_date", "amount",
                    "originator_details", "beneficiary_details",
                    "correspondent_bank", "purpose",
                ],
                "narrative_required": False,
            },
            "internal_investigation": {
                "name": "Internal Investigation Report",
                "recipient": "Compliance Committee",
                "deadline_days": None,
                "required_fields": [
                    "case_reference", "investigation_summary", "findings",
                    "evidence_summary", "recommendations", "risk_assessment",
                ],
                "narrative_required": True,
            },
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a report generation request.

        Args:
            query: Natural language report request.
            context: Execution context with case_id, report_type, etc.

        Returns:
            Generated report or report draft.
        """
        context = context or {}
        intent = self._classify_intent(query)

        if intent == "generate_str":
            case_id = context.get("case_id")
            if not case_id:
                return {"error": "case_id required for STR generation"}
            return self.generate_str(case_id, context)

        elif intent == "generate_ctr":
            return self.generate_ctr(context)

        elif intent == "generate_narrative":
            case_id = context.get("case_id")
            if not case_id:
                return {"error": "case_id required for narrative generation"}
            return self.generate_narrative(case_id, context)

        elif intent == "generate_executive_summary":
            case_id = context.get("case_id")
            if not case_id:
                return {"error": "case_id required for executive summary"}
            return self.generate_executive_summary(case_id, context)

        else:
            return self._general_reporting_response(query, context)

    def generate_str(self, case_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a Suspicious Transaction Report (STR).

        Args:
            case_id: The case to generate STR for.
            context: Report context with evidence, findings, etc.

        Returns:
            Complete STR draft ready for human review.
        """
        report_id = f"STR-{datetime.utcnow().strftime('%Y%m%d')}-{case_id.split('-')[-1]}"

        # Gather case data
        case_data = self._fetch_case_data(case_id)
        transactions = context.get("transactions", case_data.get("transactions", []))
        customer = context.get("customer", case_data.get("customer", {}))
        risk_score = context.get("risk_score", case_data.get("risk_score", 0.5))

        # Generate narrative using LLM
        narrative = self._generate_str_narrative(case_id, case_data, context)

        # Generate executive summary
        executive_summary = self.generate_executive_summary(case_id, context)

        # Build the complete STR
        str_report = {
            "report_metadata": {
                "report_type": "STR",
                "report_id": report_id,
                "report_reference": report_id,
                "submission_date": datetime.utcnow().strftime("%Y-%m-%d"),
                "version": "1.0",
                "classification": "CONFIDENTIAL",
                "status": "draft_pending_approval",
            },
            "reporting_entity": {
                "entity_name": self.settings.bank_name,
                "license_number": self.settings.bank_license,
                "address": "Menara CIMB, No. 1, Jalan Stesen Sentral 2, Kuala Lumpur Sentral, 50470 Kuala Lumpur",
                "contact_person": context.get("reporting_officer", "Compliance Officer"),
                "contact_email": context.get("officer_email", "compliance@cimb.com"),
            },
            "subject_information": {
                "subject_type": customer.get("entity_type", "individual"),
                "customer_id": customer.get("customer_id", "N/A"),
                "account_numbers": customer.get("account_numbers", []),
                "identification": self._anonymize_identifiers(customer),
            },
            "suspicious_activity": {
                "activity_type": case_data.get("case_type", "transaction_monitoring"),
                "detection_date": case_data.get("created_at", datetime.utcnow().isoformat()),
                "period_from": context.get("period_from"),
                "period_to": context.get("period_to"),
                "description": narrative.get("activity_description", ""),
            },
            "transaction_details": transactions,
            "risk_assessment": {
                "overall_risk_score": risk_score,
                "risk_level": self._score_to_risk_level(risk_score),
                "risk_indicators": case_data.get("risk_indicators", []),
                "typologies": case_data.get("typologies", []),
            },
            "executive_summary": executive_summary.get("summary", ""),
            "narrative": narrative.get("narrative", ""),
            "supporting_evidence": context.get("evidence", []),
            "recommendations": case_data.get("recommendations", ["File STR with FIED"]),
            "approval_chain": [],
            "disclaimer": (
                "This is a draft report for internal review. It must be approved by "
                "the MLRO before submission to FIED/BNM. All PII has been handled "
                "in accordance with PDPA requirements."
            ),
        }

        self.audit_logger.log_action(
            action="str_generated",
            actor_id="reporting_agent",
            resource_type="report",
            resource_id=report_id,
            action_details={
                "case_id": case_id,
                "risk_score": risk_score,
                "transaction_count": len(transactions),
            },
            risk_score=risk_score,
        )

        return {
            "report_id": report_id,
            "report_type": "STR",
            "status": "draft",
            "report": str_report,
            "requires_human_approval": True,
            "approval_required_from": ["MLRO"],
            "submission_deadline": self._calculate_deadline(15),
            "generated_at": datetime.utcnow().isoformat(),
        }

    def generate_ctr(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a Cash Threshold Report (CTR).

        Args:
            context: Report context with transaction details.

        Returns:
            Generated CTR report.
        """
        report_id = f"CTR-{datetime.utcnow().strftime('%Y%m%d')}-{context.get('sequence', '0001')}"

        return {
            "report_id": report_id,
            "report_type": "CTR",
            "status": "draft",
            "report": {
                "report_reference": report_id,
                "reporting_entity": self.settings.bank_name,
                "transaction_date": context.get("transaction_date"),
                "cash_amount": context.get("cash_amount"),
                "currency": context.get("currency", "MYR"),
                "customer_details": self._anonymize_identifiers(context.get("customer", {})),
                "transaction_type": context.get("transaction_type"),
                "purpose": context.get("purpose", "Not specified"),
            },
            "requires_human_approval": False,
            "generated_at": datetime.utcnow().isoformat(),
        }

    def generate_narrative(self, case_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the narrative section for a report.

        Args:
            case_id: The case to generate narrative for.
            context: Narrative context with findings and evidence.

        Returns:
            Generated narrative text.
        """
        case_data = self._fetch_case_data(case_id)

        prompt = f"""Generate a Suspicious Transaction Report narrative for CIMB Bank Berhad.

Case Information:
- Case ID: {case_id}
- Case Type: {case_data.get('case_type', 'transaction_monitoring')}
- Risk Score: {context.get('risk_score', case_data.get('risk_score', 0.5))}
- Risk Indicators: {', '.join(case_data.get('risk_indicators', []))}

Requirements:
1. Write in clear, objective, factual language
2. Include specific dates, amounts, and transaction references
3. Describe the suspicious activity and why it is unusual
4. Reference BNM AML/CFT Policy Document requirements
5. Explain the customer's profile vs. observed activity
6. Length: 500-1500 words

Narrative:"""

        try:
            response = self.bedrock.generate(prompt=prompt, max_tokens=2000, temperature=0.1)
            narrative_text = response.get("text", "")
        except Exception as e:
            logger.error("Failed to generate narrative: %s", e)
            narrative_text = "Error generating narrative. Please draft manually."

        return {
            "case_id": case_id,
            "narrative": narrative_text,
            "word_count": len(narrative_text.split()),
            "generated_at": datetime.utcnow().isoformat(),
        }

    def generate_executive_summary(self, case_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an executive summary for a case.

        Args:
            case_id: The case to summarize.
            context: Summary context.

        Returns:
            Executive summary text.
        """
        case_data = self._fetch_case_data(case_id)
        risk_score = context.get("risk_score", case_data.get("risk_score", 0.5))

        summary = (
            f"This report concerns {case_data.get('case_type', 'suspicious activity')} "
            f"involving customer {case_data.get('customer_id', 'N/A')}. "
            f"The case has been assessed at {self._score_to_risk_level(risk_score)} risk "
            f"(score: {risk_score:.2f}). Key indicators include: "
            f"{', '.join(case_data.get('risk_indicators', ['None identified'])[:5])}. "
            f"Based on the analysis, filing an STR is {'recommended' if risk_score >= 0.7 else 'under consideration'}."
        )

        return {
            "case_id": case_id,
            "summary": summary,
            "generated_at": datetime.utcnow().isoformat(),
        }

    def _classify_intent(self, query: str) -> str:
        """Classify report generation intent."""
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["str", "suspicious transaction report"]):
            return "generate_str"
        elif any(kw in query_lower for kw in ["ctr", "cash threshold"]):
            return "generate_ctr"
        elif any(kw in query_lower for kw in ["narrative", "draft narrative"]):
            return "generate_narrative"
        elif any(kw in query_lower for kw in ["executive summary", "summary"]):
            return "generate_executive_summary"
        return "general"

    def _fetch_case_data(self, case_id: str) -> Dict[str, Any]:
        """Fetch case data from DynamoDB."""
        return {"case_id": case_id, "case_type": "transaction_monitoring", "risk_score": 0.5}

    def _generate_str_narrative(self, case_id: str, case_data: Dict, context: Dict) -> Dict[str, str]:
        """Generate STR narrative and activity description."""
        return {
            "activity_description": f"Suspicious activity detected in case {case_id}",
            "narrative": f"Generated narrative for case {case_id}",
        }

    def _anonymize_identifiers(self, customer: Dict) -> Dict[str, Any]:
        """Anonymize customer identifiers for reporting."""
        return {
            "customer_id": customer.get("customer_id", "N/A"),
            "account_numbers": [f"****{acc[-4:]}" for acc in customer.get("account_numbers", [])],
        }

    def _score_to_risk_level(self, score: float) -> str:
        if score >= 0.8:
            return "CRITICAL"
        elif score >= 0.6:
            return "HIGH"
        elif score >= 0.3:
            return "MEDIUM"
        return "LOW"

    def _calculate_deadline(self, days: int) -> str:
        from datetime import timedelta
        return (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")

    def _general_reporting_response(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "response": f"Reporting Agent received query: {query}",
            "available_report_types": list(self.report_types.keys()),
            "available_actions": ["generate_str", "generate_ctr", "generate_narrative", "generate_executive_summary"],
        }
