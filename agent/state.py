from __future__ import annotations

from typing import TypedDict, Optional, List, Any


class AgentState(TypedDict):
    contract_text: str
    contract_type: str
    clauses: List[Any]
    risk_assessments: List[dict]
    overall_risk_score: int
    has_critical: bool
    missing_clauses: List[dict]
    recommendations: List[dict]
    report: Optional[dict]
    human_approved: bool
    human_notes: Optional[str]
    error: Optional[str]
