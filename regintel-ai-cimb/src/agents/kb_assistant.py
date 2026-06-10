"""KB Assistant Agent - Internal knowledge base Q&A for compliance officers."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.rag.retriever import PolicyRetriever
from src.core.audit_logger import AuditLogger
from src.aws.bedrock_client import BedrockClient
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class KBAssistantAgent:
    """Agent for answering compliance officers' questions from the knowledge base.

    Provides quick, accurate answers about policies, procedures, regulatory
    requirements, and internal guidelines with citations.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.retriever = PolicyRetriever()
        self.bedrock = BedrockClient()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_contact_directory()

    def _load_contact_directory(self) -> None:
        """Load internal contact directory."""
        self.contacts = {
            "compliance_team": {
                "name": "Compliance Department",
                "email": "compliance@cimb.com",
                "phone": "+603-2267-8000",
                "location": "Level 25, Menara CIMB",
            },
            "mlro": {
                "name": "Money Laundering Reporting Officer",
                "email": "mlro@cimb.com",
                "phone": "+603-2267-8001",
            },
            "sanctions_team": {
                "name": "Sanctions Screening Team",
                "email": "sanctions@cimb.com",
                "phone": "+603-2267-8002",
            },
            "training_team": {
                "name": "Compliance Training Team",
                "email": "compliance-training@cimb.com",
                "phone": "+603-2267-8003",
            },
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a knowledge base query.

        Args:
            query: Natural language question.
            context: Execution context.

        Returns:
            Answer with citations and related resources.
        """
        context = context or {}
        intent = self._classify_intent(query)

        if intent == "policy_question":
            return self.answer_policy_question(query, context)
        elif intent == "procedure_question":
            return self.answer_procedure_question(query, context)
        elif intent == "contact_request":
            return self.find_contact(query, context)
        elif intent == "training_request":
            return self.suggest_training(query, context)
        else:
            return self.answer_policy_question(query, context)

    def answer_policy_question(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Answer a question about BNM/CIMB policies.

        Args:
            query: The policy question.
            context: Question context.

        Returns:
            Detailed answer with policy citations.
        """
        # Retrieve relevant policies
        documents = self.retriever.retrieve(query, top_k=5)

        if not documents:
            return self._fallback_response(query)

        # Build context
        context_text = "\n\n".join([
            f"[{i+1}] {doc.get('title', 'Unknown')}: {doc.get('content', '')}"
            for i, doc in enumerate(documents)
        ])

        prompt = f"""You are the Knowledge Base Assistant for CIMB Bank Berhad's compliance team.
Answer the following question using ONLY the provided policy documents.

Question: {query}

Policy Documents:
{context_text}

Instructions:
1. Provide a clear, direct answer
2. Cite specific documents and sections using [number] format
3. Keep the answer practical and actionable for compliance officers
4. If the answer involves mandatory requirements vs guidance, clearly distinguish them
5. Limit response to 500 words

Answer:"""

        try:
            response = self.bedrock.generate(prompt=prompt, max_tokens=1500, temperature=0.2)
            answer = response.get("text", "Unable to generate answer")
        except Exception as e:
            logger.error("KB answer generation failed: %s", e)
            answer = "An error occurred. Please try again or contact the compliance team."

        self.audit_logger.log_action(
            action="kb_question_answered",
            actor_id=context.get("user_id", "kb_assistant"),
            resource_type="kb_query",
            resource_id=None,
            action_details={
                "query": query,
                "documents_retrieved": len(documents),
            },
        )

        return {
            "query": query,
            "answer": answer,
            "citations": [
                {
                    "document": doc.get("title", "Unknown"),
                    "section": doc.get("section", ""),
                    "excerpt": doc.get("content", "")[:200],
                }
                for doc in documents
            ],
            "confidence": self._calculate_confidence(documents),
            "disclaimer": (
                "This guidance is for internal use only and does not constitute legal advice. "
                "For legal matters, consult CIMB Legal Department."
            ),
            "response_type": "policy_answer",
            "timestamp": datetime.utcnow().isoformat(),
        }

    def answer_procedure_question(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Answer a question about internal procedures.

        Args:
            query: The procedure question.
            context: Question context.

        Returns:
            Step-by-step procedure guidance.
        """
        result = self.answer_policy_question(query, context)
        result["response_type"] = "procedure_answer"
        return result

    def find_contact(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Find contact information for a compliance team or individual.

        Args:
            query: The contact search query.
            context: Search context.

        Returns:
            Contact details if found.
        """
        query_lower = query.lower()
        matches = []

        for key, contact in self.contacts.items():
            if key.replace("_", " ") in query_lower or contact["name"].lower() in query_lower:
                matches.append(contact)

        if not matches:
            return {
                "query": query,
                "answer": "I couldn't find a specific contact for that query. Please reach out to the general Compliance Department.",
                "fallback_contact": self.contacts["compliance_team"],
                "response_type": "contact_lookup",
            }

        return {
            "query": query,
            "contacts": matches,
            "response_type": "contact_lookup",
        }

    def suggest_training(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Suggest relevant training based on the query.

        Args:
            query: The training-related query.
            context: Query context.

        Returns:
            Training recommendations.
        """
        training_modules = [
            {
                "code": "AML-101",
                "title": "AML/CFT Fundamentals",
                "description": "Core concepts of anti-money laundering and counter-terrorism financing",
                "duration": "4 hours",
                "mandatory": True,
            },
            {
                "code": "KYC-201",
                "title": "Advanced KYC & CDD",
                "description": "Enhanced due diligence techniques and complex ownership structures",
                "duration": "6 hours",
                "mandatory": True,
            },
            {
                "code": "TM-301",
                "title": "Transaction Monitoring & Typologies",
                "description": "Latest money laundering typologies and detection techniques",
                "duration": "8 hours",
                "mandatory": True,
            },
            {
                "code": "STR-401",
                "title": "STR Preparation & Filing",
                "description": "How to prepare and file Suspicious Transaction Reports",
                "duration": "4 hours",
                "mandatory": True,
            },
            {
                "code": "SAN-501",
                "title": "Sanctions Compliance",
                "description": "Sanctions screening, OFAC, UN, and EU sanctions regimes",
                "duration": "4 hours",
                "mandatory": False,
            },
        ]

        # Filter based on query
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["str", "suspicious transaction"]):
            filtered = [t for t in training_modules if "STR" in t["title"]]
        elif any(kw in query_lower for kw in ["kyc", "cdd", "due diligence"]):
            filtered = [t for t in training_modules if "KYC" in t["title"]]
        elif any(kw in query_lower for kw in ["sanctions", "ofac"]):
            filtered = [t for t in training_modules if "Sanctions" in t["title"]]
        else:
            filtered = training_modules

        return {
            "query": query,
            "recommendations": filtered,
            "contact": self.contacts["training_team"],
            "response_type": "training_suggestion",
        }

    def _classify_intent(self, query: str) -> str:
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["contact", "phone", "email", "reach", "who to call"]):
            return "contact_request"
        elif any(kw in query_lower for kw in ["training", "course", "learn", "certification"]):
            return "training_request"
        elif any(kw in query_lower for kw in ["how to", "procedure", "steps to", "process for"]):
            return "procedure_question"
        return "policy_question"

    def _calculate_confidence(self, documents: List[Dict]) -> float:
        if not documents:
            return 0.0
        return round(min(1.0, sum(d.get("score", 0) for d in documents) / len(documents)), 4)

    def _fallback_response(self, query: str) -> Dict[str, Any]:
        return {
            "query": query,
            "answer": (
                "I couldn't find specific policies matching your query in the knowledge base. "
                f"Please try rephrasing or contact the Compliance Team at {self.contacts['compliance_team']['email']}."
            ),
            "citations": [],
            "confidence": 0.0,
            "fallback": True,
            "disclaimer": "For urgent compliance matters, please contact your supervisor directly.",
        }
