// PURPOSE: Les en patches.json-fil og skriv materialendringer til en ny GLB.
// Dette er det kritiske steget som faktisk modifiserer 3D-modellen.
// Kalles fra Python via subprocess: node apply_materials.js --input room.glb --patches patches.json --output enhanced.glb
//
// PSEUDOCODE:
//
// main():
//   1. Les CLI-argumenter: --input, --patches, --output
//
//   2. Les GLB med glTF-Transform:
//      const io = new NodeIO()
//      const document = await io.read(inputPath)
//
//   3. Les patches:
//      const patches = JSON.parse(fs.readFileSync(patchesPath, "utf-8"))
//
//   4. For hver patch:
//
//      a. Finn noden:
//         const node = document.getRoot().listNodes().find(n => n.getName() === patch.node_name)
//         if (!node) { warn og continue }
//
//      b. Hent materiale fra første primitive:
//         const mesh = node.getMesh()
//         if (!mesh) { continue }
//         const primitive = mesh.listPrimitives()[0]
//         let material = primitive.getMaterial()
//         if (!material) { continue }
//
//      c. Klon materiale hvis nødvendig (VIKTIG – unngå å endre delte materialer):
//         if (patch.must_clone):
//           material = material.clone()
//           primitive.setMaterial(material)
//           material.setName(material.getName() + "_enhanced")
//
//      d. Sett PBR-verdier:
//         material.setBaseColorFactor(patch.base_color_factor)  // [r,g,b,a] 0–1
//         material.setRoughnessFactor(patch.roughness_factor)
//         material.setMetallicFactor(patch.metallic_factor)
//         if (patch.emissive_factor):
//           material.setEmissiveFactor(patch.emissive_factor)
//
//      e. Legg til tekstur (hvis patch.texture_path finnes):
//         const imageData = fs.readFileSync(patch.texture_path)
//         const texture = document.createTexture()
//           .setImage(imageData)
//           .setMimeType("image/jpeg")
//         // Tint tekstur mot observert farge:
//         const tinted = tintTexture(texture, patch.tint_factor)
//         material.setBaseColorTexture(tinted)
//
//   5. Optimaliser dokument:
//      await document.transform(
//        prune(),          // fjern ubrukte noder, materialer, teksturer
//        dedup(),          // dedupler like ressurser
//        // textureCompress({ encoder: sharp }) // kun hvis sharp er installert
//      )
//
//   6. Skriv output:
//      await io.write(outputPath, document)
//
// --- Tekstur-tinting ---
// Tinting: multipliser alle piksler i teksturen med tint_factor [r,g,b].
// Dette beholder teksturens mønster/detaljer men endrer dominantfargen.
// Eksempel: grå teppe-tekstur tinted til blå = blå teppe med ekte teppestruktur.
// Implementasjon: les PNG med sharp/jimp, multipliser kanaler, skriv tilbake.

import { NodeIO } from "@gltf-transform/core";
import { prune, dedup } from "@gltf-transform/functions";
import * as fs from "fs";

interface MaterialPatch {
  node_name: string;
  must_clone: boolean;
  strategy: string;
  base_color_factor: [number, number, number, number]; // RGBA 0–1
  roughness_factor: number;
  metallic_factor: number;
  emissive_factor?: [number, number, number];
  texture_path?: string;
  tint_factor?: [number, number, number];
}

async function main() {
  // PSEUDOCODE:
  // const args = parseArgs(process.argv)
  // const document = await new NodeIO().read(args["--input"])
  // const patches: MaterialPatch[] = JSON.parse(fs.readFileSync(args["--patches"], "utf-8"))
  //
  // for (const patch of patches) {
  //   const node = findNode(document, patch.node_name)
  //   if (!node) continue
  //
  //   let material = getFirstMaterial(node)
  //   if (!material) continue
  //
  //   if (patch.must_clone) {
  //     material = material.clone()
  //     setMaterial(node, material)
  //   }
  //
  //   applyPBRValues(material, patch)
  //
  //   if (patch.texture_path) {
  //     const texture = loadAndTintTexture(document, patch.texture_path, patch.tint_factor)
  //     material.setBaseColorTexture(texture)
  //   }
  // }
  //
  // await document.transform(prune(), dedup())
  // await new NodeIO().write(args["--output"], document)
  // console.log("Done")
}

main().catch(console.error);
