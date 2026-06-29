# PURPOSE: Stage 5 – Render semantiske ID-masker fra GLB sett fra kameraets vinkel.
# Dette er det viktigste trikset i pipelinen: i stedet for å segmentere bildet,
# renderer vi GLB med unik farge per node/semantic_class, og bruker det som maske
# for å vite hvilke piksler i det ekte bildet som tilsvarer hvilke 3D-assets.
#
# Kaller Three.js/Node.js script for selve renderingen (headless Puppeteer/offscreen canvas).
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Sjekk at kamera-alignment er tilstrekkelig:
#      if ctx.alignment_confidence < 0.30:
#        ctx.add_warning("For lav alignment – masker ikke generert")
#        return
#
#   2. Kall Node.js render-script med camera_pose og semantic_map:
#      result = subprocess.run([
#        "node", RENDER_SCRIPT,
#        "--glb",       str(ctx.glb_path),
#        "--camera",    json.dumps(ctx.camera_pose),
#        "--semantic",  json.dumps(semantic_map_for_render),
#        "--width",     str(image_width),
#        "--height",    str(image_height),
#        "--output",    str(masks_dir),
#      ])
#
#      Script produserer:
#        node_id_mask.png     – pikselverdi = node-indeks (0-255 eller 16-bit)
#        semantic_id_mask.png – pikselverdi = semantic class-indeks
#        depth_map.exr        – lineær dybde per piksel (valgfri)
#
#   3. Les inn masker:
#      ctx.node_id_mask     = np.array fra PIL.Image.open("node_id_mask.png")
#      ctx.semantic_id_mask = np.array fra PIL.Image.open("semantic_id_mask.png")
#
#   4. Valider masker:
#      - Sjekk at viktige klasser er synlige (floor, wall)
#      - Sjekk at masker ikke er helt svarte (alignment-feil)
#      - Logg prosentandel synlige piksler per semantic class
#
# --- Node.js render-script pseudokode (render_masks.js) ---
#
# const scene = await loadGLTF(glbPath)
# const camera = buildCameraFromPose(cameraPose)  // bruker view_matrix og projection_matrix
#
# # Pass 1: node-ID-maske
# for (node of scene.nodes):
#   node.material = new MeshBasicMaterial({ color: encodeIdAsRGB(node.index) })
# renderer.render(scene, camera)
# const nodeIdPixels = readPixels(renderer)  // Uint8Array, RGBA
# saveAsPNG(nodeIdPixels, "node_id_mask.png")
#
# # Pass 2: semantic-ID-maske
# for (node of scene.nodes):
#   node.material = new MeshBasicMaterial({ color: SEMANTIC_COLORS[semanticMap[node.name]] })
# renderer.render(scene, camera)
# saveAsPNG(readPixels(renderer), "semantic_id_mask.png")
#
# # Pass 3 (valgfri): dybdekart
# renderer.depthTexture = new DepthTexture()
# renderer.render(scene, camera)
# saveDepthMap(renderer.depthTexture, "depth_map.png")

import json
import logging
import subprocess
from pathlib import Path

import numpy as np

logger = logging.getLogger(__name__)

SEMANTIC_CLASS_IDS = {
    "wall": 1, "floor": 2, "ceiling": 3, "table_top": 4, "table_leg": 5,
    "chair": 6, "screen": 7, "door": 8, "window": 9, "glass": 10,
    "plant": 11, "light": 12, "control_panel": 13, "unknown": 0,
}


def run(ctx) -> None:
    """Renderer semantiske masker via Node.js. Lagres i ctx.node_id_mask og ctx.semantic_id_mask."""

    if ctx.alignment_confidence < 0.30:
        ctx.add_warning("Alignment for lav – masker ikke generert, bruker kun preset-materialer")
        return

    masks_dir = Path(f"jobs/{ctx.job_id}/masks")
    masks_dir.mkdir(parents=True, exist_ok=True)

    _call_render_script(ctx, masks_dir)
    _load_masks(ctx, masks_dir)
    _validate_masks(ctx)


def _call_render_script(ctx, masks_dir: Path) -> None:
    # PSEUDOCODE:
    # semantic_map_for_render = {
    #   node_name: SEMANTIC_CLASS_IDS[result.semantic_class]
    #   for node_name, result in ctx.semantic_map.items()
    # }
    # subprocess.run(["node", RENDER_SCRIPT_PATH,
    #   "--glb", str(ctx.glb_path),
    #   "--camera", json.dumps(ctx.camera_pose),
    #   "--semantic", json.dumps(semantic_map_for_render),
    #   "--output", str(masks_dir)
    # ], check=True)
    pass


def _load_masks(ctx, masks_dir: Path) -> None:
    # PSEUDOCODE:
    # from PIL import Image
    # ctx.node_id_mask     = np.array(Image.open(masks_dir / "node_id_mask.png"))
    # ctx.semantic_id_mask = np.array(Image.open(masks_dir / "semantic_id_mask.png"))
    pass


def _validate_masks(ctx) -> None:
    # PSEUDOCODE:
    # for cls_name, cls_id in SEMANTIC_CLASS_IDS.items():
    #   pixel_count = np.sum(ctx.semantic_id_mask == cls_id)
    #   pct = pixel_count / ctx.semantic_id_mask.size
    #   if pct < 0.001 and cls_name in ["floor", "wall"]:
    #     ctx.add_warning(f"Liten synlig flate for {cls_name}: {pct:.1%}")
    pass
