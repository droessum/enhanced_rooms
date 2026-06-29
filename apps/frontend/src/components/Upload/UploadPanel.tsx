// PURPOSE: Opplastingspanel der bruker velger GLB-fil, kamerabilde og pipeline-parametere.
// Sender data videre til App via onSubmit-callback.
//
// PSEUDOCODE:
//
// State:
//   modelFile: File | null
//   imageFile: File | null
//   pipeline: "conservative" | "balanced" | "experimental"
//   allowProjection: boolean
//   useCache: boolean
//   isSubmitting: boolean
//
// Elementer:
//   <input type="file" accept=".glb,.gltf"> – last inn GLB
//   <input type="file" accept="image/*">    – last inn kamerabilde
//   Forhåndsvisning av valgt bilde (img-tag)
//   Pipeline-valg (radio eller select)
//   Submit-knapp (deaktivert til begge filer er valgt)
//
// onSubmit:
//   Bygg options-objekt:
//     { pipeline, allow_projection: allowProjection, use_cache: useCache }
//   Kall props.onSubmit(modelFile, imageFile, options)

import { useState } from "react";

interface UploadPanelProps {
  onSubmit: (modelFile: File, imageFile: File, options: object) => void;
}

export function UploadPanel({ onSubmit }: UploadPanelProps) {
  const [modelFile, setModelFile] = useState<File | null>(null);
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [pipeline, setPipeline] = useState<"conservative" | "balanced" | "experimental">("balanced");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleImageChange(e: React.ChangeEvent<HTMLInputElement>) {
    // PSEUDOCODE:
    // const file = e.target.files?.[0]
    // if (!file) return
    // setImageFile(file)
    // setImagePreview(URL.createObjectURL(file))  // vis forhåndsvisning
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    // PSEUDOCODE:
    // if (!modelFile || !imageFile) return
    // setIsSubmitting(true)
    // const options = { pipeline, use_cache: true, allow_projection: false }
    // await onSubmit(modelFile, imageFile, options)
    // setIsSubmitting(false)
  }

  return (
    <form onSubmit={handleSubmit} style={{ padding: "2rem", maxWidth: "600px", margin: "0 auto" }}>
      <h2>Last opp romfiler</h2>

      <div>
        <label>3D-modell (GLB/glTF)</label>
        {/* PSEUDOCODE: <input type="file" accept=".glb,.gltf" onChange={e => setModelFile(e.target.files?.[0] ?? null)} /> */}
      </div>

      <div>
        <label>Kamerabilde</label>
        {/* PSEUDOCODE: <input type="file" accept="image/*" onChange={handleImageChange} /> */}
        {imagePreview && <img src={imagePreview} alt="Forhåndsvisning" style={{ maxHeight: 200 }} />}
      </div>

      <div>
        <label>Pipeline</label>
        {/* PSEUDOCODE: <select value={pipeline} onChange={e => setPipeline(e.target.value)}> */}
        {/*   <option value="conservative">Konservativ (kun farger)</option> */}
        {/*   <option value="balanced">Balansert (farger + presets)</option> */}
        {/*   <option value="experimental">Eksperimentell (+ projeksjon)</option> */}
        {/* </select> */}
      </div>

      <button type="submit" disabled={!modelFile || !imageFile || isSubmitting}>
        {isSubmitting ? "Behandler..." : "Start forbedring"}
      </button>
    </form>
  );
}
