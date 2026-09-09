from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .orchestrator import CouncilOrchestrator

app = FastAPI(title="Project Om Research Council", version="0.1.0")
orchestrator = CouncilOrchestrator(".")


class ResearchRequest(BaseModel):
    question: str = Field(min_length=3, max_length=10000)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", **orchestrator.status()}


@app.get("/council/status")
def council_status() -> dict:
    return orchestrator.status()


@app.post("/council/plan")
def council_plan(request: ResearchRequest) -> dict:
    return orchestrator.plan(request.question)
