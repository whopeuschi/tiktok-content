# Sprechvideo aufwerten (Selfie-Video für TikTok)

Ablauf, Reihenfolge der Skripte (im Arbeitsordner mit `roh.mp4`):

1. Transkript mit Wortzeiten: faster-whisper (Modell `whisper-small` als CTranslate2 int8 in `../modelle/whisper-small`) → `transkript.json`
2. `schnitt.py`: Abschnitte festlegen (Wortnummern + Zoom), Pausen raus, Farbkorrektur, Teile einzeln rendern, zusammenfügen → `basis.mp4`
3. `render_neu.py` mit `look.py`: Hintergrund ersetzen (RobustVideoMatting `rvm_resnet50_fp32.onnx`, GPL-3.0, nur als Werkzeug), Pflanzenreste aus der Maske nehmen, sanfte Hautretusche, ruhiger, gleichmäßig ausgeleuchteter Studio-Hintergrund ohne dunkle Ränder, langsamer Zoom → `neu-video.mp4` (ca. 1 s pro Bild auf 2 Kernen)
4. Ton: highpass, arnndn (RNNoise-Modell `bd.rnnn`), EQ, De-Esser, Kompressor, loudnorm −14 LUFS → `ton-neu.m4a`
5. `overlays.py`: Einblendkarten (PNG) und Untertitel (`untertitel.ass`, Wort für Wort hervorgehoben, Pop-Effekt)
6. `komposit.py`: alles zusammen, Karten gleiten von links ein

Modelle (alle kostenlos): YuNet (MIT), RobustVideoMatting (GPL-3.0), RNNoise-Modelle (BSD), Whisper small (MIT).
Texte der Einblendungen in `overlays.py` je Video anpassen. Rechtlich: Retusche dezent halten, keine Wirkung von Produkten vortäuschen.

Untertitel: Montserrat Bold 74 px auf halbtransparentem dunklem Kasten, aktuelles Wort in hellem Gold. Gut lesbar auf jedem Hintergrund.
