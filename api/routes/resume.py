from __future__ import annotations

from fastapi import APIRouter, HTTPException

from agent.graph import graph
from api.models import ResumeRequest, ResumeResponse

router = APIRouter()


@router.post("/resume", response_model=ResumeResponse)
async def resume_analysis(body: ResumeRequest) -> ResumeResponse:
    config = {"configurable": {"thread_id": body.thread_id}}

    current_state = graph.get_state(config)
    if not current_state:
        raise HTTPException(status_code=404, detail="Thread not found.")

    if not current_state.next:
        raise HTTPException(status_code=400, detail="This analysis has already completed.")

    graph.update_state(
        config,
        {
            "human_approved": body.approved,
            "human_notes": body.notes or "",
        },
        as_node="human_checkpoint",
    )

    try:
        result = graph.invoke(None, config=config)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(exc)}")

    if not body.approved:
        return ResumeResponse(
            status="rejected",
            thread_id=body.thread_id,
            message="Analysis was rejected by the reviewer. No report generated.",
        )

    return ResumeResponse(
        status="completed",
        thread_id=body.thread_id,
        report=result.get("report"),
    )
