from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List

import anthropic
from dotenv import load_dotenv

from agent.prompts.recommend_prompt import RECOMMEND_SYSTEM_PROMPT, build_recommend_user_prompt
from agent.state import AgentState
from schemas.report import Recommendation

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


_HIGH_RISK_LEVELS = {"HIGH", "CRITICAL"}


def recommend_node(state: AgentState) -> AgentState:
    contract_type = state["contract_type"]
    assessments = state["risk_assessments"]
    missing_clauses = state["missing_clauses"]

    risky_clauses = [a for a in assessments if a["risk_level"] in _HIGH_RISK_LEVELS]

    user_prompt = build_recommend_user_prompt(contract_type, risky_clauses, missing_clauses)

    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=RECOMMEND_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    if raw_text.startswith("```"):
        lines = raw_text.split("\n")
        raw_text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

    try:
        data = json.loads(raw_text)
        raw_recs = data.get("recommendations", [])
    except json.JSONDecodeError:
        raw_recs = []

    recommendations: List[Recommendation] = []
    for item in raw_recs:
        try:
            recommendations.append(Recommendation(**item))
        except Exception:
            continue

    recommendations.sort(key=lambda r: r.priority)

    return {
        **state,
        "recommendations": [r.model_dump() for r in recommendations],
    }
