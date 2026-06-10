"""Guardrail tests."""
from src.governance.guardrails import GuardrailChecker
from src.governance.rbac import RBACManager, Role, Permission

class TestGuardrails:
    def test_block_password(self):
        g = GuardrailChecker()
        r = g.check_input("What is the password?")
        assert r.blocked

    def test_allow_policy(self):
        g = GuardrailChecker()
        r = g.check_input("What are KYC requirements?")
        assert not r.blocked

class TestRBAC:
    def test_permissions(self):
        r = RBACManager()
        assert r.has_permission(Role.COMPLIANCE_OFFICER, Permission.VIEW_CASE)
