# HyperFrames (Skills)

HTML, CSS und JavaScript zu MP4-Videos rendern, gebaut für KI-Agenten wie Claude Code.
Lizenz: Apache 2.0, auch gewerblich frei. Rendern auf dem eigenen Rechner kostet nichts
und setzt kein Wasserzeichen. Quelle: https://github.com/heygen-com/hyperframes

Übernommen: die Kern-Skills `hyperframes`, `hyperframes-cli`, `slideshow`, `media-use`.
Nicht übernommen: `reverse-any-video` und `style-sampling` (brauchen das kostenpflichtige Pro-Abo).

## Nutzung in Claude Code
```bash
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
```
Voraussetzung: Node.js 22.19 oder neuer, FFmpeg. Prüfen mit `npx hyperframes doctor`.
Rendern: `npx hyperframes render --output video.mp4` (Hochformat für TikTok: 1080 × 1920).
