# PURPOSE: Stage 2 – Parse GLB-scenegraf og ekstraher strukturert informasjon.
# Kaller Node.js inspect.ts via subprocess for selve parsing (glTF-Transform er bedre enn pygltflib her).
# Output lagres i context.scene_graph og brukes av semantic_mapper.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Kall Node.js inspect-script:
#      result = subprocess.run(
#        ['node', GLTF_TOOLS_PATH, 'inspect', '--input', context.glb_path, '--json'],
#        capture_output=True
#      )
#
#   2. Parse JSON-output til Python-struktur:
#      scene_graph = {
#        "nodes": [
#          {
#            "name": "backwall",
#            "mesh_index": 3,
#            "material_indices": [7],
#            "children": [],
#            "bbox": {"min": [x,y,z], "max": [x,y,z], "center": [x,y,z]},
#            "world_transform": [[4x4 matrise]],
#            "is_skinned": false,
#            "triangle_count": 2340
#          }, ...
#        ],
#        "materials": [
#          {
#            "index": 7,
#            "name": "Material.001",
#            "base_color_factor": [r,g,b,a],
#            "roughness_factor": 0.8,
#            "metallic_factor": 0.0,
#            "has_base_color_texture": false,
#            "used_by_nodes": ["backwall", "leftwall"]  # viktig! delte materialer
#          }, ...
#        ],
#        "room_bbox": {"min": [...], "max": [...], "dimensions": [w, d, h]},
#        "total_triangles": 84231,
#        "total_textures": 12
#      }
#
#   3. Legg til repetition-analyse:
#      - Finn noder med identisk mesh-geometri (potensielle stoler)
#      - Grupper noder med like bounding box-størrelser
#      - Marker "repeated_group_id" for noder som trolig er samme type objekt
#
#   4. Lagre i context.scene_graph
#
# OBS: Merk deg hvilke noder som deler materialer (used_by_nodes).
# Disse materialene MÅ klones før vi endrer dem (se apply_materials).

import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def run(ctx) -> None:
    """Parser GLB via Node.js glTF-Transform og lagrer scene_graph i context."""

    raw = _call_node_inspect(ctx.glb_path)
    scene_graph = json.loads(raw)
    scene_graph = _enrich_with_repetition_groups(scene_graph)

    ctx.scene_graph = scene_graph
    logger.info(
        f"[{ctx.job_id}] GLB inspeksjon: "
        f"{len(scene_graph['nodes'])} noder, "
        f"{len(scene_graph['materials'])} materialer"
    )


def _call_node_inspect(glb_path: Path) -> str:
    # PSEUDOCODE:
    # gltf_tools = Path(os.environ["GLTF_TOOLS_PATH"])
    # result = subprocess.run(
    #   ["node", str(gltf_tools), "inspect", "--input", str(glb_path)],
    #   capture_output=True, text=True, check=True
    # )
    # return result.stdout
    return "{}"  # placeholder


def _enrich_with_repetition_groups(scene_graph: dict) -> dict:
    # PSEUDOCODE:
    # nodes = scene_graph["nodes"]
    # Grupper noder etter omtrent lik bbox-størrelse:
    #   for node_a, node_b in combinations(nodes, 2):
    #     if bbox_similar(node_a.bbox, node_b.bbox, tolerance=0.05):
    #       assign same repeated_group_id
    # Nodes med repeated_group_id >= 4 er sannsynligvis stoler
    return scene_graph
