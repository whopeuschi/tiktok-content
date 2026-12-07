#!/usr/bin/env python3
"""Text im TikTok-Stil auf ein Bild legen, nur innerhalb der sicheren Bereiche.

Aufruf:
  python3 tiktok_overlay.py bild.jpg ziel.jpg "Text" [--stil kasten|kontur|schlicht]
         [--lage oben|mitte|unten] [--groesse 72] [--farbe ffffff] [--kasten 000000]
         [--schrift pfad/zur/schrift.ttf]

Das Bild wird vorher auf 1080 × 1920 zugeschnitten. „unten“ bleibt oberhalb der Zone,
in der TikTok Bildtext und Buttons zeigt. Ausgabe immer als JPEG.
"""
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from _gemeinsam import B, H, SICHER

SCHRIFTEN = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
             "C:/Windows/Fonts/arialbd.ttf"]


def schrift(pfad, groesse):
    for p in ([pfad] if pfad else []) + SCHRIFTEN:
        if p and Path(p).exists():
            return ImageFont.truetype(p, groesse)
    return ImageFont.load_default(groesse)


def overlay(quelle, ziel, text, stil="kasten", lage="unten", groesse=72,
            farbe="ffffff", kasten="000000", schriftpfad=None):
    bild = ImageOps.fit(Image.open(quelle).convert("RGB"), (B, H))
    zeichnen = ImageDraw.Draw(bild, "RGBA")
    f = schrift(schriftpfad, groesse)
    breite_max = int(B * (1 - SICHER["rechts"]) - 80)
    zeichen = max(8, int(breite_max / (groesse * 0.55)))
    zeilen = textwrap.wrap(text, zeichen)
    hoehe_zeile = int(groesse * 1.25)
    block = hoehe_zeile * len(zeilen)
    if lage == "oben":
        y = int(H * SICHER["oben"]) + 60
    elif lage == "mitte":
        y = (H - block) // 2
    else:
        y = int(H * (1 - SICHER["unten"])) - block - 40
    for zeile in zeilen:
        w = zeichnen.textlength(zeile, font=f)
        x = int((B * (1 - SICHER["rechts"]) - w) / 2) + 20
        if stil == "kasten":
            p = int(groesse * 0.25)
            zeichnen.rounded_rectangle([x - p, y - p // 2, x + w + p, y + hoehe_zeile - p // 3],
                                       radius=p, fill="#" + kasten + "d9")
            zeichnen.text((x, y), zeile, font=f, fill="#" + farbe)
        elif stil == "kontur":
            zeichnen.text((x, y), zeile, font=f, fill="#" + farbe,
                          stroke_width=max(3, groesse // 14), stroke_fill="#000000")
        else:
            zeichnen.text((x, y), zeile, font=f, fill="#" + farbe)
        y += hoehe_zeile
    ziel = Path(ziel).with_suffix(".jpg")
    bild.save(ziel, quality=92)
    print(f"fertig: {ziel}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--") and i + 1 < len(a)}
    overlay(a[0], a[1], a[2], opt.get("--stil", "kasten"), opt.get("--lage", "unten"),
            int(opt.get("--groesse", 72)), opt.get("--farbe", "ffffff"),
            opt.get("--kasten", "000000"), opt.get("--schrift"))
