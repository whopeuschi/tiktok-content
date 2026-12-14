# Alltagsvideo aus Handyclips (z. B. Morgenroutine)

Zwei Handyclips (Gesicht + Ablauf am Tisch) werden zu ca. 40 s geschnitten:
Einstieg mit offenem Lächeln und Hook-Karte → Ablauf (Faktor 1,25) mit Produktkarten → Abschluss-Clip mit „Fertig“-Karte → Endkarte mit Porträt und Frage.

1. `karten.beispiel.json` nach `karten.json` kopieren und Texte eintragen (lokal lassen).
2. `python3 karten.py karten.json` erzeugt hook.png, p0–p2.png, fertig.png, ende.png.
3. `python3 musik_beschwingt.py` erzeugt `musik3.wav` (112 BPM, D-Dur, ohne Rassel).
4. ffmpeg-Graph: Clips mit `scale=1080:1920,fps=30,eq=brightness=0.03:saturation=1.12:contrast=1.04,colorbalance=rs=0.04:bs=-0.04`, Karten per `overlay=enable='between(t,a,b)'`, `concat`, dann `fps=30,settb=1/30` vor `xfade` zur Endkarte.

Gelernt:
- Erstes Bild prüfen: keine geschlossenen Augen, kein Wegdrehen.
- Karten in Serifenschrift (die Montserrat-Datei rendert dünn), Ziffern in Cormorant sehen wie „I“ aus → keine Nummern.
- Musik: beschwingt, leise, ohne Shaker/Rassel.
- Videos über 3,8 MB: in Teile splitten, in Chrome auf mehrere Datei-Felder laden, im Browser zu einem Blob zusammensetzen, Prüfsumme vergleichen und signiert an Cloudinary schicken.
