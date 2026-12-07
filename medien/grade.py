#!/usr/bin/env python3
"""Farblook (Color Grading) für Bilder – einheitlicher Look über alle Folien.

Aufruf:  python3 grade.py bild.jpg ziel.jpg [--look warm|sanft|kuehl|kontrast|gold]
                         [--staerke 1.0] [--vignette 0.25]
         python3 grade.py ordner/ [Optionen]       alle Bilder, Ausgabe *-look.jpg
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

LOOKS = {  # Multiplikatoren R, G, B · Sättigung · Kontrast · Helligkeit
    "warm":     ((1.06, 1.00, 0.92), 1.05, 1.04, 1.02),
    "sanft":    ((1.03, 1.01, 0.98), 0.90, 0.94, 1.05),
    "kuehl":    ((0.95, 1.00, 1.07), 0.95, 1.05, 1.00),
    "kontrast": ((1.00, 1.00, 1.00), 1.10, 1.15, 0.99),
    "gold":     ((1.08, 1.02, 0.88), 1.08, 1.06, 1.03),
}


def graden(bild: Image.Image, look="warm", staerke=1.0, vignette=0.25) -> Image.Image:
    farben, saett, kontr, hell = LOOKS[look]
    arr = np.asarray(bild.convert("RGB")).astype(np.float32)
    faktoren = 1 + (np.array(farben) - 1) * staerke
    arr = np.clip(arr * faktoren, 0, 255)
    if vignette > 0:
        h, b = arr.shape[:2]
        y, x = np.ogrid[:h, :b]
        d = np.sqrt(((x - b / 2) / (b / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
        arr *= (1 - vignette * np.clip(d - 0.6, 0, 1) ** 1.5)[..., None]
    bild = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    for anpassung, wert in ((ImageEnhance.Color, saett), (ImageEnhance.Contrast, kontr),
                            (ImageEnhance.Brightness, hell)):
        bild = anpassung(bild).enhance(1 + (wert - 1) * staerke)
    return bild


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--") and i + 1 < len(a)}
    look, st, vig = opt.get("--look", "warm"), float(opt.get("--staerke", 1)), float(opt.get("--vignette", 0.25))
    quelle = Path(a[0])
    paare = ([(d, d.with_name(d.stem + "-look.jpg")) for d in sorted(quelle.iterdir())
              if d.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}] if quelle.is_dir()
             else [(quelle, Path(a[1]) if len(a) > 1 and not a[1].startswith("--") else quelle.with_name(quelle.stem + "-look.jpg"))])
    for q, z in paare:
        graden(Image.open(q), look, st, vig).save(z.with_suffix(".jpg"), quality=92)
        print(f"fertig: {z.with_suffix('.jpg')}")
