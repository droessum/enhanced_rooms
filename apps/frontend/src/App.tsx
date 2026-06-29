// PURPOSE: Rot-komponent for frontend-applikasjonen.
// Holder global state (job_id, report, poses) og orkestrerer
// arbeidsflyten: Upload → Processing → Compare.
//
// PSEUDOCODE:
//
// State:
//   step: "upload" | "processing" | "compare"
//   jobId: string | null
//   job: Job | null
//   report: Report | null
//
// Flyt:
//   1. Bruker er på "upload" – vis UploadPanel
//   2. Bruker laster opp filer -> createJob() -> sett jobId, gå til "processing"
//   3. Poll jobStatus() hvert 2. sekund
//   4. Når status = "completed": hent rapport, gå til "compare"
//   5. Vis SideBySideViewer + ReportPanel

import { useState } from "react";
import { UploadPanel } from "./components/Upload/UploadPanel";
import { SideBySideViewer } from "./components/Viewer/SideBySideViewer";
import { ReportPanel } from "./components/Report/ReportPanel";
import { createJob, pollJobStatus, getReport } from "./api/client";
import type { Job, Report } from "./types";

type Step = "upload" | "processing" | "compare";

export function App() {
  const [step, setStep] = useState<Step>("upload");
  const [jobId, setJobId] = useState<string | null>(null);
  const [job, setJob] = useState<Job | null>(null);
  const [report, setReport] = useState<Report | null>(null);

  async function handleUpload(modelFile: File, imageFile: File, options: object) {
    // PSEUDOCODE:
    // const { job_id } = await createJob(modelFile, imageFile, options)
    // setJobId(job_id)
    // setStep("processing")
    // const cleanup = pollJobStatus(job_id, async (updatedJob) => {
    //   setJob(updatedJob)
    //   if (updatedJob.status === "completed") {
    //     const r = await getReport(job_id)
    //     setReport(r)
    //     setStep("compare")
    //     cleanup()
    //   }
    //   if (updatedJob.status === "failed") {
    //     setStep("upload")  // eller vis feilmelding
    //     cleanup()
    //   }
    // })
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh" }}>
      <header style={{ padding: "1rem", borderBottom: "1px solid #eee" }}>
        <h1>Workspace Room Enhancer</h1>
        {/* PSEUDOCODE: Vis step-indikator */}
      </header>

      <main style={{ flex: 1, overflow: "hidden" }}>
        {step === "upload" && (
          <UploadPanel onSubmit={handleUpload} />
        )}

        {step === "processing" && job && (
          <div>
            {/* PSEUDOCODE: Vis progress bar, nåværende stage, advarsler */}
            <p>Behandler: {job.stage} ({Math.round(job.progress * 100)}%)</p>
          </div>
        )}

        {step === "compare" && jobId && (
          <>
            <SideBySideViewer
              originalGlbUrl={`/placeholder-original.glb`}
              enhancedGlbUrl={`/placeholder-enhanced.glb`}
              cameraImageUrl={`/placeholder-camera.jpg`}
            />
            {report && <ReportPanel report={report} />}
          </>
        )}
      </main>
    </div>
  );
}

export default App;
