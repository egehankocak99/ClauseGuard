from __future__ import annotations

import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.graph import build_graph
from agent.state import AgentState


def test_graph_builds_without_error():
    workflow = build_graph()
    assert workflow is not None


def test_graph_compiles():
    from langgraph.checkpoint.memory import MemorySaver
    workflow = build_graph()
    compiled = workflow.compile(checkpointer=MemorySaver())
    assert compiled is not None


def test_graph_has_expected_nodes():
    workflow = build_graph()
    compiled = workflow.compile(checkpointer=MemorySaver())
    graph_repr = str(compiled.get_graph())
    expected_nodes = ["ingest", "extract", "assess_risk", "identify_missing", "recommend", "generate_report"]
    for node in expected_nodes:
        assert node in graph_repr, f"Expected node '{node}' not found in graph"


def test_initial_state_shape():
    state: AgentState = {
        "contract_text": "Sample contract text.",
        "contract_type": "",
        "clauses": [],
        "risk_assessments": [],
        "overall_risk_score": 0,
        "has_critical": False,
        "missing_clauses": [],
        "recommendations": [],
        "report": None,
        "human_approved": False,
        "human_notes": None,
        "error": None,
    }
    assert state["contract_text"] == "Sample contract text."
    assert state["clauses"] == []
    assert state["human_approved"] is False
