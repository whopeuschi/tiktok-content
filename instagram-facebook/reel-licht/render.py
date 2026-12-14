#!/usr/bin/env python3
"""HTML-Folien und Animationen mit Playwright + Chromium rendern.

Aufruf:
  python3 render.py bild  vorlage.html ziel.jpg                 ein Standbild 1080 × 1920
  python3 render.py video vorlage.html ziel.mp4 [--sekunden 6] [--fps 30]

Für Videos setzt render.py vor jedem Bild window.__zeit (Sekunden). Die Seite zeichnet
sich daraus selbst (siehe vorlagen/3d.html). So entstehen ruckelfreie, exakt
wiederholbare Animationen. Braucht FFmpeg für Videos.

Browser: Playwright-Chromium (python3 -m playwright install chromium) oder ein
vorhandenes Chrome über die Umgebungsvariable CHROME=/pfad/zu/chrome.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

from _gemeinsam import B, H


def _browser(p):
    pfad = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"]
    try:
        return p.chromium.launch(args=args)
    except Exception:
        if not pfad:
            raise
        return p.chromium.launch(executable_path=pfad, args=args)


def _seite(browser, vorlage):
    seite = browser.new_page(viewport={"width": B, "height": H}, device_scale_factor=1)
    seite.goto(Path(vorlage).resolve().as_uri())
    seite.wait_for_function("window.__bereit === true", timeout=30000)
    return seite


def bild(vorlage, ziel, zeit=0.0):
    with sync_playwright() as p:
        browser = _browser(p)
        seite = _seite(browser, vorlage)
        seite.evaluate(f"window.__setzeZeit && window.__setzeZeit({zeit})")
        seite.screenshot(path=ziel, type="jpeg", quality=92)
        browser.close()
    print(f"fertig: {ziel}")


def video(vorlage, ziel, sekunden=6.0, fps=30):
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        browser = _browser(p)
        seite = _seite(browser, vorlage)
        for i in range(int(sekunden * fps)):
            seite.evaluate(f"window.__setzeZeit({i / fps})")
            seite.screenshot(path=f"{tmp}/f{i:05d}.jpg", type="jpeg", quality=95)
        browser.close()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", f"{tmp}/f%05d.jpg",
                        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-crf", "18", ziel], check=True)
    print(f"fertig: {ziel}")


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = {k: a[i + 1] for i, k in enumerate(a) if k.startswith("--") and i + 1 < len(a)}
    if len(a) >= 3 and a[0] == "bild":
        bild(a[1], a[2], float(opt.get("--zeit", 0)))
    elif len(a) >= 3 and a[0] == "video":
        video(a[1], a[2], float(opt.get("--sekunden", 6)), int(opt.get("--fps", 30)))
    else:
        sys.exit(__doc__)
