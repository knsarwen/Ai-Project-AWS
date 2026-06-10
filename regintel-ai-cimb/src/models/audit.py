"""Audit log data models for RegIntel AI."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AuditAction(str, Enum):
    """Types of auditable actions."""
    # Agent actions
    AGENT_QUERY = "agent_query"
    AGENT_RESPONSE = "agent_response"
    AGENT_ROUTING = "agent_routing"
    AGENT_ERROR = "agent_error"

    # Case actions
    CASE_CREATED = "case_created"
    CASE_UPDATED = "case_updated"
    CASE_ASSIGNED = "case_assigned"
    CASE_ESCALATED = "case_escalated"
    CASE_RESOLVED = "case_resolved"
    CASE_ARCHIVED = "case_archived"

    # Document actions
    DOCUMENT_UPLOADED = "document_uploaded"
    DOCUMENT_VERIFIED = "document_verified"
    DOCUMENT_REJECTED = "document_rejected"
    DOCUMENT_VIEWED = "document_viewed"

    # Transaction actions
    TRANSACTION_FLAGGED = "transaction_flagged"
    TRANSACTION_REVIEWED = "transaction_reviewed"
    TRANSACTION_BLOCKED = "transaction_blocked"
    TRANSACTION_RELEASED = "transaction_released"

    # Reporting actions
    REPORT_GENERATED = "report_generated"
    REPORT_APPROVED = "report_approved"
    REPORT_SUBMITTED = "report_submitted"
    REPORT_REJECTED = "report_rejected"

    # User actions
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_ACTION = "user_action"
    PERMISSION_DENIED = "permission_denied"

    # Governance actions
    GUARDRAIL_TRIGGERED = "guardrail_triggered"
    HITL_APPROVAL_REQUESTED = "hitl_approval_requested"
    HITL_APPROVAL_GRANTED = "hitl_approval_granted"
    HITL_APPROVAL_DENIED = "hitl_approval_denied"
    ESCALATION_TRIGGERED = "escalation_triggered"

    # System actions
    SYSTEM_STARTUP = "system_startup"
    SYSTEM_SHUTDOWN = "system_shutdown"
    CONFIG_CHANGED = "config_changed"
    BACKUP_COMPLETED = "backup_completed"


class AuditLogLevel(str, Enum):
    """Audit log severity levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditLogEntry(BaseModel):
    """Immutable audit log entry for compliance tracking."""
    log_id: str = Field(..., description="Unique log identifier (AUD-XXXXX)")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    action: AuditAction
    level: AuditLogLevel = AuditLogLevel.INFO
    actor_id: str = Field(..., description="User ID or agent name")
    actor_type: str = Field(default="user", description="user, agent, system")
    actor_role: Optional[str] = None
    session_id: Optional[str] = None
    request_id: Optional[str] = None
    resource_type: str = Field(..., description="case, customer, transaction, document, report, system")
    resource_id: Optional[str] = None
    action_details: Dict[str, Any] = Field(default_factory=dict)
    before_state: Optional[Dict[str, Any]] = None
    after_state: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    risk_score: Optional[float] = None
    guardrail_triggers: list = Field(default_factory=list)
    approval_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    tamper_proof_hash: Optional[str] = None

    @property
    def is_high_risk(self) -> bool:
        """Check if this is a high-risk audit event."""
        if self.risk_score and self.risk_score >= 0.7:
            return True
        if self.level in (AuditLogLevel.ERROR, AuditLogLevel.CRITICAL):
            return True
        if self.action in (
            AuditAction.GUARDRAIL_TRIGGERED,
            AuditAction.ESCALATION_TRIGGERED,
            AuditAction.PERMISSION_DENIED,
            AuditAction.TRANSACTION_BLOCKED,
        ):
            return True
        return False

    @property
    def requires_notification(self) -> bool:
        """Check if this event requires immediate notification."""
        return self.is_high_risk or self.level == AuditLogLevel.CRITICAL

    class Config:
        json_schema_extra = {
            "example": {
                "log_id": "AUD-2024-00001",
                "action": "case_created",
                "level": "info",
                "actor_id": "user@example.com",
                "actor_type": "user",
                "resource_type": "case",
                "resource_id": "CS-2024-00123",
                "action_details": {
                    "case_type": "transaction_monitoring",
                    "priority": "high"
                },
                "risk_score": 0.82
            }
        }
