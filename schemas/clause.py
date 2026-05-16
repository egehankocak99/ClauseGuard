from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ClauseCategory(str, Enum):
    LIABILITY = "Liability"
    TERMINATION = "Termination"
    INTELLECTUAL_PROPERTY = "Intellectual Property"
    PAYMENT_TERMS = "Payment Terms"
    CONFIDENTIALITY = "Confidentiality"
    DISPUTE_RESOLUTION = "Dispute Resolution"
    GOVERNING_LAW = "Governing Law"
    INDEMNIFICATION = "Indemnification"
    FORCE_MAJEURE = "Force Majeure"
    NON_COMPETE = "Non-Compete"
    DATA_PROTECTION = "Data Protection"
    WARRANTIES = "Warranties"
    OTHER = "Other"


class Clause(BaseModel):
    category: ClauseCategory
    title: str = Field(..., description="Short descriptive title for this clause")
    text: str = Field(..., description="Full verbatim text of the clause")
    page_reference: Optional[str] = Field(
        None, description="Page or section reference within the original document"
    )
