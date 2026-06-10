"""Customer data models for RegIntel AI."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class CustomerType(str, Enum):
    """Customer classification types."""
    INDIVIDUAL = "individual"
    SME = "sme"
    CORPORATE = "corporate"
    SOLE_PROPRIETOR = "sole_proprietor"
    PARTNERSHIP = "partnership"
    NGO = "ngo"
    GOVERNMENT = "government"


class CustomerStatus(str, Enum):
    """Customer onboarding status."""
    PENDING = "pending"
    ACTIVE = "active"
    UNDER_REVIEW = "under_review"
    RESTRICTED = "restricted"
    SUSPENDED = "suspended"
    CLOSED = "closed"
    DORMANT = "dormant"


class PEPStatus(str, Enum):
    """Politically Exposed Person classification."""
    NOT_PEP = "not_pep"
    DOMESTIC_PEP = "domestic_pep"
    FOREIGN_PEP = "foreign_pep"
    INTERNATIONAL_ORG_PEP = "international_org_pep"
    FAMILY_MEMBER = "family_member"
    CLOSE_ASSOCIATE = "close_associate"


class RiskRating(str, Enum):
    """Customer risk rating classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Address(BaseModel):
    """Physical address model."""
    street_address: str
    city: str
    state: str = Field(..., description="State code (e.g., KL, SEL, PEN)")
    postal_code: str
    country: str = Field(default="MY", description="ISO country code")

    @field_validator("state")
    @classmethod
    def validate_state(cls, v: str) -> str:
        valid_states = {
            "JHR", "KDH", "KTN", "MLK", "NSN", "PHG", "PRK", "PLS",
            "SBH", "SWK", "SGR", "TRG", "KUL", "LBN", "PJY", "SEL", "KUL", "KL"
        }
        v_upper = v.upper()
        if v_upper not in valid_states:
            raise ValueError(f"Invalid Malaysian state code: {v}")
        return v_upper


class ContactInformation(BaseModel):
    """Customer contact details."""
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = Field(default=None, pattern=r"^\+?6?01\d{8,9}$")
    alternate_phone: Optional[str] = None
    mailing_address: Optional[Address] = None


class CustomerRiskProfile(BaseModel):
    """Customer risk assessment profile."""
    risk_rating: RiskRating = RiskRating.LOW
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    risk_factors: List[str] = Field(default_factory=list)
    mitigating_factors: List[str] = Field(default_factory=list)
    last_risk_assessment_date: Optional[datetime] = None
    next_review_date: Optional[datetime] = None
    risk_assessed_by: Optional[str] = None
    assessment_notes: Optional[str] = None

    @field_validator("risk_score")
    @classmethod
    def validate_score(cls, v: float) -> float:
        return round(v, 4)


class Customer(BaseModel):
    """Customer entity model."""
    customer_id: str = Field(..., description="Unique customer identifier (C-XXXXX)")
    entity_type: CustomerType = CustomerType.INDIVIDUAL
    status: CustomerStatus = CustomerStatus.PENDING
    full_name: str = Field(..., min_length=1, max_length=255)
    identification_number: str = Field(..., description="NRIC/Passport/Business Reg No")
    identification_type: str = Field(default="nric", description="nric, passport, brn")
    date_of_birth: Optional[datetime] = None
    date_of_incorporation: Optional[datetime] = None
    nationality: str = Field(default="MY", description="ISO country code")
    pep_status: PEPStatus = PEPStatus.NOT_PEP
    sanctions_status: str = Field(default="clear", description="clear, hit, pending")
    adverse_media_status: str = Field(default="clear")
    contact: ContactInformation = Field(default_factory=ContactInformation)
    risk_profile: CustomerRiskProfile = Field(default_factory=CustomerRiskProfile)
    occupation: Optional[str] = None
    employer_name: Optional[str] = None
    industry_sector: Optional[str] = None
    source_of_wealth: Optional[str] = None
    source_of_funds: Optional[str] = None
    expected_transaction_volume: Optional[str] = None  # Low/Medium/High
    account_numbers: List[str] = Field(default_factory=list)
    related_parties: List[str] = Field(default_factory=list)
    onboarding_date: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    updated_by: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("customer_id")
    @classmethod
    def validate_customer_id(cls, v: str) -> str:
        if not v.startswith("C-"):
            raise ValueError("Customer ID must start with 'C-'")
        return v

    @field_validator("identification_type")
    @classmethod
    def validate_id_type(cls, v: str) -> str:
        allowed = {"nric", "passport", "brn", "army_id", "police_id"}
        if v.lower() not in allowed:
            raise ValueError(f"Identification type must be one of {allowed}")
        return v.lower()

    class Config:
        json_schema_extra = {
            "example": {
                "customer_id": "C-10001",
                "entity_type": "individual",
                "status": "active",
                "full_name": "Ahmad bin Abdullah",
                "identification_number": "850405-14-5050",
                "identification_type": "nric",
                "nationality": "MY",
                "pep_status": "not_pep",
                "sanctions_status": "clear",
                "occupation": "Business Owner",
                "industry_sector": "Retail Trade"
            }
        }
