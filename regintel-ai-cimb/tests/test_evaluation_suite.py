"""Evaluation scenarios."""
import pytest
from src.agents.coordinator import ComplianceCoordinator

SCENARIOS = [
    {"query": "EDD requirements for PEPs?", "expected": "policy_rag"},
    {"query": "Investigate alert AL-001", "expected": "transaction_monitor"},
    {"query": "Review KYC for C-10001", "expected": "kyc_review"},
]

class TestEvaluation:
    @pytest.mark.parametrize("s", SCENARIOS)
    def test_scenario(self, s):
        c = ComplianceCoordinator()
        r = c.route_request(s["query"])
        assert r["status"] == "routed"
