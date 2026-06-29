# PURPOSE: Stage 8 – Skriv de besluttede materialendringene til GLB-filen.
# Kaller Node.js apply_materials.ts via subprocess (glTF-Transform er beste verktøy for dette).
# Håndterer material-kloning for å unngå at delte materialer påvirker feil noder.
#
# VIKTIG FALLGRUVE: Delte materialer
#   Hvis "Material.001" brukes av både vegg og bord, og vi endrer den til veggfarge,
#   vil bordet også bli veggfarget. Klon materialet FØR endring!
#   glTF-Transform har innebygd funksjon for dette.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Bygg en patch-liste fra ctx.decisions:
#      patches = []
#      for decision in ctx.decisions:
#        if decision.strategy == "keep_original": continue
#
#        patch = {
#          "node_name":         decision.node_name,
#          "must_clone":        decision.must_clone_material,
#          "strategy":          decision.strategy,
#          "base_color_factor": compute_base_color(decision),  # [r,g,b,a] 0-1
#          "roughness_factor":  preset.roughness_factor,
#          "metallic_factor":   preset.metallic_factor,
#          "texture_path":      preset.texture_path (hvis tint_library_texture),
#          "emissive_factor":   preset.emissive_factor (for lys-noder),
#        }
#        patches.append(patch)
#
#   2. Skriv patches til JSON-fil (midlertidig):
#      patch_file = jobs/{job_id}/patches.json
#      patch_file.write_text(json.dumps(patches))
#
#   3. Kall Node.js apply_materials script:
#      subprocess.run([
#        "node", APPLY_SCRIPT,
#        "--input",   str(ctx.glb_path),
#        "--patches", str(patch_file),
#        "--output",  str(output_glb_path),
#      ], check=True)
#
#   4. Lagre output-sti:
#      ctx.output_glb_path = output_glb_path
#
# --- Node.js apply_materials.ts pseudokode ---
#
# import { NodeIO, Document } from "@gltf-transform/core"
# import { prune, dedup, textureCompress } from "@gltf-transform/functions"
#
# const io = new NodeIO()
# const document = await io.read(inputPath)
# const patches = JSON.parse(fs.readFileSync(patchesPath))
#
# for (const patch of patches):
#   const node = findNodeByName(document, patch.node_name)
#   if (!node) continue
#
#   let material = node.getMesh().getPrimitives()[0].getMaterial()
#
#   if (patch.must_clone):
#     material = material.clone()  // VIKTIG: koble fra shared material
#     node.getMesh().getPrimitives()[0].setMaterial(material)
#
#   material.setBaseColorFactor(patch.base_color_factor)
#   material.setRoughnessFactor(patch.roughness_factor)
#   material.setMetallicFactor(patch.metallic_factor)
#
#   if (patch.texture_path):
#     const texture = createTexture(document, patch.texture_path)
#     const tinted  = tintTexture(texture, patch.tint_factor)
#     material.setBaseColorTexture(tinted)
#
# await document.transform(prune(), dedup())
# await io.write(outputPath, document)

import json
import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def run(ctx) -> None:
    """Kall Node.js apply_materials.ts med patch-listen. Lagre output GLB i ctx."""

    if not ctx.decisions:
        ctx.add_warning("Ingen materialendringer besluttet")
        return

    output_dir = Path(f"jobs/{ctx.job_id}")
    output_dir.mkdir(parents=True, exist_ok=True)

    patches = _build_patch_list(ctx)
    patch_file = output_dir / "patches.json"
    patch_file.write_text(json.dumps(patches, indent=2))

    ctx.output_glb_path = output_dir / "enhanced.glb"
    _call_apply_script(ctx.glb_path, patch_file, ctx.output_glb_path)

    logger.info(f"[{ctx.job_id}] Enhanced GLB skrevet til {ctx.output_glb_path}")


def _build_patch_list(ctx) -> list[dict]:
    # PSEUDOCODE:
    # presets = load_presets_as_dict()
    # patches = []
    # for decision in ctx.decisions:
    #   if decision.strategy == "keep_original": continue
    #   preset = presets.get(decision.preset_name, {})
    #   patches.append({
    #     "node_name":        decision.node_name,
    #     "must_clone":       decision.must_clone_material,
    #     "base_color_factor": tint_color(preset["base_color_factor"], decision.tint_factor),
    #     "roughness_factor": preset.get("roughness_factor", 0.8),
    #     "metallic_factor":  preset.get("metallic_factor", 0.0),
    #     "emissive_factor":  preset.get("emissive_factor", [0,0,0]),
    #     "texture_path":     preset.get("texture_path"),  # None hvis ingen tekstur
    #   })
    # return patches
    return []


def _call_apply_script(glb_path: Path, patch_file: Path, output_path: Path) -> None:
    # PSEUDOCODE:
    # apply_script = Path(os.environ["GLTF_TOOLS_PATH"]).parent / "apply_materials.js"
    # subprocess.run([
    #   "node", str(apply_script),
    #   "--input",   str(glb_path),
    #   "--patches", str(patch_file),
    #   "--output",  str(output_path),
    # ], check=True, capture_output=True)
    pass
