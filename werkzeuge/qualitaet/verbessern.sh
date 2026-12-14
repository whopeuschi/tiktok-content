#!/usr/bin/env bash
# Bild und Ton von Handyclips verbessern, nur mit eingebauten ffmpeg-Filtern (kein Download nötig).
# Aufruf: ./verbessern.sh eingang.mp4 ausgang.mp4 [sprache]
#   sprache = Sprachspur säubern und auf -14 LUFS bringen (für Sprechvideos); ohne = Ton unverändert
set -euo pipefail
IN="$1"; OUT="$2"; MODUS="${3:-}"
TMP=$(mktemp -d)
# 1. Verwacklung messen (Handy freihändig)
ffmpeg -v error -y -i "$IN" -vf "scale=1080:1920,vidstabdetect=shakiness=6:accuracy=12:result=$TMP/t.trf" -f null -
# 2. Ruhigstellen, leicht entrauschen, schärfen, Farbabstufungen glätten, warm und frisch
VF="scale=1080:1920,vidstabtransform=input=$TMP/t.trf:smoothing=20:zoom=3,hqdn3d=1.5:1.5:4:4,cas=0.45,deband,eq=brightness=0.03:saturation=1.12:contrast=1.04,colorbalance=rs=0.04:bs=-0.04,fps=30,format=yuv420p"
if [ "$MODUS" = "sprache" ]; then
  AF="highpass=f=80,afftdn=nr=12:nf=-40,deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=7"
  ffmpeg -v error -y -i "$IN" -vf "$VF" -af "$AF" -c:v libx264 -preset veryfast -crf 19 -c:a aac -b:a 192k -movflags +faststart "$OUT"
else
  ffmpeg -v error -y -i "$IN" -vf "$VF" -c:v libx264 -preset veryfast -crf 19 -c:a copy -movflags +faststart "$OUT"
fi
rm -rf "$TMP"
