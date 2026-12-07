#!/usr/bin/env python3
"""Baut Cloudinary-Links für TikTok-Karussellfolien (1080 x 1920, JPEG).

Kostenlos: nutzt nur Cloudinary-Transformationen im Free-Plan.
Aufruf:  python3 folien.py karussell.json [--html vorschau.html]
Ausgabe: ein Link pro Folie, direkt nutzbar in Metricool.
Seitenzahl und Kanalname stehen oben, weil TikTok unten Bildtext und Buttons
einblendet. Alle Inhalte bleiben im mittleren, sicheren Bereich.

Felder pro Folie in der JSON-Datei:
  titel       (Pflicht)  große Zeile in Gold
  untertitel  (optional) Fließtext in Creme
  bild        (optional) Cloudinary-public_id eines Produktfotos
  hinweis     (optional) kleine Zeile, z. B. Herstellerhinweis
"""
import html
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
BASIS = "samples/paper"          # neutrale Fläche, wird eingefärbt
MARKE = {
    "hintergrund": "1e1b2e",       # tiefes Nachtblau-Violett
    "gold": "c9a24a",              # Akzentgold
    "text": "f5efe3",              # warmes Creme
    "leise": "a79fb8",             # gedämpft für Hinweise
    "schrift": "Montserrat",
    "absender": _K["absender"],
}


def _txt(text: str) -> str:
    # Cloudinary verlangt doppelt kodierte Kommas und Schrägstriche im Text
    t = text.replace(",", "%252C").replace("/", "%252F")
    return quote(t, safe="%")


def textlage(text, groesse, farbe, lage, fett=False, breite=920):
    """lage: z. B. 'g_south,y_1020' (wächst nach oben) oder 'g_north,y_1020' (nach unten)."""
    stil = f"{MARKE['schrift']}_{groesse}{'_bold' if fett else ''}_text_align_center"
    return (f"c_fit,co_rgb:{farbe},l_text:{stil}:{_txt(text)},w_{breite}"
            f"/fl_layer_apply,{lage}")


def folie(titel, untertitel="", nummer=None, gesamt=None, bild=None, hinweis=""):
    teile = ["c_fill,h_1920,w_1080",
             f"co_rgb:{MARKE['hintergrund']},e_colorize:100"]
    if bild:
        # Produktfoto mit runden Ecken und feinem Goldrand im oberen Drittel
        teile.append(f"l_{bild.replace('/', ':')}")
        teile.append(f"bo_4px_solid_rgb:{MARKE['gold']},c_fill,h_820,r_48,w_820")
        teile.append("fl_layer_apply,g_north,y_300")
        teile.append(textlage(titel, 84, MARKE["gold"], "g_north,y_1180", fett=True))
        if untertitel:
            teile.append(textlage(untertitel, 50, MARKE["text"], "g_north,y_1300"))
    else:
        # Titel endet über der Mitte und wächst nach oben, Untertitel beginnt
        # darunter und wächst nach unten: keine Überlappung
        teile.append(textlage(titel, 92, MARKE["gold"],
                              "g_south,y_1020" if untertitel else "g_center", fett=True))
        if untertitel:
            teile.append(textlage(untertitel, 54, MARKE["text"], "g_north,y_1020"))
    if hinweis:
        teile.append(textlage(hinweis, 32, MARKE["leise"], "g_north,y_1540"))
    fuss = MARKE["absender"]
    if nummer and gesamt:
        fuss = f"{nummer} / {gesamt}   ·   {fuss}"
    teile.append(f"co_rgb:{MARKE['gold']},l_text:{MARKE['schrift']}_34:{_txt(fuss)}"
                 f"/fl_layer_apply,g_north,y_170")
    teile += ["f_jpg", "q_auto"]
    return f"https://res.cloudinary.com/{CLOUD}/image/upload/{'/'.join(teile)}/{BASIS}"


def links(daten):
    folien = daten["folien"]
    if not 1 <= len(folien) <= 35:
        sys.exit("TikTok erlaubt 1 bis 35 Folien.")
    return [folie(f["titel"], f.get("untertitel", ""), i, len(folien),
                  f.get("bild"), f.get("hinweis", ""))
            for i, f in enumerate(folien, 1)]


def vorschau(daten, urls, pfad):
    bilder = "\n".join(
        f'<figure><img src="{html.escape(u)}" alt="Folie {i}" loading="lazy">'
        f"<figcaption>Folie {i}</figcaption></figure>" for i, u in enumerate(urls, 1))
    seite = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<title>Vorschau: {html.escape(daten.get('thema', 'Karussell'))}</title>
<style>body{{margin:0;padding:24px;background:#120f1c;color:#f5efe3;font-family:system-ui,sans-serif}}
h1{{font-weight:600;color:#c9a24a}}main{{display:flex;gap:16px;overflow-x:auto;padding-bottom:16px}}
figure{{margin:0;flex:0 0 auto}}img{{height:640px;aspect-ratio:9/16;border-radius:14px;display:block}}
figcaption{{text-align:center;font-size:13px;opacity:.7;margin-top:6px}}</style></head>
<body><h1>{html.escape(daten.get('thema', 'Karussell'))}</h1><main>{bilder}</main></body></html>"""
    open(pfad, "w", encoding="utf-8").write(seite)


def main(argv):
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != "--html"):
        sys.exit("Aufruf: python3 folien.py karussell.json [--html vorschau.html]")
    daten = json.load(open(argv[1], encoding="utf-8"))
    urls = links(daten)
    print("\n".join(urls))
    if len(argv) == 4:
        vorschau(daten, urls, argv[3])


if __name__ == "__main__":
    main(sys.argv)
