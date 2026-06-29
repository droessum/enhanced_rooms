# PURPOSE: Orkestrerer pipeline-kjøringen for én jobb.
# Kaller stages i riktig rekkefølge, håndterer feil, rapporterer progress til jobbkø.
# Kjøres av en RQ-worker (ikke av API-serveren direkte).
#
# PSEUDOCODE:
#
# function run_pipeline(job_id, input_paths, options):
#
#   1. Bygg PipelineContext fra job_id og input_paths
#
#   2. For hver stage i [validate, inspect, semantic_map, align, render_masks,
#                         sample_image, decide, apply, report]:
#      a. Logg start + tidspunkt
#      b. Oppdater jobbstatus til "stage: <navn>"
#      c. Kjør stage(context)
#      d. Logg ferdig + varighet
#      e. Hvis stage kaster exception:
#           - context.add_error(str(e))
#           - Bestem om fatal (stopp) eller recoverable (fortsett)
#           - Fatal: oppdater jobb til "failed", returner
#
#   3. Oppdater jobb til "completed"
#   4. Returner context.report
#
# Viktig: stages er uavhengige moduler. Runner vet ikke hva de gjør internt.
# Runner vet bare rekkefølge og hva som er fatalt vs. recoverable.

import logging
import time
from pathlib import Path

from context import PipelineContext
from stages import (
    validate_inputs,
    inspect_gltf,
    semantic_mapper,
    camera_alignment,
    render_masks,
    sample_image,
    material_decision,
    apply_materials,
    generate_report,
)

logger = logging.getLogger(__name__)


def run_pipeline(job_id: str, glb_path: Path, image_path: Path, options: dict) -> dict:
    """Kjør alle stages i sekvens. Returner rapport-dict."""

    ctx = PipelineContext(
        job_id=job_id,
        glb_path=glb_path,
        image_path=image_path,
        options=options,
    )

    stages = [
        ("validate",       validate_inputs.run,    True),   # (navn, funksjon, er_fatal)
        ("inspect_gltf",   inspect_gltf.run,       True),
        ("semantic_map",   semantic_mapper.run,     True),
        ("align",          camera_alignment.run,    False),  # recoverable: fortsett uten
        ("render_masks",   render_masks.run,        False),
        ("sample_image",   sample_image.run,        False),
        ("decide",         material_decision.run,   True),
        ("apply",          apply_materials.run,     True),
        ("report",         generate_report.run,     True),
    ]

    for name, stage_fn, is_fatal in stages:
        start = time.time()
        logger.info(f"[{job_id}] Stage: {name} – start")

        try:
            # PSEUDOCODE: oppdater jobbstatus i Redis/DB her
            stage_fn(ctx)
            ctx.stage_timings[name] = time.time() - start
            logger.info(f"[{job_id}] Stage: {name} – ferdig ({ctx.stage_timings[name]:.1f}s)")

        except Exception as e:
            ctx.stage_timings[name] = time.time() - start
            ctx.add_error(f"Stage {name} feilet: {e}")
            logger.error(f"[{job_id}] Stage: {name} – FEIL: {e}")

            if is_fatal:
                # PSEUDOCODE: oppdater jobb til "failed" i Redis/DB
                return {"status": "failed", "error": str(e), "job_id": job_id}
            else:
                logger.warning(f"[{job_id}] Stage {name} er ikke fatal – fortsetter")

    # PSEUDOCODE: oppdater jobb til "completed" i Redis/DB
    return ctx.report
