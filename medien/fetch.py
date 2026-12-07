#!/usr/bin/env python3
"""Modelle und Abhängigkeiten einmalig herunterladen (alles kostenlos, freie Lizenzen).

Aufruf:  python3 fetch.py            Grundausstattung (YuNet, u2net, BiRefNet lite)
         python3 fetch.py --voll     zusätzlich BiRefNet general (beste Qualität, ca. 900 MB)

Lizenzen: YuNet MIT · u2net Apache-2.0 · BiRefNet MIT.
Nicht geladen wird bria-rmbg (gewerblich kostenpflichtig).
"""
import subprocess
import sys
import urllib.request

from _gemeinsam import MODELLE, YUNET, YUNET_URL

MODELLE.mkdir(exist_ok=True)

if not YUNET.exists() or YUNET.stat().st_size < 10_000:
    print("Lade YuNet (Gesichtserkennung) …")
    urllib.request.urlretrieve(YUNET_URL, YUNET)

rembg_modelle = ["u2net", "birefnet-general-lite"]
if "--voll" in sys.argv:
    rembg_modelle.append("birefnet-general")
for name in rembg_modelle:
    print(f"Lade rembg-Modell {name} …")
    subprocess.run([sys.executable, "-c",
                    f"from rembg import new_session; new_session('{name}')"], check=True)

print("Fertig. Browser für render.py: python3 -m playwright install chromium "
      "(oder vorhandenes Chrome nutzen, siehe render.py).")
