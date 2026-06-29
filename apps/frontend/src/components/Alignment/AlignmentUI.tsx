// PURPOSE: UI for manuell kamera-alignment – viser kamerabilde som bakgrunn
// og rendrer GLB wireframe over det. Bruker slider-kontroller for å justere pose.
// Lagrer kamerapose til backend / lokal state som brukes i pipeline.
//
// PSEUDOCODE:
//
// State:
//   pose: { x, y, z, yaw, pitch, roll, fov }
//   opacity: number  – transparency på wireframe overlay (0–1)
//   correspondences: Array<{point2d: [u,v], point3d: [x,y,z]}>
//   showWireframe: boolean
//
// Layout:
//   [Bakgrunn: kamerabilde som img]
//   [Overlay: Canvas med GLB wireframe, opacity styrt av slider]
//   [Kontrollpanel:]
//     Position: X □ Y □ Z □
//     Rotation: Yaw □ Pitch □ Roll □
//     FOV: □
//     Wireframe opacity: □
//     [Lagre pose] [Reset]
//
// Interaksjon:
//   - Flytt slider -> oppdater pose -> React Three Fiber Canvas oppdateres
//   - Klikk i bildet -> legg til 2D-punkt
//   - Klikk på node i 3D-viewer -> legg til tilsvarende 3D-punkt
//   - Når >= 4 korrespondanser: aktiver [Beregn med solvePnP] (kall backend)
//   - [Lagre pose] -> send til App-state -> brukes i pipeline-options

import { useState } from "react";
import { Canvas } from "@react-three/fiber";
import { ModelViewer } from "../Viewer/ModelViewer";
import type { CameraPose } from "../../types";

interface AlignmentUIProps {
  glbUrl: string;
  cameraImageUrl: string;
  onPoseSaved: (pose: CameraPose) => void;
}

interface PoseState {
  x: number; y: number; z: number;
  yaw: number; pitch: number; roll: number;
  fov: number;
}

export function AlignmentUI({ glbUrl, cameraImageUrl, onPoseSaved }: AlignmentUIProps) {
  const [pose, setPose] = useState<PoseState>({ x: 0, y: 2.4, z: -4, yaw: 0, pitch: -10, roll: 0, fov: 75 });
  const [opacity, setOpacity] = useState(0.5);

  function handleSave() {
    // PSEUDOCODE:
    // const cameraPose: CameraPose = {
    //   position: [pose.x, pose.y, pose.z],
    //   view_matrix: computeViewMatrix(pose),
    //   projection_matrix: computeProjectionMatrix(pose.fov),
    //   fov_y_deg: pose.fov,
    //   method: "manual",
    //   confidence: 0.7,
    // }
    // onPoseSaved(cameraPose)
  }

  return (
    <div style={{ position: "relative", width: "100%", height: "100%" }}>
      {/* Bakgrunnsbilde */}
      <img
        src={cameraImageUrl}
        alt="Kamerabilde"
        style={{ position: "absolute", width: "100%", height: "100%", objectFit: "contain" }}
      />

      {/* GLB wireframe overlay */}
      <div style={{ position: "absolute", width: "100%", height: "100%", opacity }}>
        <Canvas>
          {/* PSEUDOCODE: <ModelViewer glbUrl={glbUrl} wireframe={true} /> */}
          {/* PSEUDOCODE: <PerspectiveCamera fov={pose.fov} position={[pose.x, pose.y, pose.z]} /> */}
        </Canvas>
      </div>

      {/* Kontrollpanel */}
      <div style={{ position: "absolute", right: 0, top: 0, background: "rgba(0,0,0,0.7)", padding: "1rem", color: "white" }}>
        <h3>Kamera-alignment</h3>

        {/* PSEUDOCODE: Slider for X, Y, Z, Yaw, Pitch, Roll, FOV */}
        {/* Eksempel: */}
        {/* <label>Y (høyde): <input type="range" min={0} max={5} step={0.1} value={pose.y}
              onChange={e => setPose(p => ({...p, y: +e.target.value}))} /></label> */}

        <div>
          <label>Wireframe opacity: </label>
          <input type="range" min={0} max={1} step={0.05} value={opacity}
            onChange={e => setOpacity(+e.target.value)} />
        </div>

        <button onClick={handleSave}>Lagre pose</button>
      </div>
    </div>
  );
}
