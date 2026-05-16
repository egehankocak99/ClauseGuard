from __future__ import annotations

import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from agent.prompts.missing_prompt import MISSING_SYSTEM_PROMPT, build_missing_user_prompt
from agent.state import AgentState

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


def identify_missing_node(state: AgentState) -> AgentState:
    contract_type = state["contract_type"]
    clauses = state["clauses"]

    present_categories = list({c.category.value for c in clauses})
    user_prompt = build_missing_user_prompt(contract_type, present_categories)

    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=MISSING_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw_text = message.content[0].text.strip()

    if raw_text.startswith("```"):
        lines = raw_text.split("\n")
        raw_text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

    try:
        data = json.loads(raw_text)
        missing = data.get("missing_clauses", [])
    except json.JSONDecodeError:
        missing = []

    return {
        **state,
        "missing_clauses": missing,
    }
