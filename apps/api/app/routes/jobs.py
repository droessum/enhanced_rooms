# PURPOSE: API-endepunkter for jobber: opprette, hente status og hente rapport.
# Tilsvarer brukerens primære arbeidsflyt: last opp filer → vent → hent resultat.
#
# PSEUDOCODE:
#
# POST /v1/room-enhancement-jobs
#   Input (multipart/form-data):
#     model_file: UploadFile  (GLB/glTF)
#     image_file: UploadFile  (kamerabilde)
#     options:    str         (JSON-streng med EnhancementOptions)
#   Handling:
#     1. Valider filtyper (kun .glb/.gltf og .jpg/.png)
#     2. Generer job_id = ulid() eller uuid4()
#     3. Lagre filer til storage (lokal mappe eller S3)
#     4. Opprett job-record i Redis: {status: "queued", created_at: now}
#     5. Enqueue pipeline-jobb i RQ: queue.enqueue(run_pipeline, job_id, ...)
#     6. Returner JobCreatedResponse med job_id og links
#
# GET /v1/room-enhancement-jobs/{job_id}
#   Handling:
#     1. Hent job-record fra Redis
#     2. Returner status, progress, stage, warnings
#
# GET /v1/room-enhancement-jobs/{job_id}/report
#   Handling:
#     1. Sjekk at jobb er completed
#     2. Les report.json fra storage
#     3. Returner som JSON

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from ..schemas.job import JobCreatedResponse, JobStatusResponse
from ..schemas.report import Report
from ..services import storage, queue

router = APIRouter()


@router.post("", response_model=JobCreatedResponse, status_code=202)
async def create_job(
    model_file: UploadFile = File(...),
    image_file: UploadFile = File(...),
    options: str = Form("{}"),
):
    # PSEUDOCODE:
    # _validate_file_types(model_file, image_file)
    # job_id = generate_job_id()
    # glb_path, img_path = await storage.save_inputs(job_id, model_file, image_file)
    # options_dict = json.loads(options)
    # queue.enqueue_pipeline(job_id, glb_path, img_path, options_dict)
    # return JobCreatedResponse(job_id=job_id, status="queued", links={...})
    raise HTTPException(501, "Ikke implementert ennå")


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    # PSEUDOCODE:
    # job = queue.get_job_status(job_id)
    # if not job: raise HTTPException(404, "Jobb ikke funnet")
    # return JobStatusResponse(**job)
    raise HTTPException(501, "Ikke implementert ennå")


@router.get("/{job_id}/report", response_model=Report)
async def get_report(job_id: str):
    # PSEUDOCODE:
    # job = queue.get_job_status(job_id)
    # if job["status"] != "completed": raise HTTPException(409, "Jobb ikke ferdig")
    # report = storage.load_report(job_id)
    # return report
    raise HTTPException(501, "Ikke implementert ennå")


@router.post("/{job_id}/feedback")
async def submit_feedback(job_id: str, feedback: dict):
    # PSEUDOCODE:
    # Lagre manuell feedback (accepted/rejected changes) for fremtidig forbedring
    # av confidence-modellen og semantic mapper
    raise HTTPException(501, "Ikke implementert ennå")
