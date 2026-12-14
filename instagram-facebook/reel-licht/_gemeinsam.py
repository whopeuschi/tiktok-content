"""Gemeinsame Einstellungen für das Medien-Werkzeug (keine Kontodaten hier)."""
from pathlib import Path

WURZEL = Path(__file__).resolve().parent
MODELLE = WURZEL / "modelle"          # nicht im Repository (.gitignore)
B, H = 1080, 1920                       # TikTok-Hochformat 9:16

# Bereiche, die TikTok mit eigenen Elementen überdeckt (Anteile der Bildgröße)
SICHER = {
    "unten": 0.22,    # Bildtext, Musik, Profilzeile
    "rechts": 0.15,   # Like-, Kommentar-, Teilen-Leiste
    "oben": 0.08,     # Reiter „Folge ich / Für dich“
}

YUNET = MODELLE / "yunet.onnx"
YUNET_URL = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
             "face_detection_yunet/face_detection_yunet_2023mar.onnx")


def gesichter(bild_bgr, schwelle=0.8):
    """Gesichter mit YuNet finden. Gibt Liste (x, y, b, h, wert) zurück."""
    import cv2
    try:
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except AttributeError:
        pass
    if not YUNET.exists():
        raise SystemExit("YuNet fehlt. Zuerst: python3 fetch.py")
    h, b = bild_bgr.shape[:2]
    det = cv2.FaceDetectorYN.create(str(YUNET), "", (b, h), schwelle)
    _, treffer = det.detect(bild_bgr)
    if treffer is None:
        return []
    return [(int(t[0]), int(t[1]), int(t[2]), int(t[3]), float(t[-1])) for t in treffer]
