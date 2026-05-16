from __future__ import annotations

from pydantic import BaseModel
from typing import Optional, Any


class AnalyzeResponse(BaseModel):
    status: str
    thread_id: str
    report: Optional[Any] = None
    partial_state: Optional[Any] = None
    message: Optional[str] = None


class ResumeRequest(BaseModel):
    thread_id: str
    approved: bool
    notes: Optional[str] = None


class ResumeResponse(BaseModel):
    status: str
    thread_id: str
    report: Optional[Any] = None
    message: Optional[str] = None
