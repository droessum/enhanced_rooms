# PURPOSE: Stage 3 – Klassifiser GLB-noder til semantiske klasser (floor, wall, chair, osv.).
# Bruker en kombinasjon av navneregler, geometriregler og repetisjonsmønstre.
# Manuel override fra semantic_overrides.json har høyest prioritet.
#
# Dette er en av de viktigste stagene – riktig klassifisering er forutsetning for alt annet.
#
# PSEUDOCODE:
#
# SEMANTIC_CLASSES = [
#   "wall", "floor", "ceiling", "table_top", "table_leg",
#   "chair", "screen", "door", "window", "glass",
#   "plant", "light", "control_panel", "unknown"
# ]
#
# function run(context):
#
#   1. For hver node i context.scene_graph["nodes"]:
#
#      a. Sjekk manual override:
#         if node.name in context.semantic_overrides["nodes"]:
#           class = override, confidence = 1.0, done
#
#      b. Beregn score for hver semantic class:
#         name_score     = name_match_score(node.name, node.material.name, class)
#         geometry_score = geometry_match_score(node.bbox, room_bbox, class)
#         position_score = position_match_score(node.bbox.center, room_bbox, class)
#         repetition_score = repetition_match_score(node.repeated_group_id, class)
#
#         total = weighted_sum(name_score, geometry_score, position_score, repetition_score)
#
#      c. Velg klassen med høyest score
#      d. Lagre {class, confidence, evidence: [begrunnelser]}
#
#   2. Lagre semantic_map i context
#   3. Logg coverage (% av noder med confidence > 0.5)
#
# --- Navneregler ---
# name_synonyms = {
#   "wall":       ["wall", "backwall", "leftwall", "rightwall", "wand", "vegg", "mur"],
#   "floor":      ["floor", "carpet", "carpet1", "vloer", "gulv", "floor_"],
#   "screen":     ["screen", "videowall", "display", "monitor", "led_panel"],
#   "glass":      ["glass", "dark glass", "glazing", "glas"],
#   "door":       ["door", "deur", "dor"],
#   "table_top":  ["table", "desk", "tabletop", "tafel", "bord"],
#   "table_leg":  ["table-leg", "leg", "onderstel", "understell", "poot"],
#   "plant":      ["plant", "planter"],
#   "light":      ["led", "schedulerlight", "light", "lamp"],
#   "chair":      ["chair", "seat", "stoel", "stol"],
#   "ceiling":    ["ceiling", "plafond", "tak"],
#   "control_panel": ["scheduler", "panel", "touch", "control"],
# }
#
# --- Geometriregler ---
# floor:     stor horisontal flate, lavest i rommet, normal peker opp
# wall:      stor vertikal flate, nær romkant, tynn
# ceiling:   horisontal flate, høyest i rommet
# table_top: horisontal flate, høyde 0.65–0.90m, sentralt plassert
# table_leg: smal vertikal geometri, under table_top-høyde
# chair:     liten bounding box, høyde 0.4–1.2m, rundt bord, repeated_group >= 3
# screen:    vertikal rektangulær flate, på vegg, aspect_ratio ~16:9

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

NAME_SYNONYMS: dict[str, list[str]] = {
    "wall":          ["wall", "backwall", "leftwall", "rightwall", "wand", "vegg"],
    "floor":         ["floor", "carpet", "vloer", "gulv"],
    "ceiling":       ["ceiling", "plafond", "tak"],
    "screen":        ["screen", "videowall", "display", "monitor"],
    "glass":         ["glass", "dark glass", "glas"],
    "door":          ["door", "deur"],
    "table_top":     ["table", "desk", "tabletop", "tafel", "bord"],
    "table_leg":     ["table-leg", "leg", "onderstel", "understell"],
    "chair":         ["chair", "seat", "stoel", "stol"],
    "plant":         ["plant", "planter"],
    "light":         ["led", "schedulerlight", "light", "lamp"],
    "control_panel": ["scheduler", "panel", "touch"],
}


@dataclass
class SemanticResult:
    node_name: str
    semantic_class: str
    confidence: float
    evidence: list[str]


def run(ctx) -> None:
    """Klassifiser alle noder i scene_graph til semantiske klasser."""

    room_bbox = ctx.scene_graph.get("room_bbox", {})
    results: dict[str, SemanticResult] = {}

    for node in ctx.scene_graph.get("nodes", []):
        result = _classify_node(node, room_bbox, ctx.semantic_overrides)
        results[node["name"]] = result

    ctx.semantic_map = results

    known = sum(1 for r in results.values() if r.confidence >= 0.5)
    logger.info(
        f"[{ctx.job_id}] Semantic mapping: "
        f"{known}/{len(results)} noder med confidence >= 0.5"
    )


def _classify_node(node: dict, room_bbox: dict, overrides: dict) -> SemanticResult:
    # PSEUDOCODE:
    # 1. Sjekk override:
    #    if node["name"] in overrides.get("nodes", {}):
    #      return SemanticResult(class=overrides[name], confidence=1.0, evidence=["manual"])
    #
    # 2. Beregn score per class:
    #    scores = {}
    #    for cls in SEMANTIC_CLASSES:
    #      scores[cls] = (
    #        0.35 * name_score(node, cls) +
    #        0.30 * geometry_score(node, room_bbox, cls) +
    #        0.20 * position_score(node, room_bbox, cls) +
    #        0.15 * repetition_score(node, cls)
    #      )
    #
    # 3. best_class = max(scores, key=scores.get)
    # 4. Returner SemanticResult med evidence fra hvilke regler som slo ut
    return SemanticResult(node["name"], "unknown", 0.0, [])


def _name_score(node: dict, target_class: str) -> float:
    # PSEUDOCODE:
    # name = (node["name"] + " " + node.get("material_name", "")).lower()
    # for synonym in NAME_SYNONYMS.get(target_class, []):
    #   if synonym in name: return 1.0
    # return 0.0
    return 0.0


def _geometry_score(node: dict, room_bbox: dict, target_class: str) -> float:
    # PSEUDOCODE:
    # bbox = node["bbox"]
    # width = bbox["max"][0] - bbox["min"][0]
    # depth = bbox["max"][2] - bbox["min"][2]
    # height = bbox["max"][1] - bbox["min"][1]
    #
    # if target_class == "floor":
    #   if width > room_width * 0.6 and depth > room_depth * 0.6 and height < 0.15:
    #     return 1.0
    # if target_class == "wall":
    #   is_vertical = height > 1.5 and (width < 0.3 or depth < 0.3)
    #   if is_vertical: return 0.8
    # ... osv for hver klasse
    return 0.0
