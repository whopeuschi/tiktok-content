#!/usr/bin/env python3
"""Material holen: Bild von einer Adresse laden oder Standbilder aus einem Video ziehen.

Aufruf:
  python3 grab.py url  https://beispiel.de/bild.jpg  ziel.jpg
  python3 grab.py frames video.mp4 ordner/ [--fps 1]       ein Bild pro Sekunde
  python3 grab.py frame  video.mp4 3.5 standbild.jpg       Standbild bei 3,5 s
Braucht FFmpeg für die Videobefehle.
"""
import subprocess
import sys
import urllib.request
from pathlib import Path


def url(adresse, ziel):
    anfrage = urllib.request.Request(adresse, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(anfrage, timeout=60) as antwort:
        Path(ziel).write_bytes(antwort.read())
    print(f"gespeichert: {ziel}")


def frames(video, ordner, fps="1"):
    Path(ordner).mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-vf", f"fps={fps}",
                    "-q:v", "2", str(Path(ordner) / "bild-%04d.jpg")], check=True)
    print(f"Standbilder in {ordner}")


def frame(video, sekunde, ziel):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(sekunde), "-i", video,
                    "-frames:v", "1", "-q:v", "2", ziel], check=True)
    print(f"gespeichert: {ziel}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "url":
        url(a[1], a[2])
    elif len(a) >= 3 and a[0] == "frames":
        frames(a[1], a[2], a[a.index("--fps") + 1] if "--fps" in a else "1")
    elif len(a) == 4 and a[0] == "frame":
        frame(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
