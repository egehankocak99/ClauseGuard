from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field

from schemas.clause import Clause, RiskLevel


class Recommendation(BaseModel):
    clause_category: str
    issue: str
    recommendation_text: str
    priority: int = Field(..., ge=1, le=5, description="1 = highest priority")


class ClauseAnalysis(BaseModel):
    clause: Clause
    risk_level: RiskLevel
    risk_reason: str
    specific_concerns: List[str]
    recommendation: Optional[Recommendation] = None


class MissingClause(BaseModel):
    clause_name: str
    reason: str


class RiskReport(BaseModel):
    contract_type: str
    overall_risk_score: int = Field(..., ge=0, le=100)
    overall_risk_level: RiskLevel
    executive_summary: str
    total_clauses_found: int
    clause_analyses: List[ClauseAnalysis]
    missing_clauses: List[MissingClause]
    prioritized_recommendations: List[Recommendation]
    analyzed_at: str
