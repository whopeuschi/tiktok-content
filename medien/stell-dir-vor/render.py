import numpy as np, cv2, subprocess, math, random, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FADE = 0.8
F = 'fonts/'  # Cormorant-Garamond-TTFs (aus medien/vendor/fonts umgewandelt)
serif = lambda s, w='600-normal': ImageFont.truetype(F + 'cg-%s.ttf' % w, s)
ital = lambda s: ImageFont.truetype(F + 'cg-400-italic.ttf', s)
INK = (42, 36, 51); GOLD = (176, 138, 62); SOFT = (74, 67, 86)

SZENEN = [
    ("Stell dir vor,\ndu triffst dich selbst\nmit 80.", 4.0, "titel", 0.0),
    ("Sie sitzt dir gegenüber,\nvor sich eine warme\nTasse Tee, und schaut\ndich lange an.", 4.6, "erz", 0.12),
    ("Dann sagt sie:\n„Du machst dir so viele\nGedanken darüber, was\nandere von dir denken.“", 5.0, "zitat", 0.25),
    ("„Hör auf, dich für später\naufzusparen.\nSpäter ist jetzt.“", 4.4, "zitat", 0.4),
    ("„Geh öfter raus, schlaf,\nwenn du müde bist, und\nsag Nein, wenn dir etwas\nnicht guttut.“", 5.0, "zitat", 0.55),
    ("„Und sei ein bisschen\nstolzer auf dich.\nDu hast schon so\nviel geschafft.“", 4.6, "zitat", 0.7),
    ("Dann lächelt sie,\nweil sie weiß, dass du\nheute damit anfangen\nkannst.", 4.4, "erz", 0.85),
    ("Was würde dein Ich\nmit 80 dir sagen?\nSchreib es mir\nin die Kommentare.", 4.8, "frage", 1.0),
]
# Szene: (Foto, Ausschnitt, Oberkante)
# Porträts liegen nur lokal (nie ins Repository): portrait_a.jpg (Anfang), portrait_b.jpg (Schluss)
FOTO = {0: ('portrait_a.jpg', (208, 0, 872, 800), 700),
        7: ('portrait_b.jpg', (40, 0, 560, 561), 860)}

def farben(t):
    oben = np.array([250, 246, 239]) * (1 - t) + np.array([246, 228, 214]) * t
    unten = np.array([232, 200, 140]) * (1 - t) + np.array([222, 150, 108]) * t
    licht = np.array([255, 236, 190]) * (1 - t) + np.array([255, 205, 150]) * t
    return oben, unten, licht

def hintergrund(t):
    oben, unten, licht = farben(t)
    y = np.linspace(0, 1, H)[:, None, None] ** 1.3
    g = np.repeat(oben * (1 - y) + unten * y, W, axis=1)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4]
    sy = 0.72 + 0.12 * t
    d = np.sqrt((xx - W * 0.7 / 4) ** 2 + (yy - H * sy / 4) ** 2) / (W / 4)
    glow = np.clip(1 - d / 0.95, 0, 1) ** 1.6 * 0.8
    glow = cv2.resize(glow.astype(np.float32), (W, H))[..., None]
    g = g * (1 - glow) + licht * glow
    return np.clip(g, 0, 255).astype(np.uint8)[..., ::-1].copy()

def mit_foto(bg, pfad, box, top):
    ph = Image.open(pfad).convert('RGB').crop(box)
    hh = H - top; ww = int(ph.width * hh / ph.height)
    ph = ph.resize((ww, hh), Image.LANCZOS)
    a = np.array(ph)[..., ::-1].astype(np.float32)
    m = np.ones((hh, ww), np.float32)
    f = 280; m[:f] = (np.linspace(0, 1, f) ** 1.6)[:, None]
    if 'portrait_b' in pfad:
        # heller Studiohintergrund wird durchsichtig, nur die Person bleibt
        hell = a.min(axis=2)
        k = np.clip((238 - hell) / 30, 0, 1).astype(np.float32)
        k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        m *= cv2.GaussianBlur(k, (0, 0), 3)
    if ww < W:
        e = 160; r = np.linspace(0, 1, e)
        m[:, :e] *= r; m[:, -e:] *= r[::-1]
    x0 = (W - ww) // 2
    out = bg.astype(np.float32).copy()
    xa = max(0, x0); n = min(W, ww); sx = max(0, -x0)
    reg = out[top:, xa:xa + n]
    aa = a[:, sx:sx + n]; mm = m[:, sx:sx + n][..., None]
    out[top:, xa:xa + n] = reg * (1 - mm) + aa * mm
    return np.clip(out, 0, 255).astype(np.uint8)

def textebene(text, stil, y):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 96; zeilen = text.split('\n')
    if stil == 'titel':
        f = serif(104, '300-normal'); fb = serif(150, '700-normal')
        for i, z in enumerate(zeilen):
            last = i == len(zeilen) - 1
            d.text((x, y), z, font=fb if last else f, fill=(GOLD if last else INK) + (255,)); y += 142
    elif stil in ('zitat', 'erz'):
        f = ital(88) if stil == 'zitat' else serif(88, '600-normal')
        for z in zeilen:
            d.text((x, y), z, font=f, fill=INK + (255,)); y += 112
        d.line((x, y + 40, x + 90, y + 40), fill=GOLD + (255,), width=4)
    else:
        f1 = serif(98, '700-normal'); f2 = serif(82, '600-normal')
        for i, z in enumerate(zeilen):
            if i < 2:
                d.text((x, y), z, font=f1, fill=(GOLD if i == 1 else INK) + (255,)); y += 124
            else:
                if i == 2: y += 40
                d.text((x, y), z, font=f2, fill=SOFT + (255,)); y += 96
    a = np.array(im)
    return a[..., :3][..., ::-1].astype(np.float32), a[..., 3:4].astype(np.float32) / 255

random.seed(7)
PART = [(random.uniform(0, W), random.uniform(0, H), random.uniform(10, 38),
         random.uniform(-6, 6), random.uniform(-22, -8), random.uniform(0.25, 0.6),
         random.uniform(0, 6.28)) for _ in range(46)]

def lichtpunkte(ts):
    s = np.zeros((H // 4, W // 4), np.float32)
    for (x0, y0, r, vx, vy, a, ph) in PART:
        x = (x0 + vx * ts) % W; y = (y0 + vy * ts) % H
        cv2.circle(s, (int(x / 4), int(y / 4)), max(1, int(r / 4)), a * (0.6 + 0.4 * math.sin(ts * 0.9 + ph)), -1, cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), 2.2), (W, H))[..., None]

bgs = [hintergrund(s[3]) for s in SZENEN]
for i, (p, b, top) in FOTO.items():
    bgs[i] = mit_foto(bgs[i], p, b, top)
txt = [textebene(s[0], s[2], 230 if i in FOTO else 620) for i, s in enumerate(SZENEN)]
starts = np.cumsum([0] + [s[1] for s in SZENEN])
dauer = starts[-1]; n = int(round(dauer * FPS))

def szene_bild(i, tl, tg):
    bg = bgs[i].astype(np.float32)
    if i not in FOTO:
        z = 1 + 0.04 * (tl / SZENEN[i][1])
        M = cv2.getRotationMatrix2D((W * 0.7, H * 0.78), 0, z)
        bg = cv2.warpAffine(bg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    _, _, licht = farben(SZENEN[i][3])
    m = lichtpunkte(tg) * (0.5 if i in FOTO else 1)
    bg = bg * (1 - m) + np.array(licht[::-1], np.float32) * m
    rgb, al = txt[i]
    k = 1.0 if i == 0 else min(1, max(0, (tl - 0.25) / 0.9))
    k = k * k * (3 - 2 * k)
    dy = int((1 - k) * 24)
    if dy: rgb = np.roll(rgb, dy, axis=0); al = np.roll(al, dy, axis=0)
    a = al * k
    return bg * (1 - a) + rgb * a

only = set(int(a) for a in sys.argv[1:])
p = None if only else subprocess.Popen(
    ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
     '-i', '-', '-i', 'musik.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', 'ich80_tmp.mp4'], stdin=subprocess.PIPE)
for f in (sorted(only) if only else range(n)):
    t = f / FPS
    i = min(int(np.searchsorted(starts, t, side='right') - 1), len(SZENEN) - 1)
    tl = t - starts[i]
    fr = szene_bild(i, tl, t)
    rest = SZENEN[i][1] - tl
    if rest < FADE and i + 1 < len(SZENEN):
        w = 1 - rest / FADE
        fr = fr * (1 - w) + szene_bild(i + 1, 0, t) * w
    out = np.clip(fr, 0, 255).astype(np.uint8)
    if only: cv2.imwrite(f'probe_{f}.jpg', out)
    else: p.stdin.write(out.tobytes())
if p:
    p.stdin.close(); p.wait()
    import os; os.replace('ich80_tmp.mp4', 'ich80.mp4')
print('fertig', dauer)
