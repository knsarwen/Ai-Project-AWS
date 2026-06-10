"""Role-based access control for RegIntel AI."""

import logging
from enum import Enum
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)


class Role(str, Enum):
    """Compliance team roles."""
    COMPLIANCE_OFFICER = "compliance_officer"
    SENIOR_COMPLIANCE_OFFICER = "senior_compliance_officer"
    TEAM_LEAD = "team_lead"
    MANAGER = "manager"
    SENIOR_MANAGER = "senior_manager"
    HEAD_OF_COMPLIANCE = "head_of_compliance"
    MLRO = "mlro"
    INTERNAL_AUDIT = "internal_audit"
    SYSTEM_ADMIN = "system_admin"
    READ_ONLY = "read_only"


class Permission(str, Enum):
    """Available permissions."""
    VIEW_CASE = "view_case"
    CREATE_CASE = "create_case"
    EDIT_CASE = "edit_case"
    DELETE_CASE = "delete_case"
    APPROVE_CASE = "approve_case"
    VIEW_CUSTOMER = "view_customer"
    EDIT_CUSTOMER = "edit_customer"
    VIEW_TRANSACTION = "view_transaction"
    FLAG_TRANSACTION = "flag_transaction"
    VIEW_REPORT = "view_report"
    CREATE_REPORT = "create_report"
    SUBMIT_STR = "submit_str"
    VIEW_AUDIT_LOG = "view_audit_log"
    MANAGE_USERS = "manage_users"
    CONFIGURE_SYSTEM = "configure_system"
    RUN_AGENT = "run_agent"
    OVERRIDE_GUARDRAIL = "override_guardrail"


class RBACManager:
    """Manages role-based access control.

    Defines roles, permissions, and access policies
    mapped to CIMB's compliance team structure.
    """

    def __init__(self) -> None:
        self._role_permissions: Dict[Role, Set[Permission]] = {
            Role.COMPLIANCE_OFFICER: {
                Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
                Permission.VIEW_CUSTOMER, Permission.VIEW_TRANSACTION, Permission.FLAG_TRANSACTION,
                Permission.VIEW_REPORT, Permission.CREATE_REPORT, Permission.RUN_AGENT,
            },
            Role.SENIOR_COMPLIANCE_OFFICER: {
                Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
                Permission.APPROVE_CASE, Permission.VIEW_CUSTOMER, Permission.VIEW_TRANSACTION,
                Permission.FLAG_TRANSACTION, Permission.VIEW_REPORT, Permission.CREATE_REPORT,
                Permission.RUN_AGENT,
            },
            Role.TEAM_LEAD: {
                Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
                Permission.APPROVE_CASE, Permission.VIEW_CUSTOMER, Permission.VIEW_TRANSACTION,
                Permission.VIEW_REPORT, Permission.CREATE_REPORT, Permission.RUN_AGENT,
            },
            Role.MANAGER: {
                Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
                Permission.APPROVE_CASE, Permission.DELETE_CASE, Permission.VIEW_CUSTOMER,
                Permission.VIEW_TRANSACTION, Permission.VIEW_REPORT, Permission.CREATE_REPORT,
                Permission.SUBMIT_STR, Permission.RUN_AGENT,
            },
            Role.MLRO: {
                Permission.VIEW_CASE, Permission.EDIT_CASE, Permission.APPROVE_CASE,
                Permission.VIEW_CUSTOMER, Permission.VIEW_TRANSACTION, Permission.VIEW_REPORT,
                Permission.CREATE_REPORT, Permission.SUBMIT_STR, Permission.VIEW_AUDIT_LOG,
                Permission.RUN_AGENT, Permission.OVERRIDE_GUARDRAIL,
            },
            Role.HEAD_OF_COMPLIANCE: {
                Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
                Permission.APPROVE_CASE, Permission.DELETE_CASE, Permission.VIEW_CUSTOMER,
                Permission.VIEW_TRANSACTION, Permission.VIEW_REPORT, Permission.CREATE_REPORT,
                Permission.SUBMIT_STR, Permission.VIEW_AUDIT_LOG, Permission.MANAGE_USERS,
                Permission.CONFIGURE_SYSTEM, Permission.RUN_AGENT, Permission.OVERRIDE_GUARDRAIL,
            },
            Role.INTERNAL_AUDIT: {
                Permission.VIEW_CASE, Permission.VIEW_CUSTOMER, Permission.VIEW_TRANSACTION,
                Permission.VIEW_REPORT, Permission.VIEW_AUDIT_LOG,
            },
            Role.READ_ONLY: {
                Permission.VIEW_CASE, Permission.VIEW_REPORT,
            },
        }

    def has_permission(self, role: Role, permission: Permission) -> bool:
        """Check if a role has a specific permission."""
        return permission in self._role_permissions.get(role, set())

    def get_role_permissions(self, role: Role) -> List[Permission]:
        """Get all permissions for a role."""
        return sorted(list(self._role_permissions.get(role, set())))

    def check_access(self, role: Role, required_permissions: List[Permission]) -> bool:
        """Check if a role has all required permissions."""
        role_perms = self._role_permissions.get(role, set())
        return all(perm in role_perms for perm in required_permissions)
