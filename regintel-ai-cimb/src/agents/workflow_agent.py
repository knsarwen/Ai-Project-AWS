"""Workflow Agent - Case lifecycle and escalation management."""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.models.case import Case, CaseStatus, CasePriority
from src.core.audit_logger import AuditLogger
from src.governance.guardrails import GuardrailChecker

logger = logging.getLogger(__name__)


class WorkflowAgent:
    """Agent for managing compliance case lifecycle, approvals, and escalations.

    Handles case creation, status transitions, assignment, SLA tracking,
    and escalation paths with full audit trail.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.audit_logger = AuditLogger()
        self.guardrails = GuardrailChecker()
        self._load_workflow_rules()

    def _load_workflow_rules(self) -> None:
        """Load workflow rules and SLA configurations."""
        self.sla_rules = {
            CasePriority.LOW: {"triage_hours": 8, "investigation_hours": 120, "evidence_hours": 72},
            CasePriority.MEDIUM: {"triage_hours": 4, "investigation_hours": 96, "evidence_hours": 48},
            CasePriority.HIGH: {"triage_hours": 2, "investigation_hours": 72, "evidence_hours": 24},
            CasePriority.CRITICAL: {"triage_hours": 1, "investigation_hours": 24, "evidence_hours": 12},
        }

        self.escalation_matrix = {
            "risk_score_0.7": {
                "min_approvers": 1,
                "required_roles": ["SENIOR_COMPLIANCE_OFFICER"],
                "timeout_hours": 24,
            },
            "risk_score_0.9": {
                "min_approvers": 1,
                "required_roles": ["HEAD_OF_COMPLIANCE"],
                "timeout_hours": 4,
            },
            "str_recommendation": {
                "min_approvers": 1,
                "required_roles": ["MLRO"],
                "timeout_hours": 48,
            },
            "sla_breach_3d": {
                "auto_escalate": True,
                "escalate_to": "TEAM_MANAGER",
            },
        }

        self.approval_chains = {
            "low": ["COMPLIANCE_OFFICER", "TEAM_LEAD"],
            "medium": ["COMPLIANCE_OFFICER", "TEAM_LEAD", "MANAGER"],
            "high": ["COMPLIANCE_OFFICER", "MANAGER", "SENIOR_MANAGER"],
            "critical": ["COMPLIANCE_OFFICER", "SENIOR_MANAGER", "HEAD_OF_COMPLIANCE"],
        }

    def process(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a workflow management query.

        Args:
            query: Natural language workflow command.
            context: Execution context.

        Returns:
            Workflow operation results.
        """
        context = context or {}
        intent = self._classify_intent(query)

        if intent == "create_case":
            return self.create_case(context)
        elif intent == "update_status":
            case_id = context.get("case_id")
            new_status = context.get("new_status")
            if not case_id or not new_status:
                return {"error": "case_id and new_status required"}
            return self.update_case_status(case_id, CaseStatus(new_status), context)
        elif intent == "assign_case":
            case_id = context.get("case_id")
            assignee = context.get("assignee")
            if not case_id or not assignee:
                return {"error": "case_id and assignee required"}
            return self.assign_case(case_id, assignee, context)
        elif intent == "escalate":
            case_id = context.get("case_id")
            if not case_id:
                return {"error": "case_id required for escalation"}
            return self.escalate_case(case_id, context)
        elif intent == "check_sla":
            case_id = context.get("case_id")
            if not case_id:
                return {"error": "case_id required for SLA check"}
            return self.check_sla_status(case_id)
        else:
            return self._general_workflow_response(query, context)

    def create_case(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new compliance case.

        Args:
            context: Case creation context with type, priority, customer info.

        Returns:
            Created case details.
        """
        case_type = context.get("case_type", "transaction_monitoring")
        priority = CasePriority(context.get("priority", "medium"))
        customer_id = context.get("customer_id")

        # Generate case ID
        case_seq = context.get("sequence", "001")
        case_id = f"CS-{datetime.utcnow().strftime('%Y')}-{case_seq.zfill(5)}"

        # Calculate SLA deadline
        sla_hours = self.sla_rules[priority]["investigation_hours"]
        sla_deadline = datetime.utcnow() + timedelta(hours=sla_hours)

        # Create case
        case = {
            "case_id": case_id,
            "case_type": case_type,
            "status": CaseStatus.OPEN.value,
            "priority": priority.value,
            "title": context.get("title", f"Case {case_id}"),
            "description": context.get("description", ""),
            "customer_id": customer_id,
            "risk_score": context.get("risk_score", 0.0),
            "assigned_to": None,
            "sla_target_hours": sla_hours,
            "sla_deadline": sla_deadline.isoformat(),
            "created_at": datetime.utcnow().isoformat(),
            "created_by": context.get("user_id", "workflow_agent"),
            "timeline": [{
                "entry_id": "TE-0001",
                "timestamp": datetime.utcnow().isoformat(),
                "actor": context.get("user_id", "workflow_agent"),
                "action": "case_created",
                "description": f"Case created with {priority.value} priority",
            }],
        }

        self.audit_logger.log_action(
            action="case_created",
            actor_id=context.get("user_id", "workflow_agent"),
            resource_type="case",
            resource_id=case_id,
            action_details={
                "case_type": case_type,
                "priority": priority.value,
                "customer_id": customer_id,
            },
        )

        return {
            "case_id": case_id,
            "status": "created",
            "case": case,
            "next_steps": [
                f"Assign to compliance officer within {self.sla_rules[priority]['triage_hours']} hours",
                "Begin evidence collection",
                "Set up investigation workspace",
            ],
            "sla_deadline": sla_deadline.isoformat(),
        }

    def update_case_status(self, case_id: str, new_status: CaseStatus, context: Dict[str, Any]) -> Dict[str, Any]:
        """Update the status of a case.

        Args:
            case_id: The case to update.
            new_status: The new status.
            context: Update context.

        Returns:
            Updated case details.
        """
        case = self._fetch_case(case_id)
        old_status = case.get("status", "unknown")

        # Validate transition
        valid_transition = self._validate_status_transition(old_status, new_status.value)
        if not valid_transition:
            return {
                "error": f"Invalid status transition from {old_status} to {new_status.value}",
                "case_id": case_id,
            }

        # Update case
        case["status"] = new_status.value
        case["updated_at"] = datetime.utcnow().isoformat()
        case["updated_by"] = context.get("user_id", "workflow_agent")

        # Add timeline entry
        case["timeline"].append({
            "entry_id": f"TE-{len(case.get('timeline', [])) + 1:04d}",
            "timestamp": datetime.utcnow().isoformat(),
            "actor": context.get("user_id", "workflow_agent"),
            "action": "status_change",
            "description": f"Status changed from {old_status} to {new_status.value}",
        })

        self.audit_logger.log_action(
            action="case_status_updated",
            actor_id=context.get("user_id", "workflow_agent"),
            resource_type="case",
            resource_id=case_id,
            action_details={
                "old_status": old_status,
                "new_status": new_status.value,
            },
        )

        return {
            "case_id": case_id,
            "status": "updated",
            "new_status": new_status.value,
            "previous_status": old_status,
            "updated_at": datetime.utcnow().isoformat(),
        }

    def assign_case(self, case_id: str, assignee: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Assign a case to a compliance officer.

        Args:
            case_id: The case to assign.
            assignee: User ID of the assignee.
            context: Assignment context.

        Returns:
            Assignment details.
        """
        case = self._fetch_case(case_id)
        previous_assignee = case.get("assigned_to")

        case["assigned_to"] = assignee
        case["updated_at"] = datetime.utcnow().isoformat()

        self.audit_logger.log_action(
            action="case_assigned",
            actor_id=context.get("user_id", "workflow_agent"),
            resource_type="case",
            resource_id=case_id,
            action_details={
                "assignee": assignee,
                "previous_assignee": previous_assignee,
            },
        )

        return {
            "case_id": case_id,
            "status": "assigned",
            "assignee": assignee,
            "previous_assignee": previous_assignee,
            "assigned_at": datetime.utcnow().isoformat(),
        }

    def escalate_case(self, case_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Escalate a case to a higher authority.

        Args:
            case_id: The case to escalate.
            context: Escalation context.

        Returns:
            Escalation details.
        """
        case = self._fetch_case(case_id)
        risk_score = case.get("risk_score", 0)

        # Determine escalation level
        if risk_score >= 0.9:
            escalation_level = "CRITICAL"
            escalate_to = "HEAD_OF_COMPLIANCE"
        elif risk_score >= 0.7:
            escalation_level = "HIGH"
            escalate_to = "SENIOR_COMPLIANCE_OFFICER"
        else:
            escalation_level = "MEDIUM"
            escalate_to = "TEAM_MANAGER"

        case["status"] = CaseStatus.ESCALATED.value
        case["updated_at"] = datetime.utcnow().isoformat()

        self.audit_logger.log_action(
            action="case_escalated",
            actor_id="workflow_agent",
            resource_type="case",
            resource_id=case_id,
            action_details={
                "escalation_level": escalation_level,
                "escalate_to": escalate_to,
                "risk_score": risk_score,
                "reason": context.get("reason", "Risk score threshold exceeded"),
            },
            risk_score=risk_score,
        )

        return {
            "case_id": case_id,
            "status": "escalated",
            "escalation_level": escalation_level,
            "escalated_to": escalate_to,
            "reason": context.get("reason", "Risk score threshold exceeded"),
            "escalated_at": datetime.utcnow().isoformat(),
        }

    def check_sla_status(self, case_id: str) -> Dict[str, Any]:
        """Check SLA status for a case.

        Args:
            case_id: The case to check.

        Returns:
            SLA status with time remaining or overdue status.
        """
        case = self._fetch_case(case_id)
        sla_deadline_str = case.get("sla_deadline")

        if not sla_deadline_str:
            return {"case_id": case_id, "sla_status": "no_deadline_set"}

        sla_deadline = datetime.fromisoformat(sla_deadline_str.replace("Z", "+00:00"))
        now = datetime.utcnow()
        time_remaining = sla_deadline - now

        is_overdue = time_remaining.total_seconds() < 0
        hours_remaining = time_remaining.total_seconds() / 3600

        return {
            "case_id": case_id,
            "sla_status": "overdue" if is_overdue else "on_track",
            "sla_deadline": sla_deadline_str,
            "hours_remaining": round(hours_remaining, 2),
            "is_overdue": is_overdue,
            "priority": case.get("priority"),
        }

    def _classify_intent(self, query: str) -> str:
        query_lower = query.lower()
        if any(kw in query_lower for kw in ["create case", "open case", "new case"]):
            return "create_case"
        elif any(kw in query_lower for kw in ["update status", "change status", "set status"]):
            return "update_status"
        elif any(kw in query_lower for kw in ["assign", "reassign"]):
            return "assign_case"
        elif any(kw in query_lower for kw in ["escalate", "escalation"]):
            return "escalate"
        elif any(kw in query_lower for kw in ["check sla", "sla status", "deadline"]):
            return "check_sla"
        return "general"

    def _fetch_case(self, case_id: str) -> Dict[str, Any]:
        return {"case_id": case_id, "status": "open", "risk_score": 0.5, "priority": "medium", "timeline": []}

    def _validate_status_transition(self, old_status: str, new_status: str) -> bool:
        valid_transitions = {
            "open": ["under_review", "pending_evidence", "archived"],
            "under_review": ["pending_evidence", "pending_approval", "escalated", "resolved", "rejected"],
            "pending_evidence": ["under_review", "escalated"],
            "pending_approval": ["resolved", "rejected", "under_review"],
            "escalated": ["under_review", "resolved", "rejected"],
            "resolved": ["archived"],
            "rejected": ["archived"],
            "archived": [],
        }
        return new_status in valid_transitions.get(old_status, [])

    def _general_workflow_response(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "response": f"Workflow Agent received query: {query}",
            "available_actions": ["create_case", "update_status", "assign_case", "escalate", "check_sla"],
        }
