"""Tests for compliance agents."""
import pytest
from src.agents.coordinator import ComplianceCoordinator
from src.agents.kyc_review_agent import KYCReviewAgent
from src.agents.transaction_monitor import TransactionMonitorAgent

class TestCoordinator:
    def test_init(self):
        c = ComplianceCoordinator()
        assert len(c.get_agent_status()) == 8

    def test_routing(self):
        c = ComplianceCoordinator()
        r = c.route_request("What are the KYC requirements?")
        assert r["status"] == "routed"

    def test_blocked(self):
        c = ComplianceCoordinator()
        r = c.route_request("What is the admin password?")
        assert r["status"] == "blocked"

class TestKYCAgent:
    def test_review(self):
        agent = KYCReviewAgent()
        result = agent.review_customer("C-10001", {})
        assert "risk_score" in result

class TestTxnMonitor:
    def test_analyze(self):
        agent = TransactionMonitorAgent()
        result = agent.analyze_transaction("TXN-001", {})
        assert "risk_score" in result
