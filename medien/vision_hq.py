#!/usr/bin/env python3
"""Hochauflösende Sichtprüfung: Kontaktbogen und Detailausschnitte.

Aufruf:
  python3 vision_hq.py bogen ordner/ bogen.jpg      alle Folien nebeneinander mit Nummern
  python3 vision_hq.py zoom bild.jpg ausschnitte/   Bild in 6 Kacheln in voller Auflösung
                                                    (Kanten, Schrift, Freistellung prüfen)
  python3 vision_hq.py zonen bild.jpg ziel.jpg      TikTok-Abdeckzonen rot einzeichnen
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from _gemeinsam import SICHER

ENDUNGEN = {".jpg", ".jpeg", ".png", ".webp"}


def bogen(ordner, ziel, spalten=4, breite=360):
    dateien = sorted(d for d in Path(ordner).iterdir() if d.suffix.lower() in ENDUNGEN)
    hoehe = int(breite * 16 / 9)
    zeilen = (len(dateien) + spalten - 1) // spalten
    blatt = Image.new("RGB", (spalten * (breite + 16) + 16, zeilen * (hoehe + 48) + 16), "#e9e4db")
    zeichnen = ImageDraw.Draw(blatt)
    for i, d in enumerate(dateien):
        x, y = 16 + (i % spalten) * (breite + 16), 16 + (i // spalten) * (hoehe + 48)
        blatt.paste(Image.open(d).convert("RGB").resize((breite, hoehe)), (x, y))
        zeichnen.text((x, y + hoehe + 8), f"{i + 1:02d}  {d.name}", fill="#2a2433")
    blatt.save(ziel, quality=90)
    print(f"fertig: {ziel}")


def zoom(bild, ordner, spalten=2, zeilen=3):
    Path(ordner).mkdir(parents=True, exist_ok=True)
    im = Image.open(bild).convert("RGB")
    b, h = im.size[0] // spalten, im.size[1] // zeilen
    for z in range(zeilen):
        for s in range(spalten):
            im.crop((s * b, z * h, (s + 1) * b, (z + 1) * h)).save(Path(ordner) / f"kachel-{z + 1}{s + 1}.png")
    print(f"{spalten * zeilen} Kacheln in {ordner}")


def zonen(bild, ziel):
    im = Image.open(bild).convert("RGB")
    b, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    rot = (220, 40, 40, 70)
    d.rectangle([0, int(h * (1 - SICHER["unten"])), b, h], fill=rot)
    d.rectangle([int(b * (1 - SICHER["rechts"])), 0, b, h], fill=rot)
    d.rectangle([0, 0, b, int(h * SICHER["oben"])], fill=rot)
    im.save(ziel, quality=90)
    print(f"fertig: {ziel}")


if __name__ == "__main__":
    a = sys.argv[1:]
    befehle = {"bogen": bogen, "zoom": zoom, "zonen": zonen}
    if len(a) != 3 or a[0] not in befehle:
        sys.exit(__doc__)
    befehle[a[0]](a[1], a[2])
