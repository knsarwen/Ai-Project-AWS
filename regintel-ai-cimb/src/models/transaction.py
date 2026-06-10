"""Transaction data models for RegIntel AI."""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class TransactionType(str, Enum):
    """Types of financial transactions."""
    CASH_DEPOSIT = "cash_deposit"
    CASH_WITHDRAWAL = "cash_withdrawal"
    WIRE_TRANSFER = "wire_transfer"
    LOCAL_TRANSFER = "local_transfer"
    RTGS = "rtgs"
    IBG = "ibg"
    DUITNOW = "duitnow"
    CHEQUE = "cheque"
    FOREX = "forex"
    REMITTANCE = "remittance"
    TRADE_FINANCE = "trade_finance"
    CARD_PAYMENT = "card_payment"
    BILL_PAYMENT = "bill_payment"
    LOAN_DISBURSEMENT = "loan_disbursement"
    LOAN_REPAYMENT = "loan_repayment"


class TransactionStatus(str, Enum):
    """Transaction processing status."""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERSED = "reversed"
    FLAGGED = "flagged"
    BLOCKED = "blocked"
    UNDER_REVIEW = "under_review"


class JurisdictionRisk(str, Enum):
    """Jurisdiction risk classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    SANCTIONED = "sanctioned"


class Transaction(BaseModel):
    """Financial transaction entity."""
    transaction_id: str = Field(..., description="Unique transaction identifier (TXN-XXXXX)")
    reference_number: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    transaction_date: datetime = Field(default_factory=datetime.utcnow)
    value_date: Optional[datetime] = None
    transaction_type: TransactionType
    status: TransactionStatus = TransactionStatus.COMPLETED
    amount: Decimal = Field(..., decimal_places=2)
    currency: str = Field(default="MYR", description="ISO 4217 currency code")
    source_account: str = Field(..., description="Source account number")
    destination_account: Optional[str] = None
    customer_id: str = Field(..., description="Associated customer ID")
    counterparty_name: Optional[str] = None
    counterparty_account: Optional[str] = None
    counterparty_bank: Optional[str] = None
    counterparty_bank_bic: Optional[str] = None
    counterparty_country: Optional[str] = Field(default=None, description="ISO country code")
    purpose_of_transaction: Optional[str] = None
    transaction_details: Optional[str] = None
    channel: str = Field(default="branch", description="branch, ibanking, mbanking, atm, agent")
    initiated_by: Optional[str] = None
    approved_by: Optional[str] = None
    exchange_rate: Optional[Decimal] = None
    equivalent_myr_amount: Optional[Decimal] = None
    fee_amount: Optional[Decimal] = None
    is_structured: bool = Field(default=False, description="Potential structuring indicator")
    jurisdiction_risk: JurisdictionRisk = JurisdictionRisk.LOW
    is_cross_border: bool = Field(default=False)
    related_transactions: List[str] = Field(default_factory=list)
    flags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("transaction_id")
    @classmethod
    def validate_transaction_id(cls, v: str) -> str:
        if not v.startswith("TXN-"):
            raise ValueError("Transaction ID must start with 'TXN-'")
        return v

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Transaction amount must be positive")
        return v.quantize(Decimal("0.01"))

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        return v.upper()

    @property
    def is_high_value(self) -> bool:
        """Check if transaction exceeds RM 50,000 threshold."""
        return self.amount > Decimal("50000")

    @property
    def is_suspicious_pattern(self) -> bool:
        """Quick check for known suspicious patterns."""
        return bool(self.flags) or self.is_structured

    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN-2024-00001",
                "transaction_type": "wire_transfer",
                "amount": "150000.00",
                "currency": "MYR",
                "source_account": "1000123456789",
                "customer_id": "C-10001",
                "counterparty_country": "AE",
                "purpose_of_transaction": "Trade settlement"
            }
        }


class TransactionAlert(BaseModel):
    """Alert generated for suspicious transaction activity."""
    alert_id: str = Field(..., description="Unique alert identifier (AL-XXXXX)")
    transaction_ids: List[str] = Field(default_factory=list)
    customer_id: str
    alert_type: str = Field(..., description="Structuring, layering, rapid_movement, etc.")
    severity: str = Field(default="medium", description="low, medium, high, critical")
    risk_score: float = Field(..., ge=0.0, le=1.0)
    description: str
    triggered_rules: List[str] = Field(default_factory=list)
    typology_indicators: List[str] = Field(default_factory=list)
    status: str = Field(default="open", description="open, investigating, resolved, false_positive")
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    str_recommended: bool = Field(default=False)
    str_filed: bool = Field(default=False)
    case_id: Optional[str] = None

    @field_validator("alert_id")
    @classmethod
    def validate_alert_id(cls, v: str) -> str:
        if not v.startswith("AL-"):
            raise ValueError("Alert ID must start with 'AL-'")
        return v

    @property
    def requires_str(self) -> bool:
        """Check if STR filing is recommended."""
        return self.str_recommended and self.risk_score >= 0.7


class TransactionPattern(BaseModel):
    """Detected pattern across multiple transactions."""
    pattern_id: str = Field(..., description="Unique pattern identifier")
    customer_id: str
    pattern_type: str = Field(..., description="structuring, layering, integration, etc.")
    description: str
    transaction_ids: List[str]
    total_amount: Decimal
    currency: str = "MYR"
    period_start: datetime
    period_end: datetime
    frequency: int = Field(..., description="Number of occurrences")
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    risk_indicators: List[str] = Field(default_factory=list)
    compared_to_profile: str = Field(
        default="normal",
        description="How it compares: normal, elevated, anomalous"
    )
    recommended_action: str
    detected_at: datetime = Field(default_factory=datetime.utcnow)
