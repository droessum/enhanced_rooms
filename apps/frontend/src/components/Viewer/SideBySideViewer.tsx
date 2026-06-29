// PURPOSE: Viser original og enhanced 3D-modell side om side med synkronisert kamera.
// Dette er det viktigste demo-elementet – her ser brukeren verdien av forbedringen.
//
// PSEUDOCODE:
//
// Props:
//   originalGlbUrl: string   – URL til original GLB
//   enhancedGlbUrl: string   – URL til enhanced GLB
//   cameraImageUrl: string   – URL til kamerabilde (vises til høyre/under)
//
// Rendering:
//   1. To <Canvas> (React Three Fiber) side om side
//   2. Begge Canvas deler OrbitControls-state (synkronisert kamera):
//      - Når bruker roterer venstre modell, roterer høyre med
//      - Bruk useRef til OrbitControls og sync via onChange-callback
//   3. Under: kamerabilde med liten caption
//
// Komponenter inne i Canvas:
//   <ModelViewer glbUrl={url} />   – laster og viser GLB
//   <OrbitControls ref={...} />    – kamerakontroll
//   <ambientLight />
//   <directionalLight />
//   <Environment preset="apartment" />  – lysrig fra Drei
//
// Synkronisering av kamera:
//   Alternativ A: Del én Camera-instans mellom begge Canvas (komplekst)
//   Alternativ B: Sync spherical coordinates (azimuth, polar, radius) via state
//   -> Start med alternativ B: enklere å implementere

import { useRef, useState, useCallback } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import { ModelViewer } from "./ModelViewer";

interface SideBySideViewerProps {
  originalGlbUrl: string;
  enhancedGlbUrl: string;
  cameraImageUrl: string;
}

export function SideBySideViewer({
  originalGlbUrl,
  enhancedGlbUrl,
  cameraImageUrl,
}: SideBySideViewerProps) {
  // PSEUDOCODE:
  // const [cameraState, setCameraState] = useState({ azimuth: 0, polar: Math.PI/4, radius: 5 })
  //
  // function syncCamera(controls) {
  //   setCameraState({
  //     azimuth: controls.getAzimuthalAngle(),
  //     polar: controls.getPolarAngle(),
  //     radius: controls.getDistance(),
  //   })
  // }

  return (
    <div style={{ display: "flex", height: "100%", gap: "8px" }}>
      {/* Venstre: Original */}
      <div style={{ flex: 1, position: "relative" }}>
        <span style={{ position: "absolute", top: 8, left: 8, zIndex: 1 }}>Original</span>
        <Canvas camera={{ position: [0, 2, 5], fov: 60 }}>
          <ambientLight intensity={0.5} />
          <directionalLight position={[5, 5, 5]} intensity={1} />
          {/* PSEUDOCODE: <ModelViewer glbUrl={originalGlbUrl} /> */}
          {/* PSEUDOCODE: <OrbitControls onChange={e => syncCamera(e.target)} /> */}
          {/* PSEUDOCODE: <Environment preset="apartment" /> */}
        </Canvas>
      </div>

      {/* Høyre: Enhanced */}
      <div style={{ flex: 1, position: "relative" }}>
        <span style={{ position: "absolute", top: 8, left: 8, zIndex: 1 }}>Enhanced</span>
        <Canvas camera={{ position: [0, 2, 5], fov: 60 }}>
          <ambientLight intensity={0.5} />
          <directionalLight position={[5, 5, 5]} intensity={1} />
          {/* PSEUDOCODE: <ModelViewer glbUrl={enhancedGlbUrl} /> */}
          {/* PSEUDOCODE: <OrbitControls target={synkedTarget} azimuthalAngle={cameraState.azimuth} /> */}
        </Canvas>
      </div>

      {/* Kamerabilde */}
      <div style={{ width: "280px", flexShrink: 0 }}>
        <p style={{ margin: 0, fontSize: "12px" }}>Kamerabilde</p>
        <img
          src={cameraImageUrl}
          alt="Rombilde fra kamera"
          style={{ width: "100%", objectFit: "contain" }}
        />
      </div>
    </div>
  );
}
