# PURPOSE: Abstraksjonslag for jobbkø (RQ + Redis).
# Enqueue pipeline-jobber og hent status. Isolerer RQ-avhengigheten.
#
# PSEUDOCODE:
#
# function enqueue_pipeline(job_id, glb_path, img_path, options):
#   conn = Redis.from_url(settings.redis_url)
#   q = Queue("pipeline", connection=conn)
#   job = q.enqueue(
#     run_pipeline,          # funksjon i workers/pipeline/runner.py
#     args=[job_id, glb_path, img_path, options],
#     job_id=job_id,
#     job_timeout=600,       # 10 minutter max
#     result_ttl=86400,      # behold resultat 24 timer
#   )
#   # Lagre initial status i Redis:
#   conn.hset(f"job:{job_id}", mapping={"status": "queued", "created_at": now})
#   return job.id
#
# function get_job_status(job_id) -> dict | None:
#   conn = Redis.from_url(settings.redis_url)
#   data = conn.hgetall(f"job:{job_id}")
#   if not data: return None
#   # Slå opp i RQ for aktuell status hvis "running"
#   return {
#     "job_id":     job_id,
#     "status":     data["status"],
#     "progress":   float(data.get("progress", 0)),
#     "stage":      data.get("stage"),
#     "warnings":   json.loads(data.get("warnings", "[]")),
#     "created_at": data["created_at"],
#     "updated_at": data["updated_at"],
#   }

from pathlib import Path
from ..config import settings


def enqueue_pipeline(job_id: str, glb_path: Path, img_path: Path, options: dict) -> str:
    # PSEUDOCODE:
    # from redis import Redis
    # from rq import Queue
    # from workers.pipeline.runner import run_pipeline
    # conn = Redis.from_url(settings.redis_url)
    # q = Queue("pipeline", connection=conn)
    # job = q.enqueue(run_pipeline, job_id, glb_path, img_path, options, job_timeout=600)
    # _store_initial_status(conn, job_id)
    # return job.id
    raise NotImplementedError


def get_job_status(job_id: str) -> dict | None:
    # PSEUDOCODE:
    # conn = Redis.from_url(settings.redis_url)
    # data = conn.hgetall(f"job:{job_id}")
    # if not data: return None
    # return {decode nøkler/verdier og konverter typer}
    raise NotImplementedError
