// PURPOSE: Viser scenegrafen som et tre der bruker kan se og korrigere
// automatisk semantic mapping. Kritisk for robusthet – lar deg redde demoen
// selv når automatikken feiler.
//
// PSEUDOCODE:
//
// Props:
//   nodes: SemanticNode[]        – fra pipeline-rapport
//   onOverride: (nodeName, newClass) => void  – når bruker korrigerer en node
//
// Visning per node:
//   [node-navn] [semantic class]  [confidence-bar]  [dropdown for override]
//
// Eksempel:
//   backwall     wall        ████████░░  0.97  [wall ▾]
//   leftwall     wall        ████████░░  0.96  [wall ▾]
//   Mesh_0007    chair?      █████░░░░░  0.51  [chair ▾]  <- usikker, vis gult
//   Object_2     unknown     ██░░░░░░░░  0.22  [--- ▾]   <- rød
//
// Fargekoding:
//   conf >= 0.75: grønn
//   conf 0.5–0.75: gul
//   conf < 0.5: rød
//
// Bruker kan velge ny class fra dropdown -> kall onOverride(nodeName, newClass)
// Dette sender override til backend som parameter i neste pipeline-kjøring.

import type { SemanticNode } from "../../types";

const SEMANTIC_CLASSES = [
  "wall", "floor", "ceiling", "table_top", "table_leg",
  "chair", "screen", "door", "window", "glass",
  "plant", "light", "control_panel", "unknown"
];

interface AssetTreeProps {
  nodes: SemanticNode[];
  onOverride: (nodeName: string, newClass: string) => void;
}

export function AssetTree({ nodes, onOverride }: AssetTreeProps) {
  function confidenceColor(conf: number): string {
    if (conf >= 0.75) return "#22c55e";   // grønn
    if (conf >= 0.50) return "#f59e0b";   // gul
    return "#ef4444";                      // rød
  }

  return (
    <div style={{ fontFamily: "monospace", fontSize: "13px" }}>
      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Node</th>
            <th>Klasse</th>
            <th>Confidence</th>
            <th>Override</th>
          </tr>
        </thead>
        <tbody>
          {nodes.map(node => (
            <tr key={node.name}>
              <td>{node.name}</td>
              <td style={{ color: confidenceColor(node.confidence) }}>
                {node.semantic_class}
              </td>
              <td>
                {/* PSEUDOCODE: Vis confidence som progress bar */}
                {(node.confidence * 100).toFixed(0)}%
              </td>
              <td>
                {/* PSEUDOCODE: */}
                {/* <select defaultValue={node.semantic_class}
                  onChange={e => onOverride(node.name, e.target.value)}>
                  {SEMANTIC_CLASSES.map(cls => <option key={cls} value={cls}>{cls}</option>)}
                </select> */}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
