from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List

import anthropic
from dotenv import load_dotenv

from agent.prompts.risk_prompt import RISK_SYSTEM_PROMPT, build_risk_user_prompt
from agent.state import AgentState
from schemas.clause import RiskLevel

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


_RISK_WEIGHT = {
    RiskLevel.LOW: 10,
    RiskLevel.MEDIUM: 40,
    RiskLevel.HIGH: 70,
    RiskLevel.CRITICAL: 100,
}


def _assess_single_clause(clause, contract_type: str) -> dict:
    user_prompt = build_risk_user_prompt(clause.title, clause.text, contract_type)

    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=RISK_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    if raw_text.startswith("```"):
        lines = raw_text.split("\n")
        raw_text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        data = {
            "risk_level": "MEDIUM",
            "risk_reason": "Unable to parse risk assessment response.",
            "specific_concerns": [],
        }

    return {
        "clause_title": clause.title,
        "clause_category": clause.category.value,
        "risk_level": data.get("risk_level", "MEDIUM"),
        "risk_reason": data.get("risk_reason", ""),
        "specific_concerns": data.get("specific_concerns", []),
    }


def _compute_overall_score(assessments: List[dict]) -> int:
    if not assessments:
        return 0
    total = sum(_RISK_WEIGHT.get(RiskLevel(a["risk_level"]), 40) for a in assessments)
    return min(100, int(total / len(assessments)))


def assess_risk_node(state: AgentState) -> AgentState:
    clauses = state["clauses"]
    contract_type = state["contract_type"]

    assessments: List[dict] = []
    for clause in clauses:
        result = _assess_single_clause(clause, contract_type)
        assessments.append(result)

    overall_score = _compute_overall_score(assessments)
    has_critical = any(a["risk_level"] == "CRITICAL" for a in assessments)

    return {
        **state,
        "risk_assessments": assessments,
        "overall_risk_score": overall_score,
        "has_critical": has_critical,
    }
