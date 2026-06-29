# PURPOSE: Stage 4 – Beregn kameraets posisjon og orientering i GLB-rommet (extrinsics).
# Bruker intrinsics + enten lagret manuell pose eller solvePnP fra korrespondanser.
# Hvis alignment ikke er mulig: logg warning og sett lav confidence (pipeline fortsetter).
#
# VIKTIG: Koordinatsystemforskjell!
#   OpenCV: Y peker ned, Z peker ut av kamera
#   Three.js/glTF: Y peker opp, Z peker mot deg
#   Dokumenter og test konverteringen nøye her – feil her ødelegger alt nedstrøms.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Hent intrinsics fra context:
#      K   = context.intrinsics["camera_matrix"]      # 3x3 liste
#      dist = context.intrinsics.get("distortion_coefficients", [0,0,0,0,0])
#
#   2. Sjekk om manuell pose er lagret fra UI:
#      if "camera_pose" in context.options:
#        ctx.camera_pose = context.options["camera_pose"]
#        ctx.alignment_confidence = pose.get("confidence", 0.7)
#        return  # ferdig
#
#   3. Beregn initial pose-estimat (kamera typisk høyt på vegg, ser mot romsenter):
#      room_bbox   = ctx.scene_graph["room_bbox"]
#      room_center = room_bbox["center"]
#      room_height = room_bbox["dimensions"][1]
#      camera_pos  = [room_center[0],
#                     room_height * 0.80,
#                     room_bbox["min"][2]]   # den veggen kameraet er på
#      initial_pose = compute_lookat_matrix(camera_pos, look_at=room_center)
#      ctx.alignment_confidence = 0.35   # lav confidence for estimat
#
#   4. Hvis solvePnP-korrespondanser er gitt fra UI (valgfritt):
#      points_3d = ctx.options["correspondences"]["points_3d"]  # GLB-koordinater
#      points_2d = ctx.options["correspondences"]["points_2d"]  # pikselkoordinater
#      success, rvec, tvec = cv2.solvePnP(np.array(points_3d), np.array(points_2d), K, dist)
#      if success:
#        reprojection_error = compute_reprojection_error(...)
#        ctx.alignment_confidence = error_to_confidence(reprojection_error)
#        pose = rvec_tvec_to_pose(rvec, tvec)
#      else:
#        ctx.add_warning("solvePnP feilet – bruker initial pose-estimat")
#        pose = initial_pose
#
#   5. Konverter fra OpenCV til glTF-koordinatsystem:
#      flip = diag([1, -1, -1])   # flip Y og Z
#      R_gltf = flip @ R
#      t_gltf = flip @ t
#
#   6. Bygg og lagre ctx.camera_pose:
#      {
#        "position": [x, y, z],
#        "view_matrix":        [[4x4]],   # world-to-camera (OpenGL-konvensjon)
#        "projection_matrix":  [[4x4]],   # fra K, near=0.1, far=100
#        "fov_y_deg":          float,
#        "coordinate_system":  "gltf",
#        "method": "solvepnp" | "manual" | "initial_estimate",
#        "confidence": float,
#        "reprojection_error_px": float | null
#      }

import logging
import numpy as np

logger = logging.getLogger(__name__)


def run(ctx) -> None:
    """Estimer kamerapose. Setter ctx.camera_pose og ctx.alignment_confidence."""

    if not ctx.intrinsics:
        ctx.add_warning("Ingen intrinsics – kamera-alignment hoppes over")
        ctx.alignment_confidence = 0.0
        return

    # PSEUDOCODE: Hent K og dist fra ctx.intrinsics
    # PSEUDOCODE: Sjekk om manuell pose finnes i ctx.options
    # PSEUDOCODE: Forsøk solvePnP hvis korrespondanser finnes
    # PSEUDOCODE: Fall tilbake til initial lookat-estimat
    # PSEUDOCODE: Konverter koordinatsystem og sett ctx.camera_pose

    logger.info(f"[{ctx.job_id}] Camera alignment confidence: {ctx.alignment_confidence:.2f}")


def _opencv_to_gltf(rvec: np.ndarray, tvec: np.ndarray) -> dict:
    # PSEUDOCODE:
    # R, _ = cv2.Rodrigues(rvec)
    # flip = np.diag([1.0, -1.0, -1.0])
    # R_gltf = flip @ R
    # t_gltf = flip @ tvec.flatten()
    # view_matrix = 4x4 fra R_gltf og t_gltf
    # Inverter for camera-to-world (gir posisjon i scenen)
    return {}


def _reprojection_error(
    pts3d: np.ndarray, pts2d: np.ndarray, rvec: np.ndarray, tvec: np.ndarray,
    K: np.ndarray, dist: np.ndarray
) -> float:
    # PSEUDOCODE:
    # projected, _ = cv2.projectPoints(pts3d, rvec, tvec, K, dist)
    # return float(np.mean(np.linalg.norm(projected.squeeze() - pts2d, axis=1)))
    return 999.0


def _error_to_confidence(error_px: float) -> float:
    # PSEUDOCODE:
    # < 3px  -> 0.90
    # < 8px  -> 0.75
    # < 20px -> 0.55
    # >= 20px -> 0.30
    return 0.0
