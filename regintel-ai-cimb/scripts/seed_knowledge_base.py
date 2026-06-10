#!/usr/bin/env python3
"""Seed knowledge base with policy documents."""
import argparse
from pathlib import Path

def seed(kb_path):
    kb_dir = Path(kb_path)
    kb_dir.mkdir(parents=True, exist_ok=True)
    (kb_dir / "bnm_aml_cft.md").write_text("# BNM AML/CFT Policy\\n## Section 4: CDD\\nAll institutions must conduct CDD...")
    (kb_dir / "cimb_aml_policy.md").write_text("# CIMB AML Policy\\n## Risk Assessment\\nApply risk-based approach...")
    print(f"Knowledge base seeded at {kb_dir}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--path", default="knowledge_base/documents")
    args = p.parse_args()
    seed(args.path)
