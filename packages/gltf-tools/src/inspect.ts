// PURPOSE: Parser en GLB/glTF-fil og returnerer strukturert JSON om scenegraf,
// noder, materialer, bounding boxes og repetisjonsmønstre.
// Kalles fra Python via subprocess: node inspect.js --input room.glb
//
// PSEUDOCODE:
//
// main():
//   1. Les CLI-argumenter: --input <path>, --output <path|stdout>
//
//   2. Les GLB med glTF-Transform:
//      const io = new NodeIO()
//      const document = await io.read(inputPath)
//
//   3. Ekstraher noder:
//      for (const node of document.getRoot().listNodes()):
//        - node.getName()
//        - node.getMesh()?.getName()
//        - node.getMesh()?.listPrimitives().map(p => p.getMaterial()?.listParents()[0])
//        - node.getWorldMatrix()  -> 4x4 matrise
//        - Beregn world-space bounding box:
//            posAcc = primitive.getAttribute("POSITION")
//            [min, max] = getBounds(posAcc)
//            Transformer min/max med worldMatrix
//        - Tell triangler: indices.count / 3
//
//   4. Ekstraher materialer:
//      for (const material of document.getRoot().listMaterials()):
//        - material.getName()
//        - material.getBaseColorFactor()
//        - material.getRoughnessFactor()
//        - material.getMetallicFactor()
//        - material.getEmissiveFactor()
//        - material.getBaseColorTexture()?.getName()
//        - Finn hvilke noder som bruker dette materialet:
//            usedBy = nodes.filter(n => n bruker material)
//
//   5. Beregn rom-bbox (union av alle node-bboxer)
//
//   6. Finn repetitive noder (potensielle stoler):
//      Grupper noder med lik bbox-størrelse (tolerance 5%)
//      Marker repeated_group_id for grupper med >= 3 noder
//
//   7. Output som JSON til stdout eller fil

import { NodeIO } from "@gltf-transform/core";
import { getBounds } from "@gltf-transform/functions";

interface NodeInfo {
  name: string;
  mesh_name: string | null;
  material_indices: number[];
  bbox: { min: number[]; max: number[]; center: number[] };
  world_transform: number[][];
  triangle_count: number;
  repeated_group_id: number | null;
}

interface MaterialInfo {
  index: number;
  name: string;
  base_color_factor: number[];
  roughness_factor: number;
  metallic_factor: number;
  emissive_factor: number[];
  has_base_color_texture: boolean;
  used_by_nodes: string[];
}

interface SceneGraph {
  nodes: NodeInfo[];
  materials: MaterialInfo[];
  room_bbox: { min: number[]; max: number[]; dimensions: number[] };
  total_triangles: number;
  total_textures: number;
}

async function main() {
  const { values } = parseArgs(
    options: {
      input: {
        type: "string",
        short: "i",
        description: "Path to the input GLB/glTF file",
      },
    },
  );

  if (!values.input) {
    throw new Error("Missing required argument: --input <path>");
  }

  const inputPath = values.input;
  const io = new NodeIO();
  const document = await io.read(inputPath);
  const root = document.getRoot();
  const nodes: NodeInfo[] = [];

  console.log("Read GLB/glTF file: ${inputPath}");
  console.log("Number of nodes: ${root.listNodes().length}");

  // for (const node of root.listNodes()) {
  //   const bbox = computeWorldBBox(node)
  //   nodes.push({
  //     name: node.getName(),
  //     mesh_name: node.getMesh()?.getName() ?? null,
  //     material_indices: getMaterialIndices(node, root),
  //     bbox: bbox,
  //     world_transform: Array.from(node.getWorldMatrix()),
  //     triangle_count: countTriangles(node),
  //     repeated_group_id: null,  // settes i post-processing
  //   })
  // }
  //
  // const materials: MaterialInfo[] = root.listMaterials().map((mat, i) => ({
  //   index: i,
  //   name: mat.getName(),
  //   base_color_factor: Array.from(mat.getBaseColorFactor()),
  //   roughness_factor: mat.getRoughnessFactor(),
  //   metallic_factor: mat.getMetallicFactor(),
  //   emissive_factor: Array.from(mat.getEmissiveFactor()),
  //   has_base_color_texture: mat.getBaseColorTexture() !== null,
  //   used_by_nodes: findNodesUsingMaterial(nodes, i, root),
  // }))
  //
  // assignRepeatedGroups(nodes)  // finn stoler osv.
  // const roomBbox = computeUnionBBox(nodes.map(n => n.bbox))
  //
  // const sceneGraph: SceneGraph = { nodes, materials, room_bbox: roomBbox, ... }
  // console.log(JSON.stringify(sceneGraph, null, 2))

  console.log("{}"); // placeholder
}

main().catch(console.error);
