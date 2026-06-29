# PURPOSE: Stage 7 – Bestem strategi per GLB-node/materiale basert på semantic class,
# fargesample og confidence. Produserer en liste av MaterialDecision-objekter
# som forteller apply_materials nøyaktig hva den skal gjøre.
#
# Strategies (i prioritert rekkefølge):
#   keep_original       – ikke gjør noe (lav confidence)
#   adjust_base_color   – endre bare baseColorFactor (ingen tekstur)
#   apply_preset        – bruk PBR-preset fra material_library
#   tint_library_texture – bruk bibliotekstekstur tinted mot observert farge
#   decal_projection    – projiser bilde som decal på plan flate (høy conf, stretch goal)
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Last material presets fra assets/material_library/manifest.json
#
#   2. For hver node (gruppert per semantic class):
#
#      a. Hent:
#         semantic_conf  = ctx.semantic_map[node].confidence
#         color_sample   = ctx.color_samples.get(semantic_class)
#         alignment_conf = ctx.alignment_confidence
#
#      b. Beregn change_score:
#         change_score = (
#           0.30 * semantic_conf +
#           0.25 * alignment_conf +
#           0.20 * color_sample.confidence (eller 0 hvis ingen sample) +
#           0.15 * color_consistency_score +
#           0.10 * geometry_confidence
#         )
#
#      c. Velg strategi basert på score:
#         < 0.40:        keep_original
#         0.40–0.60:     adjust_base_color  (kun baseColorFactor fra sample)
#         0.60–0.75:     apply_preset        (closest preset til observert farge)
#         0.75–0.88:     tint_library_texture
#         > 0.88 + plan: decal_projection    (kun hvis plan flate og ctx.options["allow_projection"])
#
#      d. Finn beste preset (for apply_preset og tint_library_texture):
#         best_preset = argmin over presets av:
#           delta_E(observed_color_lab, preset.reference_color_lab)  # CIE ΔE76 eller ΔE2000
#
#      e. Sjekk material-deling:
#         shared_with = ctx.scene_graph.materials[material_index].used_by_nodes
#         if len(shared_with) > 1:
#           decision.must_clone_material = True   # viktig! se apply_materials
#
#      f. Lagre MaterialDecision:
#         {
#           "node_name": ...,
#           "semantic_class": ...,
#           "strategy": ...,
#           "preset_name": ...,         # hvis apply_preset/tint
#           "observed_color": ...,      # hex
#           "tint_factor": ...,         # RGB 0–1, for tinting
#           "change_score": ...,
#           "must_clone_material": ...,
#           "evidence": [...]
#         }
#
#   3. ctx.decisions = liste av alle decisions

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

STRATEGY_THRESHOLDS = {
    "keep_original":        (0.00, 0.40),
    "adjust_base_color":    (0.40, 0.60),
    "apply_preset":         (0.60, 0.75),
    "tint_library_texture": (0.75, 0.88),
    "decal_projection":     (0.88, 1.00),
}


@dataclass
class MaterialDecision:
    node_name: str
    semantic_class: str
    strategy: str
    change_score: float
    preset_name: str | None = None
    observed_color_hex: str | None = None
    tint_factor: list[float] = field(default_factory=lambda: [1.0, 1.0, 1.0])
    must_clone_material: bool = False
    evidence: list[str] = field(default_factory=list)


def run(ctx) -> None:
    """Bestem materialstrategi for hver node. Lagrer i ctx.decisions."""

    presets = _load_presets()
    decisions = []

    for node_name, semantic_result in ctx.semantic_map.items():
        decision = _decide_for_node(node_name, semantic_result, ctx, presets)
        decisions.append(decision)

    ctx.decisions = decisions
    changed = sum(1 for d in decisions if d.strategy != "keep_original")
    logger.info(f"[{ctx.job_id}] Beslutninger: {changed} endres, {len(decisions)-changed} beholdes")


def _decide_for_node(node_name: str, semantic_result, ctx, presets: list) -> MaterialDecision:
    # PSEUDOCODE:
    # color_sample = ctx.color_samples.get(semantic_result.semantic_class)
    # change_score = _compute_change_score(semantic_result.confidence, ctx.alignment_confidence, color_sample)
    # strategy     = _score_to_strategy(change_score, semantic_result.semantic_class, ctx.options)
    # preset       = _find_best_preset(presets, semantic_result.semantic_class, color_sample)
    # shared_nodes = _get_shared_material_nodes(node_name, ctx.scene_graph)
    # must_clone   = len(shared_nodes) > 1
    # return MaterialDecision(node_name, ..., strategy, change_score, preset, must_clone=must_clone)
    return MaterialDecision(node_name, "unknown", "keep_original", 0.0)


def _compute_change_score(semantic_conf: float, alignment_conf: float, color_sample) -> float:
    # PSEUDOCODE:
    # color_conf = color_sample.confidence if color_sample else 0.0
    # return 0.30 * semantic_conf + 0.25 * alignment_conf + 0.20 * color_conf + 0.15 + 0.10
    return 0.0


def _find_best_preset(presets: list, semantic_class: str, color_sample) -> str | None:
    # PSEUDOCODE:
    # candidates = [p for p in presets if semantic_class in p["applicable_classes"]]
    # if not color_sample: return candidates[0]["name"] if candidates else None
    # observed_lab = hex_to_lab(color_sample.dominant_color_hex)
    # best = min(candidates, key=lambda p: delta_e(observed_lab, p["reference_color_lab"]))
    # return best["name"]
    return None


def _load_presets() -> list:
    manifest_path = Path("assets/material_library/manifest.json")
    if manifest_path.exists():
        return json.loads(manifest_path.read_text())["presets"]
    return []
