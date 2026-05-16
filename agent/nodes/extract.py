from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List

import anthropic
from dotenv import load_dotenv

from agent.prompts.extract_prompt import EXTRACT_SYSTEM_PROMPT, build_extract_user_prompt
from agent.state import AgentState
from schemas.clause import Clause

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


def _parse_clauses(raw_json: str) -> List[Clause]:
    data = json.loads(raw_json)
    raw_clauses = data.get("clauses", [])
    clauses: List[Clause] = []
    for item in raw_clauses:
        try:
            clauses.append(Clause(**item))
        except Exception:
            continue
    return clauses


def extract_node(state: AgentState) -> AgentState:
    contract_text = state["contract_text"]
    contract_type = state["contract_type"]

    user_prompt = build_extract_user_prompt(contract_text, contract_type)

    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8192,
        system=EXTRACT_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    if raw_text.startswith("```"):
        lines = raw_text.split("\n")
        raw_text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

    clauses = _parse_clauses(raw_text)

    return {
        **state,
        "clauses": clauses,
    }
