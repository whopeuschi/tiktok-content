# Werkzeuge

Alle Werkzeuge hier sind kostenlos und quelloffen.

| Werkzeug | Zweck | Lizenz | Stand |
|---|---|---|---|
| `../karussell/folien_edel.py` | Karussellfolien im Editorial-Design direkt in Cloudinary erzeugen (Hauptweg) | eigen | eingerichtet und getestet |
| `../karussell/folien.py` | einfaches dunkles Foliendesign | eigen | eingerichtet |
| `../freistellen/freistellen.py` | Hintergrund von Fotos entfernen (Freistellen), lokal mit rembg | eigen, nutzt rembg (MIT) und Modell u2net (Apache-2.0) | eingerichtet und getestet |
| `claude-carousel/` | Folien als HTML gestalten und auf abgeschnittenen oder überlappenden Text prüfen | MIT | übernommen, um TikTok 9:16 ergänzt |
| `remotion-3d/` | Vorlage für 3D-Animationen und Videos (Remotion + React Three Fiber + three.js), Ausgabe als MP4 im Hochformat möglich | Vorlage MIT; Remotion selbst für Einzelpersonen und Firmen bis 3 Personen kostenlos | übernommen, noch nicht gerendert |
| `hyperframes/` | Kern-Skills von HyperFrames: Videos und Animationen aus HTML, CSS und JavaScript als MP4 rendern (auch Lottie, three.js, GSAP) | Apache 2.0, gewerblich frei | übernommen |
| `text-to-lottie/` | Skill für Lottie-Animationen (bewegte Grafiken als JSON, z. B. animierte Logos, Linien, Icons) | MIT | übernommen |

## Bewusst nicht übernommen

| Werkzeug | Grund |
|---|---|
| Remotion-Agent-Skills (remotion-dev/skills) | ohne Lizenzangabe im Repository; Installation stattdessen direkt: `npx skills add remotion-dev/skills` |
| rembg-Standardmodell bria-rmbg | Lizenz verlangt für gewerbliche Nutzung eine kostenpflichtige Vereinbarung |
| BiRefNet | sehr gut, braucht aber eine Grafikkarte; u2net reicht für Produktfotos |
| threads-carousel, Open Carrusel, BlackBoxVision | eigene Web-Anwendungen, für den Cloudinary-Weg nicht nötig |
| Polotno | kostenpflichtig |

## Hinweise
- TikTok nimmt bei Fotobeiträgen nur JPEG oder WebP an, keine PNG.
- Freigestellte Bilder (PNG mit transparentem Hintergrund) erst in eine Folie einbauen und als JPEG ausgeben.
- Remotion braucht zum Rendern Node.js und einen Chrome-Browser auf dem Rechner, auf dem gerendert wird.

Quellen: https://github.com/heygen-com/hyperframes · https://github.com/danielgatis/rembg · https://github.com/remotion-dev/template-three · https://github.com/diffusionstudio/lottie · https://github.com/roscodetech/claude-carousel


## Eigene Medien-Werkzeuge

Freistellen, Looks, Textüberlagerung, Qualitätsprüfung und 3D-Rendering liegen in `medien/` (siehe `medien/README.md`).
