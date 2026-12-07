#!/usr/bin/env python3
"""Freistellen (Hintergrund entfernen) – kostenlos und lokal mit rembg.

Installation (einmalig):  pip install "rembg[cpu,cli]"
Aufruf:  python3 freistellen.py eingabe.jpg [ausgabe.png]
         python3 freistellen.py ordner/          (alle Bilder im Ordner)

Modell: u2net (Apache-2.0, auch gewerblich frei). NICHT das rembg-Standardmodell
bria-rmbg verwenden: dessen Lizenz verlangt für gewerbliche Nutzung eine
kostenpflichtige Vereinbarung.
"""
import sys
from pathlib import Path

from rembg import new_session, remove

MODELL = "u2net"
ENDUNGEN = {".jpg", ".jpeg", ".png", ".webp"}


def freistellen(quelle: Path, ziel: Path, sitzung) -> None:
    ziel.write_bytes(remove(quelle.read_bytes(), session=sitzung, post_process_mask=True))
    print(f"fertig: {ziel}")


def main(argv):
    if len(argv) not in (2, 3):
        sys.exit(__doc__)
    quelle = Path(argv[1])
    sitzung = new_session(MODELL)
    if quelle.is_dir():
        for datei in sorted(quelle.iterdir()):
            if datei.suffix.lower() in ENDUNGEN and not datei.stem.endswith("-frei"):
                freistellen(datei, datei.with_name(datei.stem + "-frei.png"), sitzung)
    else:
        ziel = Path(argv[2]) if len(argv) == 3 else quelle.with_name(quelle.stem + "-frei.png")
        freistellen(quelle, ziel, sitzung)


if __name__ == "__main__":
    main(sys.argv)
