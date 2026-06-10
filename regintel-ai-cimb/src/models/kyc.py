"""KYC document and review data models for RegIntel AI."""

from datetime import date, datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class DocumentType(str, Enum):
    """Types of KYC documents."""
    NRIC = "nric"
    PASSPORT = "passport"
    DRIVING_LICENSE = "driving_license"
    UTILITY_BILL = "utility_bill"
    BANK_STATEMENT = "bank_statement"
    PAYSLIP = "payslip"
    BUSINESS_REGISTRATION = "business_registration"
    FORM_9 = "form_9"  # Companies Act - Certificate of Incorporation
    FORM_24 = "form_24"  # Return of Allotment of Shares
    FORM_49 = "form_49"  # Particulars of Directors
    MEMORANDUM_ARTICLES = "memorandum_articles"
    BOARD_RESOLUTION = "board_resolution"
    PARTNERSHIP_AGREEMENT = "partnership_agreement"
    TRUST_DEED = "trust_deed"
    SOURCE_OF_WEALTH_DOC = "source_of_wealth_doc"
    TAX_RETURN = "tax_return"
    AUDITED_ACCOUNTS = "audited_accounts"
    COMPANY_PROFILE = "company_profile"
    OTHER = "other"


class DocumentStatus(str, Enum):
    """Document verification status."""
    PENDING = "pending"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"
    REQUESTED = "requested"


class KYCDocument(BaseModel):
    """KYC document entity."""
    document_id: str = Field(..., description="Unique document identifier (DOC-XXXXX)")
    customer_id: str
    document_type: DocumentType
    document_number: Optional[str] = None
    document_name: str
    file_name: str
    file_size_bytes: int = Field(..., gt=0)
    mime_type: str
    s3_uri: str
    upload_date: datetime = Field(default_factory=datetime.utcnow)
    uploaded_by: str
    expiry_date: Optional[date] = None
    issue_date: Optional[date] = None
    issuing_authority: Optional[str] = None
    status: DocumentStatus = DocumentStatus.SUBMITTED
    verification_result: Optional[str] = None
    verification_details: Optional[str] = None
    verified_by: Optional[str] = None
    verified_at: Optional[datetime] = None
    ocr_extracted_text: Optional[str] = None
    ocr_confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("document_id")
    @classmethod
    def validate_document_id(cls, v: str) -> str:
        if not v.startswith("DOC-"):
            raise ValueError("Document ID must start with 'DOC-'")
        return v

    @property
    def is_expired(self) -> bool:
        """Check if document has expired."""
        if self.expiry_date:
            return date.today() > self.expiry_date
        return False

    @property
    def days_until_expiry(self) -> Optional[int]:
        """Get days until document expires."""
        if self.expiry_date:
            delta = self.expiry_date - date.today()
            return delta.days
        return None


class KYCReview(BaseModel):
    """KYC review session for a customer."""
    review_id: str = Field(..., description="Unique review identifier (KYC-XXXXX)")
    customer_id: str
    review_type: str = Field(..., description="onboarding, periodic, triggered, event_driven")
    risk_assessment: str = Field(default="low", description="low, medium, high, critical")
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    documents_reviewed: List[str] = Field(default_factory=list)
    missing_documents: List[str] = Field(default_factory=list)
    pep_screening_result: Optional[str] = None
    sanctions_screening_result: Optional[str] = None
    adverse_media_result: Optional[str] = None
    screening_hits: List[Dict[str, Any]] = Field(default_factory=list)
    red_flags: List[str] = Field(default_factory=list)
    mitigating_factors: List[str] = Field(default_factory=list)
    recommended_due_diligence: str = Field(default="sdd", description="sdd, cdd, edd")
    reviewer_notes: Optional[str] = None
    reviewer_id: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    next_review_date: Optional[date] = None
    status: str = Field(default="pending", description="pending, in_progress, completed, approved, rejected")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("review_id")
    @classmethod
    def validate_review_id(cls, v: str) -> str:
        if not v.startswith("KYC-"):
            raise ValueError("Review ID must start with 'KYC-'")
        return v

    @field_validator("risk_score")
    @classmethod
    def validate_risk_score(cls, v: float) -> float:
        return round(v, 4)
