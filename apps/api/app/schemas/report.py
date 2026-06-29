# PURPOSE: Pydantic-modell for pipeline-rapporten (report.json).
# Definerer hva API-et returnerer på GET /jobs/{id}/report.

from pydantic import BaseModel


class MaterialChange(BaseModel):
    node_name: str
    semantic_class: str
    strategy: str
    preset_name: str | None
    observed_color: str | None       # hex, f.eks. "#6d6d6a"
    change_score: float
    evidence: list[str] = []


class CameraAlignmentInfo(BaseModel):
    method: str                      # "manual", "solvepnp", "initial_estimate", "none"
    confidence: float
    reprojection_error_px: float | None = None


class Report(BaseModel):
    job_id: str
    input: dict
    semantic_mapping: dict
    camera_alignment: CameraAlignmentInfo
    changes: list[MaterialChange]
    warnings: list[str]
    performance: dict
