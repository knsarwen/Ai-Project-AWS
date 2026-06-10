"""Case management data models for RegIntel AI."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class CaseStatus(str, Enum):
    """Case lifecycle status."""
    OPEN = "open"
    UNDER_REVIEW = "under_review"
    PENDING_EVIDENCE = "pending_evidence"
    PENDING_APPROVAL = "pending_approval"
    ESCALATED = "escalated"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class CasePriority(str, Enum):
    """Case priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CaseType(str, Enum):
    """Types of compliance cases."""
    KYC_REVIEW = "kyc_review"
    TRANSACTION_MONITORING = "transaction_monitoring"
    SANCTIONS_SCREENING = "sanctions_screening"
    PEP_REVIEW = "pep_review"
    ADVERSE_MEDIA = "adverse_media"
    REGULATORY_REPORTING = "regulatory_reporting"
    INVESTIGATION = "investigation"
    COMPLAINT = "complaint"
    AUDIT_FINDING = "audit_finding"
    MANUAL_REFERRAL = "manual_referral"


class CaseAssignment(BaseModel):
    """Case assignment details."""
    assigned_to: str = Field(..., description="User ID of assignee")
    assigned_by: str = Field(..., description="User ID who made the assignment")
    assigned_at: datetime = Field(default_factory=datetime.utcnow)
    previous_assignee: Optional[str] = None
    assignment_reason: Optional[str] = None


class CaseTimelineEntry(BaseModel):
    """Single entry in case timeline."""
    entry_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    actor: str = Field(..., description="User or agent who made the change")
    actor_type: str = Field(default="user", description="user, agent, system")
    action: str
    description: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CaseEvidence(BaseModel):
    """Evidence attached to a case."""
    evidence_id: str
    evidence_type: str = Field(..., description="document, transaction, screening_result, external_report, communication")
    description: str
    source: str
    s3_uri: Optional[str] = None
    uploaded_by: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    verification_status: str = Field(default="pending", description="pending, verified, rejected")
    verification_notes: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Case(BaseModel):
    """Compliance case entity."""
    case_id: str = Field(..., description="Unique case identifier (CS-XXXXX)")
    case_type: CaseType
    status: CaseStatus = CaseStatus.OPEN
    priority: CasePriority = CasePriority.MEDIUM
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    customer_id: Optional[str] = None
    related_transaction_ids: List[str] = Field(default_factory=list)
    related_alert_ids: List[str] = Field(default_factory=list)
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    risk_level: str = Field(default="low", description="low, medium, high, critical")
    assignment: Optional[CaseAssignment] = None
    evidence: List[CaseEvidence] = Field(default_factory=list)
    timeline: List[CaseTimelineEntry] = Field(default_factory=list)
    findings: Optional[str] = None
    recommendations: List[str] = Field(default_factory=list)
    approval_chain: List[Dict[str, Any]] = Field(default_factory=list)
    str_recommended: bool = Field(default=False)
    str_filed: bool = Field(default=False)
    str_reference: Optional[str] = None
    sla_target_hours: int = Field(default=120, description="5 business days default")
    sla_deadline: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str = Field(..., description="User or agent who created the case")
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    updated_by: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    resolution_notes: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("case_id")
    @classmethod
    def validate_case_id(cls, v: str) -> str:
        if not v.startswith("CS-"):
            raise ValueError("Case ID must start with 'CS-'")
        return v

    @field_validator("risk_score")
    @classmethod
    def validate_risk_score(cls, v: float) -> float:
        return round(v, 4)

    @field_validator("risk_level", mode="before")
    @classmethod
    def derive_risk_level(cls, v, info) -> str:
        if v and v != "low":
            return v
        data = info.data
        score = data.get("risk_score", 0.0)
        if score >= 0.8:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.3:
            return "medium"
        return "low"

    @property
    def is_overdue(self) -> bool:
        """Check if case has exceeded SLA."""
        if self.sla_deadline and self.status not in (CaseStatus.RESOLVED, CaseStatus.REJECTED, CaseStatus.ARCHIVED):
            return datetime.utcnow() > self.sla_deadline
        return False

    @property
    def requires_approval(self) -> bool:
        """Check if case requires human approval."""
        return self.risk_score >= 0.7 or self.str_recommended

    def add_timeline_entry(self, actor: str, action: str, description: str, actor_type: str = "user", metadata: Optional[Dict] = None) -> None:
        """Add a timeline entry to the case."""
        entry = CaseTimelineEntry(
            entry_id=f"TE-{len(self.timeline) + 1:04d}",
            actor=actor,
            actor_type=actor_type,
            action=action,
            description=description,
            metadata=metadata or {}
        )
        self.timeline.append(entry)
        self.updated_at = datetime.utcnow()

    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "CS-2024-00123",
                "case_type": "transaction_monitoring",
                "status": "under_review",
                "priority": "high",
                "title": "Suspicious wire transfer pattern - Customer C-10001",
                "description": "Multiple large wire transfers to high-risk jurisdiction detected over 7-day period",
                "customer_id": "C-10001",
                "risk_score": 0.82,
                "str_recommended": True
            }
        }
