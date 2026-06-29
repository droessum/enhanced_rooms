# PURPOSE: Stage 1 – Valider at inputfiler eksisterer, er gyldige og ikke for store.
# Returnerer tidlig med feil hvis input er ugyldig, slik at resten av pipelinen ikke kastes bort.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Sjekk at GLB-fil eksisterer og er lesbar
#      - context.glb_path.exists() -> feil hvis ikke
#      - context.glb_path.suffix in ['.glb', '.gltf'] -> feil hvis feil format
#      - filstørrelse < MAX_SIZE_MB -> feil hvis for stor
#
#   2. Sjekk at bilde eksisterer og er lesbar
#      - context.image_path.exists()
#      - Prøv å åpne med PIL.Image.open() for å sjekke gyldighet
#      - Sjekk at bildet ikke inneholder person (personvern-gate):
#          last en enkel face-detector (f.eks. OpenCV Haar cascade)
#          hvis person detektert: logg warning, men ikke blokker (se options.blur_people)
#
#   3. Valider GLB-strukturen med pygltflib
#      - GLTF2().load(path)
#      - Sjekk at scene har minst én node
#      - Sjekk at det finnes minst ett materiale
#
#   4. Valider intrinsics (hvis tilgjengelig)
#      - Sjekk at kameramatrise er 3x3
#      - Sjekk at focal length er positiv
#      - Sjekk at principal point er innenfor bildeoppløsning
#
#   5. Lag thumbnail av input-bilde for preview
#      - Resize til 800x600, lagre som thumbnail.jpg
#
#   6. Render baseline-preview av original GLB
#      - Kall glTF-tools Node-script: node inspect.js --render-preview
#      - Lagre som original_preview.png

from pathlib import Path
import logging

logger = logging.getLogger(__name__)

MAX_GLB_SIZE_MB = 200
MAX_IMAGE_SIZE_MB = 20


def run(ctx) -> None:
    """Valider alle inputfiler. Kaster exception ved fatal feil."""

    _validate_glb(ctx)
    _validate_image(ctx)
    _validate_intrinsics(ctx)

    logger.info(f"[{ctx.job_id}] Input validering OK")


def _validate_glb(ctx) -> None:
    # PSEUDOCODE:
    # if not ctx.glb_path.exists(): raise FileNotFoundError(...)
    # size_mb = ctx.glb_path.stat().st_size / 1e6
    # if size_mb > MAX_GLB_SIZE_MB: raise ValueError(f"GLB for stor: {size_mb:.1f} MB")
    # try:
    #   gltf = pygltflib.GLTF2().load(ctx.glb_path)
    #   if not gltf.nodes: raise ValueError("GLB har ingen noder")
    # except Exception as e:
    #   raise ValueError(f"Ugyldig GLB: {e}")
    pass


def _validate_image(ctx) -> None:
    # PSEUDOCODE:
    # if not ctx.image_path.exists(): raise FileNotFoundError(...)
    # try:
    #   img = PIL.Image.open(ctx.image_path)
    #   img.verify()  # sjekk at filen er gyldig
    # except Exception as e:
    #   raise ValueError(f"Ugyldig bilde: {e}")
    #
    # # Persondeteksjon (warning, ikke feil)
    # faces = detect_faces(ctx.image_path)
    # if faces:
    #   ctx.add_warning("Person detektert i bilde – projeksjon deaktivert for ansiktsregioner")
    pass


def _validate_intrinsics(ctx) -> None:
    # PSEUDOCODE:
    # if not ctx.intrinsics: return  # valgfri
    # matrix = ctx.intrinsics.get("camera_matrix")
    # if matrix og len(matrix) != 3 eller len(matrix[0]) != 3:
    #   raise ValueError("Kameramatrise må være 3x3")
    # fx, fy = matrix[0][0], matrix[1][1]
    # if fx <= 0 or fy <= 0: raise ValueError("Focal length må være positiv")
    pass
