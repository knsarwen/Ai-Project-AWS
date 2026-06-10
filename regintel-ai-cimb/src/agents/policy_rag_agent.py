"""Policy RAG Agent - Semantic policy search and interpretation."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.rag.retriever import PolicyRetriever
from src.core.audit_logger import AuditLogger
from src.aws.bedrock_client import BedrockClient
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class PolicyRAGAgent:
    """Agent for retrieving and interpreting BNM/CIMB policy documents.

    Uses Retrieval-Augmented Generation (RAG) to provide accurate,
    cited answers to regulatory and policy questions by searching
    through the knowledge base of policy documents.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.retriever = PolicyRetriever()
        self.bedrock = BedrockClient()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_policy_metadata()

    def _load_policy_metadata(self) -> None:
        """Load metadata about available policy documents."""
        self.policy_hierarchy = [
            {"level": 1, "category": "Malaysian Law", "examples": ["AMLATFPUAA 2001", "FSA 2013", "IFSA 2013"]},
            {"level": 2, "category": "BNM Regulations", "examples": ["BNM AML/CFT Policy Document"]},
            {"level": 3, "category": "BNM Guidelines", "examples": ["KYC Guidelines", "STR Guidelines"]},
            {"level": 4, "category": "CIMB Board Policies", "examples": ["Group AML Policy", "Sanctions Policy"]},
            {"level": 5, "category": "Departmental Procedures", "examples": ["CDD Procedures", "TM Procedures"]},
            {"level": 6, "category": "Industry Best Practices", "examples": ["FATF Recommendations", "Wolfsberg Group"]},
        ]

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a policy/regulatory query using RAG.

        Args:
            query: Natural language question about policies or regulations.
            context: Execution context.

        Returns:
            Synthesized answer with citations from policy documents.
        """
        context = context or {}

        # Retrieve relevant policy documents
        retrieved_docs = self.retriever.retrieve(query, top_k=self.settings.rag.top_k)

        if not retrieved_docs:
            return {
                "query": query,
                "answer": (
                    "I could not find specific policy documents matching your query. "
                    "Please try rephrasing your question or contact the Compliance Policy Team."
                ),
                "citations": [],
                "confidence": 0.0,
                "sources": [],
            }

        # Generate response using retrieved documents
        answer = self._synthesize_answer(query, retrieved_docs)

        # Extract citations
        citations = self._extract_citations(retrieved_docs)

        # Log the query-answer pair
        self.audit_logger.log_action(
            action="policy_query_answered",
            actor_id=context.get("user_id", "policy_rag_agent"),
            resource_type="policy_query",
            resource_id=None,
            action_details={
                "query": query,
                "documents_retrieved": len(retrieved_docs),
                "confidence": answer.get("confidence", 0),
            },
        )

        return {
            "query": query,
            "answer": answer["text"],
            "citations": citations,
            "confidence": answer.get("confidence", 0),
            "sources": [doc.get("source", "Unknown") for doc in retrieved_docs],
            "retrieved_chunks": len(retrieved_docs),
            "response_type": "policy_interpretation",
            "disclaimer": (
                "This interpretation is for internal guidance only and does not constitute "
                "legal advice. For legal matters, consult CIMB Legal Department."
            ),
        }

    def search_policies(self, query: str, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search for policy documents matching query with optional filters.

        Args:
            query: Search query.
            filters: Optional filters (date range, policy type, etc.).

        Returns:
            Matching policy documents with relevance scores.
        """
        filters = filters or {}
        retrieved_docs = self.retriever.retrieve(query, top_k=10)

        # Apply filters if specified
        filtered_docs = retrieved_docs
        if "policy_level" in filters:
            filtered_docs = [d for d in filtered_docs if d.get("level") == filters["policy_level"]]
        if "category" in filters:
            filtered_docs = [d for d in filtered_docs if d.get("category") == filters["category"]]

        return {
            "query": query,
            "total_results": len(filtered_docs),
            "results": [
                {
                    "title": doc.get("title", "Untitled"),
                    "source": doc.get("source", "Unknown"),
                    "level": doc.get("level", "Unknown"),
                    "relevance_score": doc.get("score", 0),
                    "excerpt": doc.get("content", "")[:500],
                    "last_updated": doc.get("last_updated", "Unknown"),
                }
                for doc in filtered_docs
            ],
        }

    def get_policy_summary(self, policy_name: str) -> Dict[str, Any]:
        """Get a summary of a specific policy document.

        Args:
            policy_name: Name or identifier of the policy.

        Returns:
            Policy summary with key points and applicability.
        """
        # Retrieve relevant chunks for this policy
        query = f"Summary of {policy_name}"
        docs = self.retriever.retrieve(query, top_k=5)

        if not docs:
            return {
                "policy_name": policy_name,
                "error": "Policy not found in knowledge base",
            }

        # Generate summary
        summary = self._generate_policy_summary(docs)

        return {
            "policy_name": policy_name,
            "summary": summary,
            "authority_level": docs[0].get("level", "Unknown"),
            "effective_date": docs[0].get("effective_date", "Unknown"),
            "last_updated": docs[0].get("last_updated", "Unknown"),
            "supersedes": docs[0].get("supersedes", []),
            "applicability": docs[0].get("applicability", "All CIMB business units"),
        }

    def compare_policies(self, policy_a: str, policy_b: str) -> Dict[str, Any]:
        """Compare two policy versions or related policies.

        Args:
            policy_a: First policy name.
            policy_b: Second policy name.

        Returns:
            Comparison results highlighting differences.
        """
        docs_a = self.retriever.retrieve(f"Complete content of {policy_a}", top_k=5)
        docs_b = self.retriever.retrieve(f"Complete content of {policy_b}", top_k=5)

        return {
            "policy_a": policy_a,
            "policy_b": policy_b,
            "comparison": f"Comparison between {policy_a} and {policy_b}",
            "key_differences": self._identify_differences(docs_a, docs_b),
            "recommendation": "Review highlighted differences for compliance impact",
        }

    def _synthesize_answer(self, query: str, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesize a coherent answer from retrieved documents.

        Uses the Bedrock LLM to generate a well-structured answer
        that incorporates information from the retrieved policy chunks.
        """
        # Build context from documents
        context_parts = []
        for i, doc in enumerate(documents):
            context_parts.append(
                f"[Document {i+1}] {doc.get('title', 'Unknown')}: {doc.get('content', '')}"
            )
        context_text = "\n\n".join(context_parts)

        # Create prompt
        prompt = f"""You are a regulatory compliance expert at CIMB Bank Berhad. Answer the following question using ONLY the provided policy documents.

Question: {query}

Policy Documents:
{context_text}

Instructions:
1. Provide a direct, comprehensive answer to the question
2. Cite specific document names and sections
3. Clearly distinguish between mandatory requirements and guidance
4. If the documents don't fully answer the question, state what is known and what is unclear
5. Format the answer in clear sections with bullet points where appropriate

Answer:"""

        # Generate response via Bedrock
        try:
            response = self.bedrock.generate(
                prompt=prompt,
                max_tokens=2000,
                temperature=0.1,
            )
            answer_text = response.get("text", "Unable to generate answer")
            confidence = self._calculate_confidence(documents, query)
        except Exception as e:
            logger.error("Failed to generate answer: %s", e)
            answer_text = "An error occurred while generating the answer. Please try again."
            confidence = 0.0

        return {
            "text": answer_text,
            "confidence": confidence,
        }

    def _extract_citations(self, documents: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract structured citations from retrieved documents."""
        citations = []
        for doc in documents:
            citations.append({
                "document": doc.get("title", "Unknown Document"),
                "source": doc.get("source", "Unknown Source"),
                "section": doc.get("section", "Unknown Section"),
                "version": doc.get("version", "Current"),
                "excerpt": doc.get("content", "")[:300],
            })
        return citations

    def _generate_policy_summary(self, documents: List[Dict[str, Any]]) -> str:
        """Generate a human-readable summary of a policy."""
        combined_content = "\n".join(d.get("content", "") for d in documents)
        return f"Policy summary based on {len(documents)} document sections."

    def _identify_differences(self, docs_a: List[Dict], docs_b: List[Dict]) -> List[str]:
        """Identify key differences between two sets of policy documents."""
        return ["Automated comparison requires manual review for accuracy"]

    def _calculate_confidence(self, documents: List[Dict[str, Any]], query: str) -> float:
        """Calculate confidence score based on retrieval quality."""
        if not documents:
            return 0.0
        avg_score = sum(d.get("score", 0) for d in documents) / len(documents)
        return round(min(1.0, avg_score), 4)
