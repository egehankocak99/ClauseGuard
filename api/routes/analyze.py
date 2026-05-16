from __future__ import annotations

import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from agent.graph import graph
from api.models import AnalyzeResponse
from ingestion.pdf_parser import extract_text_from_bytes
from ingestion.preprocessor import clean_contract_text

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_contract(file: UploadFile = File(...)) -> AnalyzeResponse:
    filename = file.filename or ""
    content = await file.read()

    if filename.lower().endswith(".pdf"):
        try:
            parsed = extract_text_from_bytes(content, filename)
            contract_text = parsed["text"]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
    elif filename.lower().endswith(".txt"):
        try:
            contract_text = content.decode("utf-8")
        except UnicodeDecodeError:
            contract_text = content.decode("latin-1")
    else:
        raise HTTPException(status_code=415, detail="Only PDF and .txt files are supported.")

    contract_text = clean_contract_text(contract_text)
    if not contract_text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in the uploaded file.")

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "contract_text": contract_text,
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

    try:
        result = graph.invoke(initial_state, config=config)
    except Exception as exc:
        error_msg = str(exc)
        current_state = graph.get_state(config)
        if current_state and current_state.next and "human_checkpoint" in current_state.next:
            state_values = current_state.values
            return AnalyzeResponse(
                status="awaiting_review",
                thread_id=thread_id,
                partial_state={
                    "contract_type": state_values.get("contract_type"),
                    "overall_risk_score": state_values.get("overall_risk_score"),
                    "has_critical": state_values.get("has_critical"),
                    "risk_assessments": state_values.get("risk_assessments", []),
                    "clauses_found": len(state_values.get("clauses", [])),
                },
                message="CRITICAL risk clauses detected. Human review required before proceeding.",
            )
        raise HTTPException(status_code=500, detail=f"Agent error: {error_msg}")

    current_state = graph.get_state(config)
    if current_state and current_state.next and "human_checkpoint" in current_state.next:
        state_values = current_state.values
        return AnalyzeResponse(
            status="awaiting_review",
            thread_id=thread_id,
            partial_state={
                "contract_type": state_values.get("contract_type"),
                "overall_risk_score": state_values.get("overall_risk_score"),
                "has_critical": state_values.get("has_critical"),
                "risk_assessments": state_values.get("risk_assessments", []),
                "clauses_found": len(state_values.get("clauses", [])),
            },
            message="CRITICAL risk clauses detected. Human review required before proceeding.",
        )

    return AnalyzeResponse(
        status="completed",
        thread_id=thread_id,
        report=result.get("report"),
    )
