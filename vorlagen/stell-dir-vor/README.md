# „Stell dir vor“-Geschichte (Textvideo, ca. 37 s)

Ruhiges Hochformat-Video 1080 × 1920: warmer Verlauf vom Morgen- zum Abendlicht, schwebende Lichtpunkte, Sätze erscheinen nacheinander.

1. Schriften: `cg-*.ttf` aus `medien/vendor/fonts` (woff2 → ttf mit fontTools) in `fonts/` legen.
2. Porträts nur lokal: `portrait_a.jpg` (Anfang), `portrait_b.jpg` (Schluss, heller Studiohintergrund wird ausgeblendet). Nie committen.
3. Sätze in `SZENEN` eintragen: (Text, Dauer, Stil `titel|erz|zitat|frage`, Lichtstimmung 0–1).
4. `python3 musik_ruhig.py` erzeugt `musik.wav`, dann `python3 render.py 15 600 1080` für Probebilder, `python3 render.py` für das Video.

Regeln: erster Satz steht ab Bild 1; Text links ab x 96, rechts mind. 170 px frei; unten ab y 1500 nichts Wichtiges (TikTok-Leiste).
