from __future__ import annotations

import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from agent.state import AgentState
from ingestion.preprocessor import clean_contract_text

_ENV_PATH = Path(__file__).parents[2] / ".env"


def _get_client() -> anthropic.Anthropic:
    load_dotenv(_ENV_PATH, override=True)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return anthropic.Anthropic(api_key=key)


_DETECT_TYPE_PROMPT = (
    "You are a contract classification expert. Given the contract text below, identify the "
    "contract type. Choose exactly one from: Employment, SaaS, NDA, Vendor, B2B, Other. "
    "Return a JSON object with a single key 'contract_type'."
)


def ingest_node(state: AgentState) -> AgentState:
    raw_text = state["contract_text"]
    cleaned = clean_contract_text(raw_text)

    message = _get_client().messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=128,
        system=_DETECT_TYPE_PROMPT,
        messages=[{"role": "user", "content": f"CONTRACT TEXT (first 3000 chars):\n{cleaned[:3000]}"}],
    )

    raw_json = message.content[0].text.strip()
    try:
        parsed = json.loads(raw_json)
        contract_type = parsed.get("contract_type", "Other")
    except (json.JSONDecodeError, KeyError):
        contract_type = "Other"

    return {
        **state,
        "contract_text": cleaned,
        "contract_type": contract_type,
        "error": None,
    }
