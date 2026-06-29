# PURPOSE: Delt datastruktur (PipelineContext) som flyter gjennom alle pipeline-stages.
# Alle stages leser fra og skriver til dette objektet.
# Fungerer som "state" for én enkelt jobb-kjøring.
#
# PSEUDOCODE:
#
# class PipelineContext:
#   Felter som fylles inn underveis i pipelinen:
#
#   -- Input (settes av runner.py før stages starter) --
#   job_id: str
#   glb_path: Path                  # sti til input GLB-fil
#   image_path: Path                # sti til kamerabilde
#   intrinsics: CameraIntrinsics    # kameramatrise og distorsjon
#   options: EnhancementOptions     # brukervalg (pipeline-modus, kvalitet, osv.)
#
#   -- Satt av inspect_gltf-stage --
#   scene_graph: SceneGraph         # noder, meshes, materialer, bounding boxes
#
#   -- Satt av semantic_mapper-stage --
#   semantic_map: dict[str, SemanticClass]  # node_name -> {class, confidence, evidence}
#
#   -- Satt av camera_alignment-stage --
#   camera_pose: CameraExtrinsics   # posisjon og rotasjon i rommet
#   alignment_confidence: float
#
#   -- Satt av render_masks-stage --
#   node_id_mask: np.ndarray        # pikselmaske: piksel -> node_id
#   semantic_id_mask: np.ndarray    # pikselmaske: piksel -> semantic_class
#   depth_map: np.ndarray           # optional
#
#   -- Satt av sample_image-stage --
#   color_samples: dict[str, ColorSample]  # semantic_class -> {median_color, confidence}
#
#   -- Satt av material_decision-stage --
#   decisions: list[MaterialDecision]  # hvilken strategi per node/material
#
#   -- Satt av apply_materials-stage --
#   output_glb_path: Path           # sti til enhanced.glb
#
#   -- Satt av generate_report-stage --
#   report: Report
#
#   -- Logging og feil --
#   warnings: list[str]
#   errors: list[str]
#   stage_timings: dict[str, float]  # stage_name -> sekunder

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class PipelineContext:
    """Felles state for én pipeline-kjøring. Alle stages leser/skriver hit."""

    # -- Påkrevd input --
    job_id: str
    glb_path: Path
    image_path: Path

    # -- Valgfri input --
    intrinsics: dict = field(default_factory=dict)
    options: dict = field(default_factory=dict)
    semantic_overrides: dict = field(default_factory=dict)

    # -- Fylles inn av stages --
    scene_graph: dict = field(default_factory=dict)
    semantic_map: dict = field(default_factory=dict)
    camera_pose: dict = field(default_factory=dict)
    alignment_confidence: float = 0.0
    node_id_mask: Any = None   # np.ndarray etter render_masks
    semantic_id_mask: Any = None
    color_samples: dict = field(default_factory=dict)
    decisions: list = field(default_factory=list)
    output_glb_path: Path | None = None
    report: dict = field(default_factory=dict)

    # -- Diagnostikk --
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    stage_timings: dict[str, float] = field(default_factory=dict)

    def add_warning(self, msg: str) -> None:
        # PSEUDOCODE: Logg til liste og til Python logger
        pass

    def add_error(self, msg: str) -> None:
        # PSEUDOCODE: Logg til liste, marker jobb som feilet
        pass
