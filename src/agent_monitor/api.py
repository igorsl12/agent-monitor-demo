from __future__ import annotations

import os

from fastapi import FastAPI
from pydantic import BaseModel, HttpUrl

from .db import Opportunity, OpportunityStore
from .proposals import generate_proposal

app = FastAPI(title="Agent Monitor Demo", version="0.1.0")
store = OpportunityStore(os.getenv("DATABASE_PATH", "data/agent_monitor.db"))


class OpportunityIn(BaseModel):
    title: str
    url: HttpUrl
    description: str = ""


class ProposalIn(BaseModel):
    title: str
    url: HttpUrl
    description: str = ""
    profile_summary: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/opportunities")
def create_opportunity(payload: OpportunityIn) -> dict[str, bool]:
    created = store.add(
        Opportunity(
            title=payload.title,
            url=str(payload.url),
            description=payload.description,
        )
    )
    return {"created": created, "duplicate": not created}


@app.get("/opportunities")
def list_opportunities() -> list[dict[str, object]]:
    return store.list()


@app.post("/proposals/draft")
def draft_proposal(payload: ProposalIn) -> dict[str, str]:
    opportunity = Opportunity(
        title=payload.title,
        url=str(payload.url),
        description=payload.description,
    )
    return {
        "draft": generate_proposal(opportunity, payload.profile_summary),
        "warning": "Revise manualmente antes de enviar.",
    }
