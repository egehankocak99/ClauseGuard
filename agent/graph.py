from __future__ import annotations

from typing import Literal

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from agent.state import AgentState
from agent.nodes.ingest import ingest_node
from agent.nodes.extract import extract_node
from agent.nodes.assess_risk import assess_risk_node
from agent.nodes.identify_missing import identify_missing_node
from agent.nodes.recommend import recommend_node
from agent.nodes.generate_report import generate_report_node


def _route_after_risk(state: AgentState) -> Literal["human_checkpoint", "identify_missing"]:
    if state.get("has_critical"):
        return "human_checkpoint"
    return "identify_missing"


def human_checkpoint_node(state: AgentState) -> AgentState:
    from langgraph.errors import GraphInterrupt
    raise GraphInterrupt("CRITICAL risk detected. Awaiting human review before continuing.")


def _route_after_checkpoint(state: AgentState) -> Literal["identify_missing", END]:
    if state.get("human_approved") is False:
        return END
    return "identify_missing"


def build_graph() -> StateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node("ingest", ingest_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("assess_risk", assess_risk_node)
    workflow.add_node("human_checkpoint", human_checkpoint_node)
    workflow.add_node("identify_missing", identify_missing_node)
    workflow.add_node("recommend", recommend_node)
    workflow.add_node("generate_report", generate_report_node)

    workflow.set_entry_point("ingest")
    workflow.add_edge("ingest", "extract")
    workflow.add_edge("extract", "assess_risk")

    workflow.add_conditional_edges(
        "assess_risk",
        _route_after_risk,
        {
            "human_checkpoint": "human_checkpoint",
            "identify_missing": "identify_missing",
        },
    )

    workflow.add_conditional_edges(
        "human_checkpoint",
        _route_after_checkpoint,
        {
            "identify_missing": "identify_missing",
            END: END,
        },
    )

    workflow.add_edge("identify_missing", "recommend")
    workflow.add_edge("recommend", "generate_report")
    workflow.add_edge("generate_report", END)

    return workflow


checkpointer = MemorySaver()
graph = build_graph().compile(checkpointer=checkpointer, interrupt_before=["human_checkpoint"])
