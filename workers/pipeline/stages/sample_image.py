# PURPOSE: Stage 6 – Sample farger og materialsignaler fra kamerabildet per semantic class.
# Bruker semantic_id_mask for å vite hvilke piksler som tilhører hvilke 3D-assets.
# Returnerer dominant farge, material-kandidat og confidence per class.
#
# PSEUDOCODE:
#
# function run(context):
#
#   1. Hvis ingen maske finnes (lav alignment):
#      ctx.add_warning("Ingen maske – farger samplet fra bilde-segmentering (lav conf)")
#      # Fall tilbake: bruk enkel bilde-segmentering (SAM/GroundingDINO) hvis tilgjengelig
#      # eller returner uten fargedata (pipeline bruker kun presets)
#      return
#
#   2. Last inn kamerabildet som numpy array (RGB):
#      image = np.array(PIL.Image.open(ctx.image_path).convert("RGB"))
#
#   3. For hver semantic class:
#
#      a. Ekstraher piksler:
#         mask = (ctx.semantic_id_mask == SEMANTIC_CLASS_IDS[cls])
#         pixels = image[mask]   # shape: (N, 3)
#
#      b. Filtrer bort problematiske piksler:
#         - Veldig mørke (luminans < 20): skygger
#         - Veldig lyse (luminans > 240): speilrefleksjoner, overeksponering
#         - Kantpiksler (eroder masken med 5px): unngå blending mellom objekter
#
#      c. Beregn dominant farge (robust mot outliers):
#         konverter til CIE Lab fargerom (OpenCV: cv2.cvtColor(BGR, LAB))
#         bruk k-means (k=3) for å finne de 3 dominerende fargene
#         velg cluster med størst antall piksler som "dominant"
#         konverter tilbake til RGB og hex
#
#      d. Beregn confidence:
#         synlige_piksler = len(pixels)
#         farge_konsistens = 1 - (std_dev av L-kanal / 128)  # lav std = konsistent
#         visibility_confidence = min(1.0, synlige_piksler / 5000)
#         sample_confidence = 0.6 * farge_konsistens + 0.4 * visibility_confidence
#
#      e. Lagre i ctx.color_samples[cls]:
#         {
#           "dominant_color_hex": "#6d6d6a",
#           "dominant_color_rgb": [109, 109, 106],
#           "lab_values": [L, a, b],
#           "pixel_count": 184203,
#           "confidence": 0.84,
#           "color_std_dev": 12.3
#         }
#
#   4. Spesialhåndtering:
#      - screen/glass: sample IKKE farge (skjerm kan vise sensitivt innhold)
#        bruk heller preset "dark_screen_glass"
#      - light: sample emissiv farge fra lyskilde (valgfri)
#
# OBS: Korrekt CIE Lab-konvertering er viktig for robust fargeanalyse.
# RGB-fargerom er ikke perceptuelt uniform – bruk Lab for clustering og sammenligning.

import logging
import numpy as np

logger = logging.getLogger(__name__)

SKIP_SAMPLING = {"screen", "glass", "light"}  # disse samplet vi ikke fra ekte bilde


def run(ctx) -> None:
    """Sample farger fra kamerabilde per semantic class via masker."""

    if ctx.semantic_id_mask is None:
        ctx.add_warning("Ingen semantic maske – fargesampling hoppes over")
        return

    # PSEUDOCODE: image = np.array(PIL.Image.open(ctx.image_path).convert("RGB"))

    color_samples = {}

    for cls_name in ctx.semantic_map.values():  # itererer over unike classes
        if cls_name in SKIP_SAMPLING:
            continue

        # PSEUDOCODE:
        # cls_id  = SEMANTIC_CLASS_IDS[cls_name]
        # mask    = ctx.semantic_id_mask == cls_id
        # pixels  = image[mask]
        # if len(pixels) < 100: continue  # for få piksler
        # pixels  = _filter_pixels(pixels)
        # color   = _dominant_color(pixels)
        # conf    = _sample_confidence(pixels)
        # color_samples[cls_name] = {"dominant_color_hex": color, "confidence": conf, ...}

        pass

    ctx.color_samples = color_samples
    logger.info(f"[{ctx.job_id}] Farger samplet for {len(color_samples)} semantic classes")


def _filter_pixels(pixels: np.ndarray) -> np.ndarray:
    # PSEUDOCODE:
    # luminance = 0.2126 * pixels[:,0] + 0.7152 * pixels[:,1] + 0.0722 * pixels[:,2]
    # mask = (luminance > 20) & (luminance < 240)
    # return pixels[mask]
    return pixels


def _dominant_color(pixels: np.ndarray) -> str:
    # PSEUDOCODE:
    # lab = cv2.cvtColor(pixels.reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_RGB2Lab)
    # criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    # _, labels, centers = cv2.kmeans(lab.reshape(-1, 3), 3, None, criteria, 3, cv2.KMEANS_RANDOM_CENTERS)
    # largest_cluster = np.argmax(np.bincount(labels.flatten()))
    # dominant_lab = centers[largest_cluster]
    # dominant_rgb = cv2.cvtColor(dominant_lab.reshape(1,1,3), cv2.COLOR_Lab2RGB)[0,0]
    # return "#{:02x}{:02x}{:02x}".format(*dominant_rgb.astype(int))
    return "#888888"
