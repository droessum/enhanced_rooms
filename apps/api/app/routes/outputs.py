# PURPOSE: API-endepunkter for nedlasting av jobbresultater (GLB, previews, rapport).
#
# PSEUDOCODE:
#
# GET /v1/room-enhancement-jobs/{job_id}/outputs/enhanced.glb
#   -> FileResponse til enhanced.glb
#
# GET /v1/room-enhancement-jobs/{job_id}/outputs/original_preview.png
#   -> FileResponse til original_preview.png
#
# GET /v1/room-enhancement-jobs/{job_id}/outputs/enhanced_preview.png
#   -> FileResponse til enhanced_preview.png
#
# For alle: sjekk at jobb eksisterer og er completed, ellers 404/409.
# Senere: signerte URL-er eller access tokens for sikkerhet.

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from ..services import storage

router = APIRouter()


@router.get("/{job_id}/outputs/{filename}")
async def get_output(job_id: str, filename: str):
    # PSEUDOCODE:
    # allowed = {"enhanced.glb", "original_preview.png", "enhanced_preview.png"}
    # if filename not in allowed: raise HTTPException(400, "Ugyldig fil")
    # path = storage.get_output_path(job_id, filename)
    # if not path.exists(): raise HTTPException(404, "Fil ikke funnet")
    # return FileResponse(path, filename=filename)
    raise HTTPException(501, "Ikke implementert ennå")
