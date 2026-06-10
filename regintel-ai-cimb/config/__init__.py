"""Configuration package for RegIntel AI.

Provides centralized configuration management including:
- Pydantic-based settings from environment variables
- AWS service configurations via YAML
- Agent behavior configurations
- Guardrail rules and compliance settings
"""

from config.settings import Settings, get_settings

__all__ = ["Settings", "get_settings"]
