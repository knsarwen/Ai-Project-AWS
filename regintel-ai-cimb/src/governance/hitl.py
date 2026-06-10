"""Human-in-the-loop controls for high-risk decisions."""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)


class ApprovalRequest:
    """Represents a request for human approval."""

    def __init__(self, request_id: str, request_type: str, description: str, requested_by: str, risk_score: float):
        self.request_id = request_id
        self.request_type = request_type
        self.description = description
        self.requested_by = requested_by
        self.risk_score = risk_score
        self.status = "pending"  # pending, approved, denied, expired
        self.created_at = datetime.utcnow()
        self.resolved_at: Optional[datetime] = None
        self.resolved_by: Optional[str] = None
        self.comments: Optional[str] = None


class HITLController:
    """Manages human-in-the-loop approval workflows.

    Requires human approval for high-risk decisions, STR filings,
    and other sensitive operations.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._pending_requests: Dict[str, ApprovalRequest] = {}
        self._resolved_requests: Dict[str, ApprovalRequest] = {}

    def requires_approval(self, risk_score: float, action_type: str) -> bool:
        """Check if an action requires human approval.

        Args:
            risk_score: Calculated risk score (0-1).
            action_type: Type of action being taken.

        Returns:
            True if approval is required.
        """
        if not self.settings.governance.hitl_enabled:
            return False
        if risk_score >= self.settings.governance.hitl_risk_threshold:
            return True
        if action_type in ["str_filing", "case_escalation", "customer_restriction"]:
            return True
        return False

    def request_approval(self, request_type: str, description: str, requested_by: str, risk_score: float) -> ApprovalRequest:
        """Create an approval request.

        Args:
            request_type: Type of approval requested.
            description: Description of what needs approval.
            requested_by: Agent or user requesting.
            risk_score: Associated risk score.

        Returns:
            Created approval request.
        """
        request_id = f"APR-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        request = ApprovalRequest(request_id, request_type, description, requested_by, risk_score)
        self._pending_requests[request_id] = request
        logger.info("Approval requested: %s (type=%s, risk=%.2f)", request_id, request_type, risk_score)
        return request

    def approve(self, request_id: str, approver: str, comments: Optional[str] = None) -> Optional[ApprovalRequest]:
        """Approve a pending request.

        Args:
            request_id: The request to approve.
            approver: User approving the request.
            comments: Optional approval comments.

        Returns:
            Updated request or None if not found.
        """
        request = self._pending_requests.pop(request_id, None)
        if not request:
            return None
        request.status = "approved"
        request.resolved_at = datetime.utcnow()
        request.resolved_by = approver
        request.comments = comments
        self._resolved_requests[request_id] = request
        logger.info("Request %s approved by %s", request_id, approver)
        return request

    def deny(self, request_id: str, approver: str, comments: Optional[str] = None) -> Optional[ApprovalRequest]:
        """Deny a pending request."""
        request = self._pending_requests.pop(request_id, None)
        if not request:
            return None
        request.status = "denied"
        request.resolved_at = datetime.utcnow()
        request.resolved_by = approver
        request.comments = comments
        self._resolved_requests[request_id] = request
        logger.info("Request %s denied by %s", request_id, approver)
        return request

    def get_pending_requests(self) -> List[ApprovalRequest]:
        """Get all pending approval requests."""
        return list(self._pending_requests.values())
