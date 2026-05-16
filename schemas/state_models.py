from __future__ import annotations

from typing import List

from pydantic import BaseModel

from schemas.clause import Clause, RiskLevel


class IngestOutput(BaseModel):
    contract_text: str
    contract_type: str


class ExtractOutput(BaseModel):
    clauses: List[Clause]


class ClauseRiskDetail(BaseModel):
    clause_title: str
    clause_category: str
    risk_level: RiskLevel
    risk_reason: str
    specific_concerns: List[str]


class RiskAssessmentOutput(BaseModel):
    assessments: List[ClauseRiskDetail]
    overall_risk_score: int
    has_critical: bool


class MissingClauseItem(BaseModel):
    clause_name: str
    reason: str


class MissingClausesOutput(BaseModel):
    missing_clauses: List[MissingClauseItem]
