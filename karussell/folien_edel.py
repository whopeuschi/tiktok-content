#!/usr/bin/env python3
"""Hochwertiges Editorial-Design für TikTok-Karussells (1080 x 1920, JPEG).

Stil: helles Creme, große Serifenschrift mit Wechsel aus leicht, fett und Gold,
großes Produktfoto, das weich in den Hintergrund ausläuft. Kostenlos über
Cloudinary-Transformationen (Free-Tarif).

Aufruf:  python3 folien_edel.py karussell.json
Felder pro Folie:
  kopf     Liste von Zeilen [text, stil]; stil = leicht | fett | gold
  text     (optional) Fließtext
  bild     (optional) Cloudinary-public_id; gross=true für Produktfolien
  hinweis  (optional) kleine Zeile, z. B. Herstellerhinweis
  bilder   (optional) Liste von bis zu 3 public_ids, nebeneinander unten
  foto     (optional) Stimmungsfoto (public_id) im unteren Teil, ohne fremde Menschen
  ziffer   (optional) große, zarte Zahl unten rechts als Gestaltungselement
"""
import json
import sys
from urllib.parse import quote

import json as _json
from pathlib import Path as _Path

_KONFIG = _Path(__file__).resolve().parent.parent / "konfig.json"
if not _KONFIG.exists():
    raise SystemExit("konfig.json fehlt. Vorlage: konfig.beispiel.json kopieren und ausfüllen.")
_K = _json.loads(_KONFIG.read_text(encoding="utf-8"))
CLOUD = _K["cloud"]
BASIS = "samples/paper"
B, H = 1080, 1920
FARBE = {"grund": "faf6ef", "tinte": "2a2433", "gold": "b08a3e",
         "text": "4a4356", "leise": "8a8396"}
SERIF = "Cormorant%20Garamond"
SANS = "Montserrat"
KOPF_GROESSE, ZEILE = 128, 140
RAND = 80


def _t(text):
    return quote(text.replace(",", "%252C").replace("/", "%252F"), safe="%")


def _zeile(text, stil, y):
    gewicht = {"leicht": "_light", "fett": "_bold", "gold": "_bold"}[stil]
    farbe = FARBE["gold"] if stil == "gold" else FARBE["tinte"]
    return (f"co_rgb:{farbe},l_text:{SERIF}_{KOPF_GROESSE}{gewicht}:{_t(text)}"
            f"/fl_layer_apply,g_north_west,x_{RAND},y_{y}")


def folie(f, nr, gesamt):
    t = [f"c_fill,h_{H},w_{B}", f"co_rgb:{FARBE['grund']},e_colorize:100"]
    bild, gross = f.get("bild"), f.get("gross", False)
    if bild:
        groesse = 900 if gross else 820
        t += [f"l_{bild.replace('/', ':')}",
              f"c_fill,h_{groesse},w_{groesse}",
              "e_gradient_fade:symmetric,x_0.3", "e_gradient_fade:symmetric,y_0.3",
              f"fl_layer_apply,g_south_east,x_{-110 if gross else -120},y_40"]
    if f.get("foto"):
        # Stimmungsfoto im unteren Teil, das nach oben weich in den Grund ausläuft
        t += [f"l_{f['foto'].replace('/', ':')}", "c_fill,g_auto,h_1150,w_1080",
              "e_gradient_fade,y_0.45", f"fl_layer_apply,g_south"]
    if f.get("produkte"):
        # Produktbühne: weiße Fläche im unteren Teil (so groß wie die Fotos der
        # anderen Folien), darauf bis zu drei freigestellte Produkte, groß im Dreieck
        t += [f"l_{BASIS.replace('/', ':')}", "c_fill,h_1150,w_1080",
              "co_rgb:efe8e8,e_colorize:100", "e_gradient_fade,y_0.4",
              "fl_layer_apply,g_south"]
        # Hintergrund der Produktfotos ist zartes Grau; die Fläche hat denselben
        # Ton, und weiche Ränder lassen die Fotos darin aufgehen
        plaetze = [("g_south_west", 0, 500, 580, 580),
                   ("g_south_east", 0, 500, 580, 580),
                   ("g_south", 0, 0, 640, 640)]
        p = f["produkte"]
        reihenfolge = [p[0], p[2], p[1]] if len(p) == 3 else p
        for b, (g, x, y, w, h) in zip(reihenfolge, plaetze):
            t += [f"l_{b.replace('/', ':')}", f"c_fill,h_{h},w_{w}",
                  "e_gradient_fade:symmetric,x_0.2", "e_gradient_fade:symmetric,y_0.2",
                  f"fl_layer_apply,{g},x_{x},y_{y}"]
    for i, b in enumerate(f.get("bilder", [])):
        # mehrere Produkte nebeneinander im unteren Bereich
        t += [f"l_{b.replace('/', ':')}", "c_fill,h_460,w_460",
              "e_gradient_fade:symmetric,x_0.25", "e_gradient_fade:symmetric,y_0.25",
              f"fl_layer_apply,g_south_west,x_{-60 + i * 340},y_400"]
    if f.get("ziffer"):
        # große, zarte Ziffer als ruhiges Gestaltungselement unten rechts
        t.append(f"co_rgb:{FARBE['gold']},l_text:{SERIF}_900_bold:{_t(f['ziffer'])},o_14"
                 f"/fl_layer_apply,g_south_east,x_60,y_40")
    # Kopfzeile: Seitenzahl und Kanal, klein in Gold
    t.append(f"co_rgb:{FARBE['gold']},l_text:{SANS}_30_bold_letter_spacing_4:"
             f"{_t(f'{nr:02d} / {gesamt:02d}   ' + _K['absender'].upper())}"
             f"/fl_layer_apply,g_north_west,x_{RAND},y_170")
    y = 280
    for text, stil in f["kopf"]:
        t.append(_zeile(text, stil, y))
        y += ZEILE
    if f.get("text"):
        y += 50
        t.append(f"c_fit,co_rgb:{FARBE['gold']},l_text:{SANS}_44:{_t('—')},w_80"
                 f"/fl_layer_apply,g_north_west,x_{RAND},y_{y}")
        y += 70
        t.append(f"c_fit,co_rgb:{FARBE['text']},l_text:{SANS}_50_line_spacing_14:"
                 f"{_t(f['text'])},w_{820 if not gross else 900}"
                 f"/fl_layer_apply,g_north_west,x_{RAND},y_{y}")
    y_hinweis = 1120 if not f.get("text") else 1060
    if f.get("bilder"):
        y_hinweis = 950
    if f.get("hinweis"):
        t.append(f"c_fit,co_rgb:{FARBE['leise']},l_text:{SANS}_28:{_t(f['hinweis'])},w_560"
                 f"/fl_layer_apply,g_north_west,x_{RAND},y_{y_hinweis}")
    t += [f"c_crop,g_north_west,h_{H},w_{B}", "f_jpg", "q_auto"]
    return f"https://res.cloudinary.com/{CLOUD}/image/upload/{'/'.join(t)}/{BASIS}"


def main(argv):
    if len(argv) != 2:
        sys.exit("Aufruf: python3 folien_edel.py karussell.json")
    folien = json.load(open(argv[1], encoding="utf-8"))["folien"]
    if not 1 <= len(folien) <= 35:
        sys.exit("TikTok erlaubt 1 bis 35 Folien.")
    for i, f in enumerate(folien, 1):
        print(folie(f, i, len(folien)))


if __name__ == "__main__":
    main(sys.argv)
