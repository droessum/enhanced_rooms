// PURPOSE: Viser pipeline-rapporten – hva som ble endret, med hvilken confidence,
// og hvilke advarsler som ble generert. Gir brukeren mulighet til å deaktivere
// individuelle endringer og laste ned output.
//
// PSEUDOCODE:
//
// Props:
//   report: Report
//   onDownloadGlb: () => void
//   onDownloadReport: () => void
//   onToggleChange?: (nodeNames, enabled) => void  (stretch goal)
//
// Seksjoner:
//   1. Sammendrag: X noder endret, Y beholdt, alignment-confidence
//   2. Advarsler (rød boks) hvis report.warnings ikke er tom
//   3. Tabell over endringer:
//      Node | Klasse | Strategi | Farge | Score | Aktiv?
//   4. Nedlastingsknapper:
//      [Last ned enhanced.glb] [Last ned report.json]

import type { Report } from "../../types";

interface ReportPanelProps {
  report: Report;
  onDownloadGlb?: () => void;
  onDownloadReport?: () => void;
}

export function ReportPanel({ report, onDownloadGlb, onDownloadReport }: ReportPanelProps) {
  return (
    <div style={{ padding: "1rem", overflowY: "auto", maxHeight: "40vh" }}>
      <h2>Rapport</h2>

      {/* Sammendrag */}
      <div style={{ display: "flex", gap: "2rem", marginBottom: "1rem" }}>
        <span>{report.changes.length} noder endret</span>
        <span>Alignment: {(report.camera_alignment.confidence * 100).toFixed(0)}%</span>
        <span>Semantic coverage: {(report.semantic_mapping.coverage * 100).toFixed(0)}%</span>
      </div>

      {/* Advarsler */}
      {report.warnings.length > 0 && (
        <div style={{ background: "#fef2f2", border: "1px solid #ef4444", padding: "0.5rem", marginBottom: "1rem" }}>
          {report.warnings.map((w, i) => <p key={i} style={{ margin: 0 }}>⚠ {w}</p>)}
        </div>
      )}

      {/* Tabell over endringer */}
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
        <thead>
          <tr>
            <th style={{ textAlign: "left" }}>Node</th>
            <th>Klasse</th>
            <th>Strategi</th>
            <th>Farge</th>
            <th>Score</th>
          </tr>
        </thead>
        <tbody>
          {report.changes.map(change => (
            <tr key={change.node_name}>
              <td>{change.node_name}</td>
              <td>{change.semantic_class}</td>
              <td>{change.strategy}</td>
              <td>
                {change.observed_color && (
                  <span style={{
                    display: "inline-block", width: 16, height: 16,
                    background: change.observed_color, border: "1px solid #ccc"
                  }} />
                )}
              </td>
              <td>{(change.change_score * 100).toFixed(0)}%</td>
            </tr>
          ))}
        </tbody>
      </table>

      {/* Nedlasting */}
      <div style={{ marginTop: "1rem", display: "flex", gap: "1rem" }}>
        <button onClick={onDownloadGlb}>Last ned enhanced.glb</button>
        <button onClick={onDownloadReport}>Last ned report.json</button>
      </div>
    </div>
  );
}
