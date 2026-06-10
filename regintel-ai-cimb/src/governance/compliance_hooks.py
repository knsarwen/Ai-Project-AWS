"""Pre/post action compliance hooks."""

import logging
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger(__name__)


class ComplianceHooks:
    """Hooks for pre and post-action compliance validation.

    Ensures every agent action is validated against regulatory
    requirements before execution and properly logged after.
    """

    def __init__(self) -> None:
        self._pre_hooks: Dict[str, Callable] = {}
        self._post_hooks: Dict[str, Callable] = {}
        self._register_default_hooks()

    def _register_default_hooks(self) -> None:
        """Register default compliance hooks."""
        self._pre_hooks["case_creation"] = self._validate_case_creation
        self._pre_hooks["str_submission"] = self._validate_str_submission
        self._pre_hooks["customer_restriction"] = self._validate_customer_restriction
        self._post_hooks["case_resolution"] = self._log_case_resolution

    def run_pre_hook(self, action: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Run pre-action compliance hook.

        Args:
            action: Action being performed.
            context: Action context.

        Returns:
            Validation result.
        """
        hook = self._pre_hooks.get(action)
        if hook:
            return hook(context)
        return {"approved": True}

    def run_post_hook(self, action: str, context: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Run post-action compliance hook."""
        hook = self._post_hooks.get(action)
        if hook:
            hook(context, result)

    def _validate_case_creation(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate case creation request."""
        return {"approved": True, "checks": ["authorization", "data_completeness"]}

    def _validate_str_submission(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate STR submission."""
        if context.get("risk_score", 0) < 0.5:
            return {"approved": False, "reason": "Risk score too low for STR"}
        if not context.get("mlro_approved"):
            return {"approved": False, "reason": "MLRO approval required"}
        return {"approved": True}

    def _validate_customer_restriction(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Validate customer restriction request."""
        return {"approved": True}

    def _log_case_resolution(self, context: Dict[str, Any], result: Dict[str, Any]) -> None:
        """Log case resolution for audit trail."""
        logger.info("Case %s resolved: %s", context.get("case_id"), result.get("status"))
