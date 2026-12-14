import numpy as np, wave
SR = 44100; D = 37.5
t = np.arange(int(SR * D)) / SR
out = np.zeros_like(t)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def ton(m, start, dur, vol, att=0.01):
    s = int(start * SR); n = int((dur + 2.5) * SR); tt = np.arange(n) / SR
    f = hz(m)
    w = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (1.2 + k * 0.9)) for k, a in [(1, 1), (2, .35), (3, .12), (4, .05)])
    seg = w * np.minimum(1, tt / att) * vol
    e = min(len(out), s + n)
    if e > s: out[s:e] += seg[:e - s]
def pad(ms, start, dur, vol):
    s = int(start * SR); n = int(dur * SR); tt = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    w = sum(np.sin(2 * np.pi * hz(m) * tt) + .3 * np.sin(2 * np.pi * hz(m) * 2.003 * tt) for m in ms)
    e = min(len(out), s + n)
    if e > s: out[s:e] += (w * env * vol)[:e - s]
akk = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 62]]
L = 4.6
for i in range(9):
    a = akk[i % 4]; st = i * L
    pad(a, st, L + 1.5, 0.025)
    ton(a[0] - 12, st, L, 0.16)
    for j, m in enumerate([a[1] + 12, a[2] + 12, a[3] + 12, a[2] + 12]):
        ton(m, st + 0.6 + j * 1.0, 1.0, 0.07)
for d, g in [(0.083, .35), (0.131, .28), (0.197, .22), (0.281, .15)]:
    k = int(d * SR); out[k:] += out[:-k] * g * 0.5
out *= np.minimum(1, t / 1.5) * np.minimum(1, (D - t) / 3)
out /= np.abs(out).max(); out *= 0.35
st = np.stack([out, np.roll(out, int(.012 * SR))], 1)
with wave.open('musik.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok')
