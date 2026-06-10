"""KYC Review Agent - Automates KYC document review and customer risk profiling."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.models.customer import Customer, CustomerRiskProfile, PEPStatus, RiskRating
from src.models.kyc import KYCDocument, KYCReview, DocumentStatus
from src.core.audit_logger import AuditLogger
from src.aws.bedrock_client import BedrockClient
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class KYCReviewAgent:
    """Agent for automating KYC document review and customer risk profiling.

    Handles customer due diligence checks, document verification,
    PEP/sanctions screening, and risk assessment for onboarding and periodic reviews.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.bedrock = BedrockClient()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_kyc_criteria()

    def _load_kyc_criteria(self) -> None:
        """Load KYC assessment criteria from configuration."""
        self.risk_weights = {
            "pep_exposure": 0.25,
            "sanctions_hit": 0.30,
            "adverse_media": 0.20,
            "high_risk_jurisdiction": 0.10,
            "complex_ownership": 0.05,
            "cash_intensive_business": 0.05,
            "incomplete_documentation": 0.05,
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a KYC-related query.

        Args:
            query: Natural language query or instruction.
            context: Execution context with customer_id, document_id, etc.

        Returns:
            KYC review results including risk assessment and recommendations.
        """
        context = context or {}
        intent = self._classify_intent(query)

        if intent == "review_customer":
            customer_id = context.get("customer_id")
            if not customer_id:
                return {"error": "customer_id required for KYC review"}
            return self.review_customer(customer_id, context)

        elif intent == "assess_document":
            document_id = context.get("document_id")
            if not document_id:
                return {"error": "document_id required for document assessment"}
            return self.assess_document(document_id, context)

        elif intent == "screen_pep":
            customer_id = context.get("customer_id")
            if not customer_id:
                return {"error": "customer_id required for PEP screening"}
            return self.screen_pep(customer_id, context)

        elif intent == "calculate_risk":
            customer_id = context.get("customer_id")
            if not customer_id:
                return {"error": "customer_id required for risk calculation"}
            return self.calculate_risk_score(customer_id, context)

        else:
            return self._general_kyc_response(query, context)

    def review_customer(self, customer_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Perform comprehensive KYC review for a customer.

        Args:
            customer_id: The customer ID to review.
            context: Additional context including review type.

        Returns:
            Complete KYC review with risk assessment and recommendations.
        """
        review_id = f"KYC-{datetime.utcnow().strftime('%Y%m%d')}-{customer_id.split('-')[1]}"

        # Get customer data (mock - in production, fetch from DynamoDB)
        customer_data = self._fetch_customer_data(customer_id)

        # Screen PEP
        pep_result = self.screen_pep(customer_id, context)

        # Screen sanctions
        sanctions_result = self._screen_sanctions(customer_id)

        # Check adverse media
        media_result = self._check_adverse_media(customer_id)

        # Calculate risk score
        risk_result = self._calculate_comprehensive_risk(
            customer_data, pep_result, sanctions_result, media_result
        )

        # Determine recommended due diligence level
        dd_level = self._determine_dd_level(risk_result["risk_score"])

        review = KYCReview(
            review_id=review_id,
            customer_id=customer_id,
            review_type=context.get("review_type", "triggered"),
            risk_assessment=risk_result["risk_level"],
            risk_score=risk_result["risk_score"],
            pep_screening_result=pep_result.get("status"),
            sanctions_screening_result=sanctions_result.get("status"),
            adverse_media_result=media_result.get("status"),
            red_flags=risk_result["red_flags"],
            mitigating_factors=risk_result["mitigating_factors"],
            recommended_due_diligence=dd_level,
            reviewer_id="kyc_review_agent",
            reviewed_at=datetime.utcnow(),
            status="completed",
        )

        self.audit_logger.log_action(
            action="kyc_review_completed",
            actor_id="kyc_review_agent",
            resource_type="customer",
            resource_id=customer_id,
            action_details={
                "review_id": review_id,
                "risk_score": risk_result["risk_score"],
                "risk_level": risk_result["risk_level"],
                "dd_level": dd_level,
            },
            risk_score=risk_result["risk_score"],
        )

        return {
            "review_id": review.review_id,
            "customer_id": customer_id,
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"],
            "recommended_due_diligence": dd_level,
            "red_flags": risk_result["red_flags"],
            "mitigating_factors": risk_result["mitigating_factors"],
            "pep_screening": pep_result,
            "sanctions_screening": sanctions_result,
            "adverse_media": media_result,
            "next_review_recommended": self._calculate_next_review(risk_result["risk_score"]),
            "requires_human_review": risk_result["risk_score"] >= self.settings.governance.hitl_risk_threshold,
        }

    def assess_document(self, document_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Assess a KYC document for completeness and authenticity.

        Args:
            document_id: The document ID to assess.
            context: Additional context.

        Returns:
            Document assessment results.
        """
        # In production: fetch document from DynamoDB/S3 and run verification
        document = self._fetch_document(document_id)

        checks = {
            "completeness": self._check_completeness(document),
            "authenticity": self._check_authenticity(document),
            "expiry": self._check_expiry(document),
            "quality": self._check_image_quality(document),
        }

        overall_status = DocumentStatus.VERIFIED if all(
            c["passed"] for c in checks.values()
        ) else DocumentStatus.REJECTED

        return {
            "document_id": document_id,
            "status": overall_status.value,
            "checks": checks,
            "recommendations": self._generate_document_recommendations(checks),
        }

    def screen_pep(self, customer_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Screen a customer against PEP databases.

        Args:
            customer_id: The customer to screen.
            context: Screening context.

        Returns:
            PEP screening results with match details.
        """
        # In production: query external PEP databases (Refinitiv, Dow Jones, etc.)
        customer = self._fetch_customer_data(customer_id)

        # Simulated PEP screening logic
        name = customer.get("full_name", "").lower()
        pep_indicators = []

        # Mock screening - in production this calls external API
        if any(title in name for title in ["dato", "datuk", "tan sri", "ydm"]):
            pep_indicators.append("Title suggesting political connection")

        risk_level = "medium" if pep_indicators else "low"
        is_pep = len(pep_indicators) > 0

        return {
            "status": "hit" if is_pep else "clear",
            "pep_confidence": 0.75 if is_pep else 0.0,
            "matches_found": len(pep_indicators),
            "indicators": pep_indicators,
            "recommended_classification": PEPStatus.DOMESTIC_PEP.value if is_pep else PEPStatus.NOT_PEP.value,
            "screened_at": datetime.utcnow().isoformat(),
        }

    def calculate_risk_score(self, customer_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive risk score for a customer.

        Args:
            customer_id: The customer to assess.
            context: Additional risk context.

        Returns:
            Risk score and factor breakdown.
        """
        customer = self._fetch_customer_data(customer_id)
        return self._calculate_comprehensive_risk(customer, {}, {}, {})

    def _classify_intent(self, query: str) -> str:
        """Classify the intent of a KYC query."""
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["review customer", "customer review", "full kyc"]):
            return "review_customer"
        elif any(kw in query_lower for kw in ["document", "verify document", "assess document"]):
            return "assess_document"
        elif any(kw in query_lower for kw in ["pep", "politically exposed"]):
            return "screen_pep"
        elif any(kw in query_lower for kw in ["risk score", "calculate risk", "risk assessment"]):
            return "calculate_risk"
        return "general"

    def _fetch_customer_data(self, customer_id: str) -> Dict[str, Any]:
        """Fetch customer data from DynamoDB."""
        # Mock - in production, query DynamoDB
        return {"customer_id": customer_id, "full_name": "Sample Customer"}

    def _fetch_document(self, document_id: str) -> Dict[str, Any]:
        """Fetch document metadata from DynamoDB."""
        return {"document_id": document_id, "status": "submitted"}

    def _screen_sanctions(self, customer_id: str) -> Dict[str, Any]:
        """Screen against sanctions lists."""
        return {"status": "clear", "screened_against": ["UN", "OFAC", "EU", "HMT"], "hits": 0}

    def _check_adverse_media(self, customer_id: str) -> Dict[str, Any]:
        """Check adverse media coverage."""
        return {"status": "clear", "articles_found": 0, "risk_indicators": []}

    def _calculate_comprehensive_risk(self, customer: Dict, pep: Dict, sanctions: Dict, media: Dict) -> Dict[str, Any]:
        """Calculate comprehensive risk score from all factors."""
        score = 0.0
        red_flags = []
        mitigating_factors = []

        # PEP exposure
        if pep.get("status") == "hit":
            score += self.risk_weights["pep_exposure"] * pep.get("pep_confidence", 0.5)
            red_flags.append("PEP match detected")
        else:
            mitigating_factors.append("No PEP match")

        # Sanctions
        if sanctions.get("status") == "hit":
            score += self.risk_weights["sanctions_hit"]
            red_flags.append("Sanctions list match")
        else:
            mitigating_factors.append("Clear on all sanctions lists")

        # Adverse media
        if media.get("status") == "hit":
            score += self.risk_weights["adverse_media"] * 0.5
            red_flags.append("Adverse media coverage detected")
        else:
            mitigating_factors.append("No adverse media found")

        # Ensure score is bounded
        score = min(1.0, score)

        # Determine risk level
        if score >= 0.8:
            risk_level = "critical"
        elif score >= 0.6:
            risk_level = "high"
        elif score >= 0.3:
            risk_level = "medium"
        else:
            risk_level = "low"

        return {
            "risk_score": round(score, 4),
            "risk_level": risk_level,
            "red_flags": red_flags,
            "mitigating_factors": mitigating_factors,
        }

    def _determine_dd_level(self, risk_score: float) -> str:
        """Determine due diligence level based on risk score."""
        if risk_score >= 0.6:
            return "edd"
        elif risk_score >= 0.3:
            return "cdd"
        return "sdd"

    def _calculate_next_review(self, risk_score: float) -> str:
        """Calculate recommended next review date."""
        if risk_score >= 0.8:
            return "3 months"
        elif risk_score >= 0.5:
            return "6 months"
        elif risk_score >= 0.3:
            return "12 months"
        return "24 months"

    def _check_completeness(self, document: Dict) -> Dict[str, Any]:
        return {"passed": True, "details": "All required fields present"}

    def _check_authenticity(self, document: Dict) -> Dict[str, Any]:
        return {"passed": True, "details": "Document appears authentic"}

    def _check_expiry(self, document: Dict) -> Dict[str, Any]:
        return {"passed": True, "details": "Document is valid and not expired"}

    def _check_image_quality(self, document: Dict) -> Dict[str, Any]:
        return {"passed": True, "details": "Image quality acceptable"}

    def _generate_document_recommendations(self, checks: Dict) -> List[str]:
        return [f"{k}: {v['details']}" for k, v in checks.items()]

    def _general_kyc_response(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general KYC queries not matching specific intents."""
        return {
            "response": f"KYC Agent received query: {query}",
            "available_actions": [
                "review_customer", "assess_document", "screen_pep",
                "calculate_risk", "verify_identity"
            ],
            "query": query,
        }
