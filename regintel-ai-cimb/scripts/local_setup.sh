#!/bin/bash
set -e
echo "=== RegIntel AI Local Setup ==="
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env
echo "Setup complete. Run: make run"
