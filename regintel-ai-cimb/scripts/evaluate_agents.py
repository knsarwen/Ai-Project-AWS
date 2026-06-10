#!/usr/bin/env python3
"""Run evaluation suite."""
import json
from pathlib import Path
from src.agents.coordinator import ComplianceCoordinator

def main():
    c = ComplianceCoordinator()
    results = []
    for case in [
        {"q": "EDD for PEPs?", "expected": "policy_rag"},
        {"q": "Investigate AL-001", "expected": "transaction_monitor"},
    ]:
        r = c.route_request(case["q"])
        results.append({"query": case["q"], "agents": r.get("selected_agents", []), "ok": case["expected"] in r.get("selected_agents", [])})
    Path("evaluation/results").mkdir(parents=True, exist_ok=True)
    with open("evaluation/results/run.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"Passed: {sum(1 for r in results if r['ok'])}/{len(results)}")

if __name__ == "__main__":
    main()
