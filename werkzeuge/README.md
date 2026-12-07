# Werkzeuge

Alle Werkzeuge hier sind kostenlos und quelloffen.

| Werkzeug | Zweck | Lizenz | Stand |
|---|---|---|---|
| `../karussell/folien.py` | Karussellfolien direkt in Cloudinary erzeugen (Hauptweg) | eigen | eingerichtet |
| `claude-carousel/` | Folien als HTML gestalten, als Bild ausgeben und vorher auf abgeschnittenen, überlappenden oder schlecht lesbaren Text prüfen | MIT (Roscoe Kerby) | übernommen, um TikTok 9:16 ergänzt |

## Bewusst nicht übernommen

| Werkzeug | Grund |
|---|---|
| threads-carousel-claude-skill | eigene Web-Anwendung (Next.js); der Folienaufbau ist in `karussell/` schon abgebildet |
| Open Carrusel, BlackBoxVision | laufen lokal auf dem eigenen Computer, für den Cloudinary-Weg nicht nötig |
| Remotion | erst sinnvoll, wenn Videos mit Texteinblendungen programmiert werden sollen (für Einzelpersonen kostenlos) |
| Polotno | kostenpflichtig |
| Three.js | für ruhige Karussellfolien nicht nötig |

## Hinweis zu claude-carousel
Gibt standardmäßig PNG aus. TikTok nimmt nur JPEG oder WebP an, deshalb vor dem
Einplanen umwandeln. Quelle: https://github.com/roscodetech/claude-carousel
