# PURPOSE: Pydantic-modell for brukervalgte pipeline-parametere (options.json).
# Sendes med i POST /jobs som JSON-streng i form-data.

from typing import Literal
from pydantic import BaseModel


class PrivacyOptions(BaseModel):
    blur_people: bool = True
    delete_input_image_after_hours: int = 24
    allow_external_model_calls: bool = False


class CameraOptions(BaseModel):
    intrinsics_known: bool = False
    fov_degrees: float | None = None
    pose: dict | None = None               # manuelt lagret pose fra alignment-UI


class EnhancementOptions(BaseModel):
    pipeline: Literal["conservative", "balanced", "experimental"] = "balanced"
    quality: Literal["fast", "medium", "high"] = "medium"
    use_cache: bool = True
    allow_projection: bool = False         # decal/projeksjon aktivert?
    manual_asset_mapping: dict[str, str] = {}  # node_name -> semantic_class (override)
    privacy: PrivacyOptions = PrivacyOptions()
    camera: CameraOptions = CameraOptions()
