"""AI Agents package for RegIntel AI.

Specialized compliance agents that work together under the Coordinator Agent
to handle various compliance operations at CIMB Bank Berhad.
"""

from src.agents.coordinator import ComplianceCoordinator
from src.agents.kyc_review_agent import KYCReviewAgent
from src.agents.transaction_monitor import TransactionMonitorAgent
from src.agents.policy_rag_agent import PolicyRAGAgent
from src.agents.evidence_validator import EvidenceValidatorAgent
from src.agents.reporting_agent import ReportingAgent
from src.agents.workflow_agent import WorkflowAgent
from src.agents.kb_assistant import KBAssistantAgent

__all__ = [
    "ComplianceCoordinator",
    "KYCReviewAgent",
    "TransactionMonitorAgent",
    "PolicyRAGAgent",
    "EvidenceValidatorAgent",
    "ReportingAgent",
    "WorkflowAgent",
    "KBAssistantAgent",
]
