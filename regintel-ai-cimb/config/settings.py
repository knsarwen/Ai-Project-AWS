"""Centralized application settings using pydantic-settings.

All configuration is loaded from environment variables with sensible defaults.
Use the `get_settings()` function to access the singleton settings instance.
"""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AWSSettings(BaseSettings):
    """AWS service configuration."""

    model_config = SettingsConfigDict(
        env_prefix="AWS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    region: str = Field(default="ap-southeast-1", description="AWS region")
    profile: str = Field(default="default", description="AWS CLI profile name")
    access_key_id: Optional[str] = Field(default=None, description="AWS access key ID")
    secret_access_key: Optional[str] = Field(default=None, description="AWS secret access key")
    session_token: Optional[str] = Field(default=None, description="AWS session token")


class BedrockSettings(BaseSettings):
    """Amazon Bedrock configuration."""

    model_config = SettingsConfigDict(
        env_prefix="BEDROCK_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    region: str = Field(default="ap-southeast-1", description="Bedrock region")
    model_id: str = Field(
        default="anthropic.claude-3-5-sonnet-20241022-v2:0",
        description="Primary Bedrock model ID",
    )
    embedding_model_id: str = Field(
        default="amazon.titan-embed-text-v2:0",
        description="Embedding model ID",
    )
    inference_profile_arn: Optional[str] = Field(
        default=None, description="Bedrock inference profile ARN"
    )
    max_tokens: int = Field(default=4096, description="Maximum tokens for generation")
    temperature: float = Field(default=0.2, description="Model temperature")
    top_p: float = Field(default=0.9, description="Top-p sampling parameter")
    timeout: int = Field(default=60, description="API timeout in seconds")
    guardrail_id: Optional[str] = Field(default=None, description="Bedrock Guardrail ID")
    guardrail_version: str = Field(default="DRAFT", description="Guardrail version")

    @field_validator("temperature")
    @classmethod
    def validate_temperature(cls, v: float) -> float:
        if not 0.0 <= v <= 2.0:
            raise ValueError("Temperature must be between 0.0 and 2.0")
        return v

    @field_validator("top_p")
    @classmethod
    def validate_top_p(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("Top-p must be between 0.0 and 1.0")
        return v


class CognitoSettings(BaseSettings):
    """Amazon Cognito authentication configuration."""

    model_config = SettingsConfigDict(
        env_prefix="COGNITO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    user_pool_id: str = Field(..., description="Cognito User Pool ID")
    app_client_id: str = Field(..., description="Cognito App Client ID")
    app_client_secret: Optional[str] = Field(default=None, description="Cognito App Client Secret")
    region: str = Field(default="ap-southeast-1", description="Cognito region")
    domain: Optional[str] = Field(default=None, description="Cognito hosted UI domain")


class DynamoDBSettings(BaseSettings):
    """DynamoDB table configuration."""

    model_config = SettingsConfigDict(
        env_prefix="DYNAMODB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    case_table: str = Field(default="regintel-cases", description="Case table name")
    customer_table: str = Field(default="regintel-customers", description="Customer table name")
    transaction_table: str = Field(
        default="regintel-transactions", description="Transaction table name"
    )
    audit_log_table: str = Field(
        default="regintel-audit-logs", description="Audit log table name"
    )
    kyc_document_table: str = Field(
        default="regintel-kyc-documents", description="KYC document table name"
    )
    policy_table: str = Field(default="regintel-policies", description="Policy table name")
    workflow_state_table: str = Field(
        default="regintel-workflow-states", description="Workflow state table name"
    )


class S3Settings(BaseSettings):
    """S3 bucket configuration."""

    model_config = SettingsConfigDict(
        env_prefix="S3_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    document_bucket: str = Field(default="regintel-documents-cimb")
    evidence_bucket: str = Field(default="regintel-evidence-cimb")
    report_bucket: str = Field(default="regintel-reports-cimb")
    knowledge_base_bucket: str = Field(default="regintel-kb-cimb")
    pre_signed_url_expiry: int = Field(default=3600, description="Pre-signed URL expiry in seconds")


class RAGSettings(BaseSettings):
    """RAG and Knowledge Base configuration."""

    model_config = SettingsConfigDict(
        env_prefix="KB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    index_path: str = Field(default="knowledge_base/faiss_index")
    documents_path: str = Field(default="knowledge_base/documents")
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    top_k: int = Field(default=5, description="Number of top documents to retrieve")
    similarity_threshold: float = Field(default=0.7)
    rerank_enabled: bool = Field(default=True)


class GovernanceSettings(BaseSettings):
    """Governance and compliance settings."""

    model_config = SettingsConfigDict(
        env_prefix="",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    hitl_enabled: bool = Field(default=True, alias="HITL_ENABLED")
    hitl_risk_threshold: float = Field(default=0.7, alias="HITL_RISK_THRESHOLD")
    hitl_escalation_enabled: bool = Field(default=True, alias="HITL_ESCALATION_ENABLED")

    risk_scoring_low_threshold: float = Field(default=0.3, alias="RISK_SCORING_LOW_THRESHOLD")
    risk_scoring_medium_threshold: float = Field(default=0.6, alias="RISK_SCORING_MEDIUM_THRESHOLD")
    risk_scoring_high_threshold: float = Field(default=0.8, alias="RISK_SCORING_HIGH_THRESHOLD")

    regulatory_authority: str = Field(
        default="Bank Negara Malaysia (BNM)", alias="REGULATORY_AUTHORITY"
    )
    reporting_deadline_days: int = Field(default=15, alias="REPORTING_DEADLINE_DAYS")


class StreamlitSettings(BaseSettings):
    """Streamlit UI configuration."""

    model_config = SettingsConfigDict(
        env_prefix="STREAMLIT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    server_port: int = Field(default=8501)
    server_headless: bool = Field(default=True)
    browser_gather_usage_stats: bool = Field(default=False)
    theme_base: str = Field(default="light")


class FeatureFlags(BaseSettings):
    """Feature flag configuration."""

    model_config = SettingsConfigDict(
        env_prefix="FEATURE_ENABLE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    kb_assistant: bool = Field(default=True, alias="FEATURE_ENABLE_KB_ASSISTANT")
    investigation_console: bool = Field(default=True, alias="FEATURE_ENABLE_INVESTIGATION_CONSOLE")
    reporting_workspace: bool = Field(default=True, alias="FEATURE_ENABLE_REPORTING_WORKSPACE")
    audit_logs: bool = Field(default=True, alias="FEATURE_ENABLE_AUDIT_LOGS")
    architecture_view: bool = Field(default=True, alias="FEATURE_ENABLE_ARCHITECTURE_VIEW")
    advanced_analytics: bool = Field(default=False, alias="FEATURE_ENABLE_ADVANCED_ANALYTICS")
    real_time_alerts: bool = Field(default=True, alias="FEATURE_ENABLE_REAL_TIME_ALERTS")


class Settings(BaseSettings):
    """Root application settings.

    Aggregates all sub-settings into a single configuration object.
    Access nested settings via: settings.aws.region, settings.bedrock.model_id, etc.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="RegIntel AI", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_debug: bool = Field(default=False, alias="APP_DEBUG")
    app_log_level: str = Field(default="INFO", alias="APP_LOG_LEVEL")
    app_secret_key: str = Field(default="change-me-in-production", alias="APP_SECRET_KEY")

    # Nested settings
    aws: AWSSettings = Field(default_factory=AWSSettings)
    bedrock: BedrockSettings = Field(default_factory=BedrockSettings)
    cognito: CognitoSettings = Field(default_factory=CognitoSettings)
    dynamodb: DynamoDBSettings = Field(default_factory=DynamoDBSettings)
    s3: S3Settings = Field(default_factory=S3Settings)
    rag: RAGSettings = Field(default_factory=RAGSettings)
    governance: GovernanceSettings = Field(default_factory=GovernanceSettings)
    streamlit: StreamlitSettings = Field(default_factory=StreamlitSettings)
    features: FeatureFlags = Field(default_factory=FeatureFlags)

    # Bank-specific settings
    bank_name: str = Field(default="CIMB Bank Berhad", alias="BANK_NAME")
    bank_swift: str = Field(default="CIBBMYKL", alias="BANK_SWIFT")
    bank_license: str = Field(default="", alias="BANK_LICENSE")
    aml_cft_act: str = Field(
        default="Anti-Money Laundering, Anti-Terrorism Financing and Proceeds of Unlawful Activities Act 2001",
        alias="AML_CFT_ACT",
    )

    @field_validator("app_log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v = v.upper()
        if v not in allowed:
            raise ValueError(f"Log level must be one of {allowed}")
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env.lower() == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.

    Returns:
        Settings: The application settings singleton.
    """
    return Settings()
