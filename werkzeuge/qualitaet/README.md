# Qualität von Handyclips

`verbessern.sh` nutzt nur eingebaute ffmpeg-Filter:
- vidstabdetect/vidstabtransform: ruhigeres Bild bei freihändigen Aufnahmen (Test: ca. 18 % weniger Wackeln)
- hqdn3d: leichtes Entrauschen, cas: Kontrast-Schärfung, deband: weiche Farbverläufe
- Sprache: Hochpass, afftdn-Rauschminderung, De-Esser, Kompressor, loudnorm auf -14 LUFS

Externe Werkzeuge (z. B. DeepFilterNet für Sprache, Real-ESRGAN zum Hochskalieren, auto-editor für Pausenschnitt) nur nach ausdrücklicher Freigabe herunterladen.
