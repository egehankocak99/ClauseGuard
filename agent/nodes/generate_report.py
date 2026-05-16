from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import anthropic
from dotenv import load_dotenv

from agent.state import AgentState
from schemas.clause import Clause, RiskLevel
from schemas.report import ClauseAnalysis, MissingClause, Recommendation, RiskReport

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


_SUMMARY_SYSTEM = (
    "You are a senior legal analyst. Write a 2-3 sentence executive summary of the contract "
    "risk assessment results provided. Be direct and professional. Return only the summary text "
    "with no JSON wrapper."
)

_RISK_SCORE_TO_LEVEL = [
    (80, RiskLevel.CRITICAL),
    (55, RiskLevel.HIGH),
    (30, RiskLevel.MEDIUM),
    (0, RiskLevel.LOW),
]


def _score_to_level(score: int) -> RiskLevel:
    for threshold, level in _RISK_SCORE_TO_LEVEL:
        if score >= threshold:
            return level
    return RiskLevel.LOW


def _generate_executive_summary(
    contract_type: str, risk_score: int, critical_count: int, missing_count: int
) -> str:
    prompt = (
        f"Contract Type: {contract_type}\n"
        f"Overall Risk Score: {risk_score}/100\n"
        f"Critical Risk Clauses: {critical_count}\n"
        f"Missing Standard Clauses: {missing_count}\n\n"
        "Write the executive summary now."
    )
    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=256,
        system=_SUMMARY_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text.strip()


def generate_report_node(state: AgentState) -> AgentState:
    clauses: List[Clause] = state["clauses"]
    assessments: List[dict] = state["risk_assessments"]
    missing_raw: List[dict] = state["missing_clauses"]
    recommendations_raw: List[dict] = state["recommendations"]
    contract_type = state["contract_type"]
    overall_score = state.get("overall_risk_score", 0)

    assessment_map = {a["clause_title"]: a for a in assessments}

    rec_map: dict[str, Recommendation] = {}
    for r in recommendations_raw:
        rec = Recommendation(**r) if isinstance(r, dict) else r
        rec_map.setdefault(rec.clause_category, rec)

    clause_analyses: List[ClauseAnalysis] = []
    for clause in clauses:
        assessment = assessment_map.get(clause.title, {})
        risk_level = RiskLevel(assessment.get("risk_level", "MEDIUM"))
        analysis = ClauseAnalysis(
            clause=clause,
            risk_level=risk_level,
            risk_reason=assessment.get("risk_reason", ""),
            specific_concerns=assessment.get("specific_concerns", []),
            recommendation=rec_map.get(clause.category.value),
        )
        clause_analyses.append(analysis)

    missing_clauses = [MissingClause(**m) if isinstance(m, dict) else m for m in missing_raw]
    recommendations = [Recommendation(**r) if isinstance(r, dict) else r for r in recommendations_raw]

    critical_count = sum(1 for a in clause_analyses if a.risk_level == RiskLevel.CRITICAL)
    summary = _generate_executive_summary(
        contract_type, overall_score, critical_count, len(missing_clauses)
    )

    report = RiskReport(
        contract_type=contract_type,
        overall_risk_score=overall_score,
        overall_risk_level=_score_to_level(overall_score),
        executive_summary=summary,
        total_clauses_found=len(clauses),
        clause_analyses=clause_analyses,
        missing_clauses=missing_clauses,
        prioritized_recommendations=sorted(recommendations, key=lambda r: r.priority),
        analyzed_at=datetime.now(timezone.utc).isoformat(),
    )

    return {
        **state,
        "report": report.model_dump(),
    }
