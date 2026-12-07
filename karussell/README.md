# Karussell-Folien für TikTok

Kostenloser Weg: Cloudinary setzt den Text selbst auf die Folie. Es entsteht
keine Datei, die erst hochgeladen werden muss; der Link geht direkt an Metricool.

## Ablauf
1. Folientexte in eine JSON-Datei schreiben (Vorlage: `beispiel.json`)
2. `python3 folien.py meine-datei.json`
3. Die ausgegebenen Links in Metricool als Fotobeitrag (TikTok) einplanen

## Feste Vorgaben
- Format 1080 × 1920 (9:16), **JPEG** (TikTok nimmt kein PNG)
- höchstens 35 Folien, empfohlen 5 bis 8
- Farben und Schrift oben in `folien.py` unter `MARKE` (zentral änderbar)
- Seitenzahl und Kanalname oben, weil TikTok unten Bildtext und Buttons zeigt
- Folienaufbau: Hook → Inhalt (eine Aussage pro Folie) → Einladung zum Kommentieren

## Kosten
Nur Cloudinary-Transformationen im kostenlosen Tarif, keine Zusatzdienste.
