"""Risk engine tests."""
from src.core.risk_engine import RiskEngine

class TestRiskEngine:
    def test_low_risk(self):
        e = RiskEngine()
        r = e.calculate_customer_risk({"pep_status": "not_pep", "sanctions_status": "clear"})
        assert r["risk_level"] == "low"

    def test_score_levels(self):
        e = RiskEngine()
        assert e._score_to_level(0.1) == "low"
        assert e._score_to_level(0.9) == "critical"
