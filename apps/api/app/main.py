# PURPOSE: FastAPI-applikasjonens inngangspunkt.
# Registrerer alle routers, CORS-middleware og starter Uvicorn-serveren.
# Kjøres med: uvicorn app.main:app --reload
#
# PSEUDOCODE:
#
# 1. Opprett FastAPI-app med tittel, versjon og docs-URL
# 2. Legg til CORSMiddleware (tillat frontend-origin under dev)
# 3. Inkluder routers:
#      app.include_router(jobs_router,    prefix="/v1/room-enhancement-jobs")
#      app.include_router(outputs_router, prefix="/v1/room-enhancement-jobs")
# 4. Health-check endpoint:
#      GET /health -> {"status": "ok", "version": "0.1.0"}
# 5. Ved oppstart: sjekk at Redis er tilgjengelig, opprett storage-mapper

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routes import jobs, outputs

app = FastAPI(
    title="Workspace Room Enhancer API",
    version="0.1.0",
    docs_url="/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev-server
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router,    prefix="/v1/room-enhancement-jobs", tags=["jobs"])
app.include_router(outputs.router, prefix="/v1/room-enhancement-jobs", tags=["outputs"])


@app.get("/health")
async def health():
    # PSEUDOCODE: sjekk Redis-tilkobling, returner status
    return {"status": "ok", "version": "0.1.0"}
