#!/usr/bin/env python3
"""Qualitätsprüfung vor dem Hochladen zu TikTok.

Aufruf:  python3 qa.py bild.jpg [weitere …]   oder   python3 qa.py ordner/

Prüft je Bild: Format 1080 × 1920 (9:16), Dateityp JPEG/WebP (kein PNG), Größe ≤ 20 MB,
Schärfe, Helligkeit, Kontrast, und mit YuNet, ob ein Gesicht in einer Zone liegt, die
TikTok überdeckt. Bei Ordnern zusätzlich: höchstens 35 Bilder.
Ergebnis: OK / WARNUNG / FEHLER je Bild, Rückgabewert 1 bei Fehlern.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

from _gemeinsam import B, H, SICHER, YUNET, gesichter

ENDUNGEN = {".jpg", ".jpeg", ".png", ".webp"}


def pruefe(pfad: Path):
    fehler, warnungen = [], []
    if pfad.suffix.lower() not in {".jpg", ".jpeg", ".webp"}:
        fehler.append("TikTok nimmt nur JPEG oder WebP an")
    if pfad.stat().st_size > 20 * 1024 * 1024:
        fehler.append("größer als 20 MB")
    bild = cv2.imread(str(pfad))
    if bild is None:
        return ["Datei nicht lesbar"], []
    h, b = bild.shape[:2]
    if (b, h) != (B, H):
        (fehler if abs(b / h - 9 / 16) > 0.01 else warnungen).append(f"Größe {b} × {h} statt {B} × {H}")
    grau = cv2.cvtColor(bild, cv2.COLOR_BGR2GRAY)
    schaerfe = cv2.Laplacian(grau, cv2.CV_64F).var()
    if schaerfe < 40:
        warnungen.append(f"wirkt unscharf (Wert {schaerfe:.0f})")
    hell, kontrast = float(grau.mean()), float(grau.std())
    if hell < 35 or hell > 235:
        warnungen.append(f"sehr {'dunkel' if hell < 35 else 'hell'} (Mittelwert {hell:.0f})")
    if kontrast < 18:
        warnungen.append(f"wenig Kontrast ({kontrast:.0f})")
    if YUNET.exists():
        for x, y, w, hh, _ in gesichter(bild):
            mx, my = (x + w / 2) / b, (y + hh / 2) / h
            if my > 1 - SICHER["unten"] or mx > 1 - SICHER["rechts"] or my < SICHER["oben"]:
                warnungen.append("Gesicht liegt in einem Bereich, den TikTok überdeckt")
    else:
        warnungen.append("Gesichtsprüfung übersprungen (python3 fetch.py ausführen)")
    return fehler, warnungen


def main(args):
    if not args:
        sys.exit(__doc__)
    dateien = []
    for a in map(Path, args):
        dateien += sorted(d for d in a.iterdir() if d.suffix.lower() in ENDUNGEN) if a.is_dir() else [a]
    gesamt_fehler = 0
    if len(dateien) > 35:
        print(f"FEHLER: {len(dateien)} Bilder, TikTok erlaubt höchstens 35")
        gesamt_fehler += 1
    for d in dateien:
        f, w = pruefe(d)
        status = "FEHLER" if f else ("WARNUNG" if w else "OK")
        print(f"{status:8} {d.name}" + "".join(f"\n         - {x}" for x in f + w))
        gesamt_fehler += bool(f)
    print(f"\n{len(dateien)} geprüft, {gesamt_fehler} mit Fehlern")
    return 1 if gesamt_fehler else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
