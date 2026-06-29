# PURPOSE: Abstraksjonslag for fillagring (lokal disk i dev, S3-kompatibel i prod).
# All filhåndtering i API og workers skal gå gjennom denne servicen.
#
# PSEUDOCODE:
#
# class StorageService:
#
#   save_inputs(job_id, model_file, image_file) -> (glb_path, img_path)
#     - Opprett mappe jobs/{job_id}/inputs/
#     - Skriv model_file til .../input.glb
#     - Skriv image_file til .../camera.jpg
#     - Valider filstørrelser
#
#   get_output_path(job_id, filename) -> Path
#     - Returner absolutt sti til jobs/{job_id}/{filename}
#
#   load_report(job_id) -> dict
#     - Les jobs/{job_id}/report.json
#
#   cleanup_inputs(job_id)
#     - Slett input-bilde etter TTL (personvern)
#     - Behold output-GLB og rapport

from pathlib import Path
from fastapi import UploadFile
from ..config import settings


class StorageService:

    def __init__(self):
        self.base = settings.storage_local_path
        self.base.mkdir(parents=True, exist_ok=True)

    async def save_inputs(
        self, job_id: str, model_file: UploadFile, image_file: UploadFile
    ) -> tuple[Path, Path]:
        # PSEUDOCODE:
        # input_dir = self.base / job_id / "inputs"
        # input_dir.mkdir(parents=True, exist_ok=True)
        # glb_path = input_dir / "input.glb"
        # img_path = input_dir / "camera.jpg"
        # glb_path.write_bytes(await model_file.read())
        # img_path.write_bytes(await image_file.read())
        # return glb_path, img_path
        raise NotImplementedError

    def get_output_path(self, job_id: str, filename: str) -> Path:
        return self.base / job_id / filename

    def load_report(self, job_id: str) -> dict:
        # PSEUDOCODE:
        # path = self.base / job_id / "report.json"
        # if not path.exists(): raise FileNotFoundError(...)
        # return json.loads(path.read_text())
        raise NotImplementedError


storage = StorageService()
