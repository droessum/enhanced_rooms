// PURPOSE: React Three Fiber-komponent som laster og rendrer én GLB-fil.
// Gjenbrukes i SideBySideViewer, AlignmentUI og andre steder.
//
// PSEUDOCODE:
//
// Props:
//   glbUrl: string           – URL til GLB-filen
//   wireframe?: boolean      – vis kun wireframe (brukes i alignment-UI)
//   semanticColors?: Map<nodeName, color>  – override farger per node (for ID-maske preview)
//   onLoaded?: (scene) => void  – callback når GLB er lastet
//
// Implementasjon:
//   Bruk useGLTF() fra @react-three/drei for å laste modellen:
//     const { scene } = useGLTF(glbUrl)
//
//   Klon scenen for å unngå at to ModelViewer-instanser deler samme objekter:
//     const cloned = useMemo(() => scene.clone(true), [scene])
//
//   Hvis wireframe=true:
//     Traverser alle Mesh i cloned og sett material.wireframe = true
//
//   Hvis semanticColors er satt:
//     Traverser alle Mesh og sett material.color fra semanticColors[mesh.name]

import { useMemo, useEffect } from "react";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";

interface ModelViewerProps {
  glbUrl: string;
  wireframe?: boolean;
  semanticColors?: Map<string, string>;  // node name -> hex color
  onLoaded?: (scene: THREE.Group) => void;
}

export function ModelViewer({
  glbUrl,
  wireframe = false,
  semanticColors,
  onLoaded,
}: ModelViewerProps) {
  // PSEUDOCODE:
  // const { scene } = useGLTF(glbUrl)
  // const cloned = useMemo(() => scene.clone(true), [scene])
  //
  // useEffect(() => {
  //   cloned.traverse((obj) => {
  //     if (obj instanceof THREE.Mesh) {
  //       if (wireframe) {
  //         obj.material = new THREE.MeshBasicMaterial({ wireframe: true, color: "#00ff00" })
  //       }
  //       if (semanticColors?.has(obj.name)) {
  //         obj.material = new THREE.MeshBasicMaterial({ color: semanticColors.get(obj.name) })
  //       }
  //     }
  //   })
  //   onLoaded?.(cloned)
  // }, [cloned, wireframe, semanticColors])
  //
  // return <primitive object={cloned} />

  return null; // placeholder
}

// Pre-load hint for React Suspense (valgfri optimalisering):
// ModelViewer.preload = (url: string) => useGLTF.preload(url)
