from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.analyze import router as analyze_router
from api.routes.resume import router as resume_router
from api.routes.health import router as health_router

load_dotenv()

app = FastAPI(
    title="ClauseGuard",
    description="LLM-powered contract risk analysis agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze_router)
app.include_router(resume_router)
app.include_router(health_router)
