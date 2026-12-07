#!/usr/bin/env python3
"""Freistellen mit Nachbearbeitung (cleanup) – lokal und kostenlos.

Aufruf:
  python3 cutout.py bild.jpg [ziel.png] [--modell birefnet|lite|u2net|farbe]
                    [--hintergrund faf6ef] [--rand 2]
  python3 cutout.py ordner/ [Optionen]      alle Bilder im Ordner

Modelle:
  u2net    U²-Net (Apache-2.0) – Standard, schnell, braucht wenig Speicher
  lite     BiRefNet general lite (MIT) – sauberere Kanten, braucht ca. 8 GB Arbeitsspeicher
  birefnet BiRefNet general (MIT) – beste Qualität, langsamer (python3 fetch.py --voll)
  farbe    ohne KI: einfarbigen Hintergrund von den Ecken aus entfernen (Grafiken, Sticker)

cleanup: kleine Flecken entfernen, Löcher im Motiv füllen, Kante leicht glätten.
--hintergrund setzt statt Transparenz eine Farbe (z. B. Creme) und speichert als JPEG.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MODELLE = {"lite": "birefnet-general-lite", "birefnet": "birefnet-general", "u2net": "u2net"}
ENDUNGEN = {".jpg", ".jpeg", ".png", ".webp"}


def cleanup(alpha: np.ndarray, rand: int = 2) -> np.ndarray:
    """Maske bereinigen: Flecken weg, Löcher füllen, weiche Kante."""
    binaer = (alpha > 127).astype(np.uint8)
    n, label, werte, _ = cv2.connectedComponentsWithStats(binaer, 8)
    if n > 1:
        groesste = 1 + int(np.argmax(werte[1:, cv2.CC_STAT_AREA]))
        min_flaeche = werte[groesste, cv2.CC_STAT_AREA] * 0.02
        behalten = np.zeros_like(binaer)
        for i in range(1, n):
            if werte[i, cv2.CC_STAT_AREA] >= min_flaeche:
                behalten[label == i] = 1
        binaer = behalten
    umriss, _ = cv2.findContours(binaer, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    gefuellt = np.zeros_like(binaer)
    cv2.drawContours(gefuellt, umriss, -1, 1, thickness=cv2.FILLED)
    ergebnis = np.where(gefuellt == 1, np.maximum(alpha, 255 * binaer), 0).astype(np.uint8)
    ergebnis[(gefuellt == 1) & (alpha < 128)] = np.maximum(alpha, 0)[(gefuellt == 1) & (alpha < 128)]
    if rand > 0:
        ergebnis = cv2.GaussianBlur(ergebnis, (0, 0), rand / 2)
    return ergebnis


def farbschluessel(rgb: np.ndarray, toleranz: int = 18) -> np.ndarray:
    """Einfarbigen Hintergrund von den Ecken aus fluten."""
    h, b = rgb.shape[:2]
    maske = np.zeros((h + 2, b + 2), np.uint8)
    flut = rgb.copy()
    for x, y in [(0, 0), (b - 1, 0), (0, h - 1), (b - 1, h - 1)]:
        cv2.floodFill(flut, maske, (x, y), (0, 0, 0), (toleranz,) * 3, (toleranz,) * 3,
                      cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    return (255 - maske[1:-1, 1:-1]).astype(np.uint8)


def freistellen(quelle: Path, ziel: Path, modell: str, hintergrund: str | None, rand: int, sitzung):
    bild = Image.open(quelle).convert("RGB")
    rgb = np.array(bild)
    if modell == "farbe":
        alpha = farbschluessel(rgb)
    else:
        from rembg import remove
        alpha = np.array(remove(bild, session=sitzung, only_mask=True).convert("L"))
    alpha = cleanup(alpha, rand)
    rgba = np.dstack([rgb, alpha])
    ergebnis = Image.fromarray(rgba, "RGBA")
    if hintergrund:
        grund = Image.new("RGB", ergebnis.size, "#" + hintergrund.lstrip("#"))
        grund.paste(ergebnis, mask=ergebnis.split()[3])
        ziel = ziel.with_suffix(".jpg")
        grund.save(ziel, quality=92)
    else:
        ergebnis.save(ziel.with_suffix(".png"))
        ziel = ziel.with_suffix(".png")
    print(f"fertig: {ziel}")


def main(argv):
    args = [a for a in argv[1:]]
    if not args:
        sys.exit(__doc__)

    def option(name, standard=None):
        if name in args:
            i = args.index(name)
            wert = args[i + 1]
            del args[i:i + 2]
            return wert
        return standard

    modell = option("--modell", "u2net")
    hintergrund = option("--hintergrund")
    rand = int(option("--rand", "2"))
    sitzung = None
    if modell != "farbe":
        from rembg import new_session
        sitzung = new_session(MODELLE[modell])
    quelle = Path(args[0])
    if quelle.is_dir():
        for datei in sorted(quelle.iterdir()):
            if datei.suffix.lower() in ENDUNGEN and not datei.stem.endswith("-frei"):
                freistellen(datei, datei.with_name(datei.stem + "-frei"), modell, hintergrund, rand, sitzung)
    else:
        ziel = Path(args[1]) if len(args) > 1 else quelle.with_name(quelle.stem + "-frei")
        freistellen(quelle, ziel, modell, hintergrund, rand, sitzung)


if __name__ == "__main__":
    main(sys.argv)
