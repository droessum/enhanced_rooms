// PURPOSE: API-klient som abstraher alle HTTP-kall til backend.
// Alle komponenter importerer herfra – aldri fetch() direkte i komponenter.
//
// PSEUDOCODE:
//
// createJob(modelFile, imageFile, options):
//   - Bygg FormData med modelFile, imageFile og JSON.stringify(options)
//   - POST /v1/room-enhancement-jobs
//   - Returner JobCreatedResponse
//
// pollJobStatus(jobId, onUpdate, intervalMs=2000):
//   - Sett opp interval som kaller getJobStatus(jobId)
//   - Kall onUpdate(status) for hver oppdatering
//   - Stopp polling når status er "completed" eller "failed"
//   - Returner cleanup-funksjon (for useEffect cleanup)
//
// getReport(jobId):
//   - GET /v1/room-enhancement-jobs/{jobId}/report
//   - Returner Report
//
// getOutputUrl(jobId, filename):
//   - Returner full URL til output-fil (for <a href> og model-viewer src)

import type { Job, Report } from "../types";

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function createJob(
  modelFile: File,
  imageFile: File,
  options: Record<string, unknown> = {}
): Promise<{ job_id: string; links: Record<string, string> }> {
  // PSEUDOCODE:
  // const form = new FormData()
  // form.append("model_file", modelFile)
  // form.append("image_file", imageFile)
  // form.append("options", JSON.stringify(options))
  // const res = await fetch(`${BASE_URL}/v1/room-enhancement-jobs`, { method: "POST", body: form })
  // if (!res.ok) throw new Error(`HTTP ${res.status}`)
  // return res.json()
  throw new Error("Ikke implementert ennå");
}

export async function getJobStatus(jobId: string): Promise<Job> {
  // PSEUDOCODE:
  // const res = await fetch(`${BASE_URL}/v1/room-enhancement-jobs/${jobId}`)
  // if (!res.ok) throw new Error(`HTTP ${res.status}`)
  // return res.json()
  throw new Error("Ikke implementert ennå");
}

export function pollJobStatus(
  jobId: string,
  onUpdate: (job: Job) => void,
  intervalMs = 2000
): () => void {
  // PSEUDOCODE:
  // const id = setInterval(async () => {
  //   const job = await getJobStatus(jobId)
  //   onUpdate(job)
  //   if (job.status === "completed" || job.status === "failed") {
  //     clearInterval(id)
  //   }
  // }, intervalMs)
  // return () => clearInterval(id)
  return () => {};
}

export async function getReport(jobId: string): Promise<Report> {
  // PSEUDOCODE:
  // const res = await fetch(`${BASE_URL}/v1/room-enhancement-jobs/${jobId}/report`)
  // if (!res.ok) throw new Error(`HTTP ${res.status}`)
  // return res.json()
  throw new Error("Ikke implementert ennå");
}

export function getOutputUrl(jobId: string, filename: string): string {
  return `${BASE_URL}/v1/room-enhancement-jobs/${jobId}/outputs/${filename}`;
}
