"""Compliance Coordinator Agent - Central orchestrator for all compliance workflows."""

import logging
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Type

from config.settings import get_settings
from src.agents.kyc_review_agent import KYCReviewAgent
from src.agents.kb_assistant import KBAssistantAgent
from src.agents.policy_rag_agent import PolicyRAGAgent
from src.agents.transaction_monitor import TransactionMonitorAgent
from src.agents.evidence_validator import EvidenceValidatorAgent
from src.agents.reporting_agent import ReportingAgent
from src.agents.workflow_agent import WorkflowAgent
from src.core.audit_logger import AuditLogger
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class AgentType(str, Enum):
    """Available agent types."""
    KYC_REVIEW = "kyc_review"
    TRANSACTION_MONITOR = "transaction_monitor"
    POLICY_RAG = "policy_rag"
    EVIDENCE_VALIDATOR = "evidence_validator"
    REPORTING = "reporting"
    WORKFLOW = "workflow"
    KB_ASSISTANT = "kb_assistant"


class ComplianceCoordinator:
    """Central orchestrator that routes tasks to specialized agents.

    The Coordinator Agent is the entry point for all compliance operations.
    It analyzes incoming requests, determines the appropriate agent(s),
    coordinates multi-agent workflows, and ensures proper governance
    and audit trail for every operation.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.guardrails = GuardrailChecker()
        self.audit_logger = AuditLogger()
        self._agents: Dict[AgentType, Any] = {}
        self._routing_map: Dict[str, List[AgentType]] = self._build_routing_map()
        self._init_agents()

    def _init_agents(self) -> None:
        """Initialize all specialized agent instances."""
        self._agents = {
            AgentType.KYC_REVIEW: KYCReviewAgent(),
            AgentType.TRANSACTION_MONITOR: TransactionMonitorAgent(),
            AgentType.POLICY_RAG: PolicyRAGAgent(),
            AgentType.EVIDENCE_VALIDATOR: EvidenceValidatorAgent(),
            AgentType.REPORTING: ReportingAgent(),
            AgentType.WORKFLOW: WorkflowAgent(),
            AgentType.KB_ASSISTANT: KBAssistantAgent(),
        }
        logger.info("All %d agents initialized", len(self._agents))

    def _build_routing_map(self) -> Dict[str, List[AgentType]]:
        """Build keyword-to-agent routing map."""
        return {
            "kyc": [AgentType.KYC_REVIEW],
            "know your customer": [AgentType.KYC_REVIEW],
            "customer due diligence": [AgentType.KYC_REVIEW],
            "cdd": [AgentType.KYC_REVIEW],
            "enhanced due diligence": [AgentType.KYC_REVIEW, AgentType.EVIDENCE_VALIDATOR],
            "edd": [AgentType.KYC_REVIEW, AgentType.EVIDENCE_VALIDATOR],
            "pep": [AgentType.KYC_REVIEW],
            "sanctions": [AgentType.KYC_REVIEW],
            "document verification": [AgentType.KYC_REVIEW, AgentType.EVIDENCE_VALIDATOR],
            "identity": [AgentType.KYC_REVIEW],
            "transaction": [AgentType.TRANSACTION_MONITOR],
            "wire transfer": [AgentType.TRANSACTION_MONITOR],
            "suspicious": [AgentType.TRANSACTION_MONITOR, AgentType.REPORTING],
            "structuring": [AgentType.TRANSACTION_MONITOR],
            "layering": [AgentType.TRANSACTION_MONITOR],
            "alert": [AgentType.TRANSACTION_MONITOR, AgentType.WORKFLOW],
            "typology": [AgentType.TRANSACTION_MONITOR],
            "str": [AgentType.TRANSACTION_MONITOR, AgentType.REPORTING],
            "ctr": [AgentType.REPORTING],
            "policy": [AgentType.POLICY_RAG],
            "regulation": [AgentType.POLICY_RAG],
            "bnm guideline": [AgentType.POLICY_RAG],
            "aml": [AgentType.POLICY_RAG, AgentType.KB_ASSISTANT],
            "cft": [AgentType.POLICY_RAG, AgentType.KB_ASSISTANT],
            "compliance requirement": [AgentType.POLICY_RAG],
            "evidence": [AgentType.EVIDENCE_VALIDATOR],
            "validation": [AgentType.EVIDENCE_VALIDATOR],
            "cross-reference": [AgentType.EVIDENCE_VALIDATOR],
            "chain of custody": [AgentType.EVIDENCE_VALIDATOR],
            "report": [AgentType.REPORTING],
            "str filing": [AgentType.REPORTING],
            "narrative": [AgentType.REPORTING],
            "fied": [AgentType.REPORTING],
            "case": [AgentType.WORKFLOW],
            "escalation": [AgentType.WORKFLOW],
            "approval": [AgentType.WORKFLOW],
            "sla": [AgentType.WORKFLOW],
            "assignment": [AgentType.WORKFLOW],
            "how to": [AgentType.KB_ASSISTANT],
            "what is": [AgentType.KB_ASSISTANT],
            "procedure": [AgentType.KB_ASSISTANT],
            "training": [AgentType.KB_ASSISTANT],
            "contact": [AgentType.KB_ASSISTANT],
        }

    def route_request(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Route an incoming request to the appropriate agent(s).

        Args:
            query: The natural language query or command.
            context: Optional context including user info, session ID, etc.

        Returns:
            Dict containing routing decision, selected agents, and execution plan.
        """
        context = context or {}
        user_id = context.get("user_id", "anonymous")
        session_id = context.get("session_id", "default")

        # Pre-guardrail check
        guardrail_result = self.guardrails.check_input(query, context)
        if guardrail_result.blocked:
            self.audit_logger.log_guardrail_trigger(
                user_id=user_id,
                session_id=session_id,
                query=query,
                guardrail_id=guardrail_result.guardrail_id,
                action="blocked",
            )
            return {
                "status": "blocked",
                "reason": guardrail_result.reason,
                "message": guardrail_result.message,
            }

        # Determine target agents
        target_agents = self._determine_agents(query)

        # Log routing decision
        self.audit_logger.log_agent_routing(
            user_id=user_id,
            session_id=session_id,
            query=query,
            selected_agents=[a.value for a in target_agents],
        )

        return {
            "status": "routed",
            "query": query,
            "selected_agents": [a.value for a in target_agents],
            "reasoning": self._explain_routing(query, target_agents),
            "context": context,
        }

    def execute(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a query through the appropriate agent(s).

        Args:
            query: The natural language query.
            context: Optional execution context.

        Returns:
            Dict containing the execution results.
        """
        context = context or {}
        routing = self.route_request(query, context)

        if routing["status"] == "blocked":
            return routing

        results = []
        for agent_type_str in routing["selected_agents"]:
            agent_type = AgentType(agent_type_str)
            agent = self._agents.get(agent_type)
            if agent:
                try:
                    result = agent.process(query, context)
                    results.append({
                        "agent": agent_type.value,
                        "status": "success",
                        "result": result,
                    })
                except Exception as e:
                    logger.error("Agent %s failed: %s", agent_type.value, str(e))
                    results.append({
                        "agent": agent_type.value,
                        "status": "error",
                        "error": str(e),
                    })

        # Aggregate results
        return self._aggregate_results(routing, results)

    def _determine_agents(self, query: str) -> List[AgentType]:
        """Determine which agent(s) should handle the query.

        Uses keyword matching from the routing map. Falls back to
        KB Assistant for unmatched queries.
        """
        query_lower = query.lower()
        agent_scores: Dict[AgentType, int] = {}

        for keyword, agents in self._routing_map.items():
            if keyword in query_lower:
                for agent in agents:
                    agent_scores[agent] = agent_scores.get(agent, 0) + 1

        if not agent_scores:
            # Default to KB Assistant for unmatched queries
            return [AgentType.KB_ASSISTANT]

        # Sort by score and return top agents (score > 0)
        sorted_agents = sorted(agent_scores.items(), key=lambda x: x[1], reverse=True)
        return [agent for agent, score in sorted_agents if score > 0][:3]

    def _explain_routing(self, query: str, agents: List[AgentType]) -> str:
        """Generate human-readable routing explanation."""
        agent_names = [a.value.replace("_", " ").title() for a in agents]
        if len(agent_names) == 1:
            return f"Query matched to {agent_names[0]} based on content analysis."
        return f"Multi-agent workflow: {', '.join(agent_names)} will collaborate on this request."

    def _aggregate_results(self, routing: Dict[str, Any], results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate results from multiple agents into a coherent response."""
        successful = [r for r in results if r["status"] == "success"]
        failed = [r for r in results if r["status"] == "error"]

        return {
            "status": "completed" if successful else "failed",
            "query": routing["query"],
            "routing_reasoning": routing["reasoning"],
            "results": successful,
            "errors": failed,
            "agent_count": len(results),
            "success_count": len(successful),
            "timestamp": datetime.utcnow().isoformat(),
        }

    def get_agent_status(self) -> Dict[str, str]:
        """Get health status of all agents."""
        return {
            agent_type.value: "healthy" if agent else "unavailable"
            for agent_type, agent in self._agents.items()
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Main entry point for processing a compliance query.

        This is the unified interface that external callers should use.
        """
        return self.execute(query, context)
