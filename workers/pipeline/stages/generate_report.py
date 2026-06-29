# PURPOSE: Stage 9 – Generer rapport (report.json) og preview-renders.
# Rapporten dokumenterer hva som ble endret, med hvilken confidence og hvilke advarsler.
# Preview-renders er PNG-bilder av original og enhanced GLB fra samme vinkel som kameraet.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Bygg rapport fra ctx:
#      report = {
#        "job_id": ctx.job_id,
#        "input": {
#          "model_file": ctx.glb_path.name,
#          "image_file": ctx.image_path.name,
#          "intrinsics_available": bool(ctx.intrinsics),
#        },
#        "semantic_mapping": {
#          "coverage": antall med conf >= 0.5 / totalt,
#          "unknown_nodes": [n for n, r in ctx.semantic_map.items() if r.class == "unknown"],
#          "manual_overrides_used": bool(ctx.semantic_overrides),
#        },
#        "camera_alignment": {
#          "method":    ctx.camera_pose.get("method", "none"),
#          "confidence": ctx.alignment_confidence,
#        },
#        "changes": [
#          {
#            "node_name":      decision.node_name,
#            "semantic_class": decision.semantic_class,
#            "strategy":       decision.strategy,
#            "preset_name":    decision.preset_name,
#            "observed_color": decision.observed_color_hex,
#            "change_score":   decision.change_score,
#          }
#          for decision in ctx.decisions if decision.strategy != "keep_original"
#        ],
#        "warnings": ctx.warnings,
#        "performance": {
#          "stage_timings_sec": ctx.stage_timings,
#          "output_size_mb": get_file_size_mb(ctx.output_glb_path),
#        }
#      }
#
#   2. Render before-preview:
#      Kall Node render-script med original GLB og camera_pose
#      Lagre som original_preview.png
#
#   3. Render after-preview:
#      Kall Node render-script med enhanced GLB og camera_pose
#      Lagre som enhanced_preview.png
#
#   4. Lagre report.json til jobs/{job_id}/report.json
#   5. Sett ctx.report = report

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def run(ctx) -> None:
    """Generer rapport og preview-renders. Lagrer report.json."""

    report = _build_report(ctx)
    _render_previews(ctx)

    report_path = Path(f"jobs/{ctx.job_id}/report.json")
    report_path.write_text(json.dumps(report, indent=2))

    ctx.report = report
    logger.info(f"[{ctx.job_id}] Rapport skrevet: {len(report['changes'])} endringer")


def _build_report(ctx) -> dict:
    # PSEUDOCODE: se pseudocode over
    changed_decisions = [d for d in ctx.decisions if d.strategy != "keep_original"]
    return {
        "job_id": ctx.job_id,
        "input": {
            "model_file": ctx.glb_path.name,
            "image_file": ctx.image_path.name,
            "intrinsics_available": bool(ctx.intrinsics),
        },
        "semantic_mapping": {
            "coverage": 0.0,        # PSEUDOCODE: beregn fra ctx.semantic_map
            "unknown_nodes": [],    # PSEUDOCODE: filtrer fra ctx.semantic_map
            "manual_overrides_used": bool(ctx.semantic_overrides),
        },
        "camera_alignment": {
            "method": ctx.camera_pose.get("method", "none"),
            "confidence": ctx.alignment_confidence,
        },
        "changes": [
            {
                "node_name":      d.node_name,
                "semantic_class": d.semantic_class,
                "strategy":       d.strategy,
                "preset_name":    d.preset_name,
                "observed_color": d.observed_color_hex,
                "change_score":   round(d.change_score, 3),
            }
            for d in changed_decisions
        ],
        "warnings": ctx.warnings,
        "performance": {
            "stage_timings_sec": ctx.stage_timings,
            "output_size_mb": _file_size_mb(ctx.output_glb_path),
        },
    }


def _render_previews(ctx) -> None:
    # PSEUDOCODE:
    # if not ctx.camera_pose: return
    # Kall Node render-script med original GLB -> original_preview.png
    # Kall Node render-script med enhanced GLB -> enhanced_preview.png
    pass


def _file_size_mb(path: Path | None) -> float:
    if path and path.exists():
        return round(path.stat().st_size / 1e6, 2)
    return 0.0
