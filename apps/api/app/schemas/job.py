# PURPOSE: Pydantic-modeller for jobb-request og -response.
# Definerer den kontraktsmessige formen på API-dataene (validering + OpenAPI-docs).

from datetime import datetime
from typing import Literal
from pydantic import BaseModel


class JobCreatedResponse(BaseModel):
    job_id: str
    status: Literal["queued"]
    links: dict[str, str]  # {"status": "/v1/...", "report": "/v1/..."}


class JobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "running", "completed", "failed"]
    progress: float = 0.0        # 0.0–1.0
    stage: str | None = None     # navn på nåværende pipeline-stage
    warnings: list[str] = []
    created_at: datetime
    updated_at: datetime
