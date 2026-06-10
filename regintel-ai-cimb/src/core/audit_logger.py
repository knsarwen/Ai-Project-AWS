"""Audit trail logger for compliance operations."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)


class AuditLogger:
    """Provides immutable audit logging for all compliance operations.

    Logs every agent action, decision, and data access with full
    provenance for regulatory examination.
    """

    def __init__(self) -> None:
        self.settings = get_settings()

    def log_action(
        self,
        action: str,
        actor_id: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        action_details: Optional[Dict[str, Any]] = None,
        risk_score: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Log a compliance action.

        Args:
            action: Action type identifier.
            actor_id: User or agent performing the action.
            resource_type: Type of resource affected.
            resource_id: Resource identifier.
            action_details: Additional action details.
            risk_score: Associated risk score.

        Returns:
            Log entry summary.
        """
        log_entry = {
            "log_id": f"AUD-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "timestamp": datetime.utcnow().isoformat(),
            "action": action,
            "actor_id": actor_id,
            "actor_type": "agent" if "agent" in actor_id else "user",
            "resource_type": resource_type,
            "resource_id": resource_id,
            "details": action_details or {},
            "risk_score": risk_score,
        }
        logger.info("AUDIT: %s by %s on %s:%s", action, actor_id, resource_type, resource_id)
        # In production: write to DynamoDB audit_logs table and CloudWatch
        return log_entry

    def log_guardrail_trigger(
        self,
        user_id: str,
        session_id: str,
        query: str,
        guardrail_id: str,
        action: str,
    ) -> None:
        """Log a guardrail trigger event."""
        self.log_action(
            action="guardrail_triggered",
            actor_id=user_id,
            resource_type="guardrail",
            action_details={
                "session_id": session_id,
                "query_summary": query[:100],
                "guardrail_id": guardrail_id,
                "action_taken": action,
            },
        )

    def log_agent_routing(
        self,
        user_id: str,
        session_id: str,
        query: str,
        selected_agents: List[str],
    ) -> None:
        """Log agent routing decision."""
        self.log_action(
            action="agent_routing",
            actor_id=user_id,
            resource_type="routing",
            action_details={
                "session_id": session_id,
                "query_summary": query[:100],
                "selected_agents": selected_agents,
            },
        )
