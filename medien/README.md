# Medien-Werkzeuge für TikTok

Alle Werkzeuge sind kostenlos und laufen lokal. Ausgabe immer 1080x1920.

| Skript | Zweck |
|---|---|
| `fetch.py` | Lädt Modelle nach `modelle/` (YuNet, rembg u2net, BiRefNet lite; `--voll` auch BiRefNet general) |
| `grab.py` | Bild von URL holen (`url`), Einzelbilder aus Video (`frames`, `frame`) |
| `cutout.py` | Freistellen mit rembg: `u2net` (Standard), `lite`, `birefnet`, `farbe`; mit Cleanup (Kleinteile weg, Löcher füllen, weiche Kante); `--hintergrund HEX` ergibt JPEG |
| `grade.py` | Farblooks: warm, sanft, kuehl, kontrast, gold; Stärke und Vignette; Datei oder Ordner |
| `tiktok_overlay.py` | Textüberlagerung in den sicheren Zonen (Stil kasten, kontur, schlicht) |
| `qa.py` | Prüft Format, Größe, Auflösung, Schärfe, Helligkeit, Gesichter in TikTok-Zonen, Anzahl ≤35 |
| `vision_hq.py` | Kontrollbilder: `bogen` (Übersicht), `zoom` (Kacheln), `zonen` (TikTok-Bereiche rot) |
| `render.py` | HTML-Vorlagen mit Playwright + Chromium rendern: `bild` oder `video` (MP4) |
| `vorlagen/3d.html` | three.js-Vorlage mit animiertem 3D-Objekt |

## Einrichtung

```bash
pip install -r requirements.txt
python3 -m playwright install chromium   # oder vorhandenes Chrome über CHROME=/pfad
python3 fetch.py
```

Zusätzlich nötig: `ffmpeg`.

## Lizenzen und Hinweise

- rembg: MIT; Modell u2net: Apache-2.0; BiRefNet: MIT
- YuNet (OpenCV Zoo): MIT
- three.js: MIT (liegt in `vendor/three/`)
- Playwright: Apache-2.0
- BiRefNet braucht etwa 8 GB Arbeitsspeicher. Auf schwachen Rechnern bei `u2net` bleiben.
- Das Modell bria-rmbg wird bewusst nicht verwendet, weil es für kommerzielle Nutzung kostenpflichtig ist.
- Freigestellte PNGs vor dem Hochladen mit `--hintergrund` als JPEG speichern, TikTok nimmt nur JPEG oder WebP.

## Produkt-Animation

`vorlagen/produkt-animation.html`: 20 Sekunden, schwebende Produktflasche, goldene Ringe, Goldfunken, vier Textabschnitte. Rendern mit
`python3 render.py video vorlagen/produkt-animation.html ziel.mp4 --sekunden 20`.
Schriften (Cormorant Garamond, Montserrat, beide SIL Open Font License) liegen in `vendor/fonts/`.
