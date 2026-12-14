# Reel-Vorlage „Licht“ (Instagram und Facebook)

Spirituelle Reels im Hochformat 1080 × 1920: Lichtbilder mit sanfter Kamerafahrt, aufsteigende Lichtfunken,
Text Wort für Wort aus der Unschärfe, Schlusskarte mit rundem Porträt und Logo, leise Musik.

## Ablauf
1. Bilder (9:16, ohne fremde Menschen, ohne Schrift) nach `bilder/` legen, dazu `portrait.jpg` und `logo_t.png` (nur lokal, nie einchecken).
2. `beispiel.json` kopieren und Texte, Bilder, Szenengrenzen anpassen. `|` = Zeilenumbruch, `gold` = hervorgehobene Wörter.
3. `python3 gen.py konfig.json reel.html`
4. Prüfbilder: `python3 render.py bild reel.html probe.jpg --zeit 3.5`
5. Video: `python3 render.py video reel.html stumm.mp4 --sekunden 21 --fps 30`
6. Musik: `python3 musik_klangschale.py` (ruhig) oder `musik_beschwingt.py` (Weihnachten, leicht), danach
   `ffmpeg -i musik.wav -af loudnorm=I=-20:TP=-2 bg.wav` und mit dem Video zusammenführen
   (`-b:v 1150k`, damit die Datei unter 3,8 MB bleibt).

## Feste Regeln (freigegeben)
- Schrift groß für das Handy: Sätze ca. 112 px, Überschriften ca. 128 px, kleine Zeilen 50 px fett.
- Jeder Text auf dunkler, halbtransparenter Fläche mit weichen Rändern, damit er auch auf hellen Bildern lesbar ist.
- Kein Text unten (unterste 22 %) und rechts (rechte 15 %), dort liegen Buttons und Beitragstext.
- Sinnvolle Zeilenumbrüche, keine einzelnen Wörter allein in einer Zeile.
- Musik selbst erzeugt (lizenzfrei), leise im Hintergrund.
- Vor dem Einplanen immer ein fertiges Beispiel zur Freigabe zeigen.
- Beim Einplanen: eigene Texte für Facebook und Instagram, automatische Untertitel aus, richtige Seite prüfen.
