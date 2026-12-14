import numpy as np, wave
SR=44100; BPM=104; beat=60/BPM; DUR=22.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
def f(m): return 440*2**((m-69)/12)
def env(n,a=0.005,d=0.6):
    t=np.arange(n)/SR; e=np.minimum(t/a,1)*np.exp(-t/d); return e
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR); j=min(N,i+len(sig)); 
    if i>=N: return
    s=sig[:j-i]*gain; L[i:j]+=s*(1-pan)/1; R[i:j]+=s*(1+pan)/1
def bell(m,dur=1.6,d=0.55):
    n=int(SR*dur); t=np.arange(n)/SR; fr=f(m)
    s=(np.sin(2*np.pi*fr*t)+0.35*np.sin(2*np.pi*2*fr*t)*np.exp(-t*3)+0.12*np.sin(2*np.pi*3.01*fr*t)*np.exp(-t*6))
    return s*env(n,0.004,d)
def pluck(m,dur=0.9):
    n=int(SR*dur); t=np.arange(n)/SR; fr=f(m)
    s=sum((0.6**k)*np.sin(2*np.pi*fr*(k+1)*t) for k in range(5))
    return s*env(n,0.003,0.28)
def pad(ms,dur):
    n=int(SR*dur); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f(m)*t+0.3*np.sin(2*np.pi*0.2*t)) + 0.5*np.sin(2*np.pi*f(m)*1.003*t) for m in ms)
    a=np.minimum(t/0.4,1)*np.minimum((dur-t)/0.5,1); return s*np.clip(a,0,1)
rng=np.random.default_rng(3)
def shaker(dur=0.08):
    n=int(SR*dur); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x]))  # hi-pass
    return x*env(n,0.002,0.025)
# Progression D - A - Bm - G (2 bars each = 8 beats? use 1 bar = 4 beats per chord)
chords=[[62,66,69],[57,61,64],[59,62,66],[55,59,62]]
bass=[50,45,47,43]
mel=[ # per bar: (beat, midi, len)
 [(0,74,1),(1,76,0.5),(1.5,78,0.5),(2,76,1),(3,73,1)],
 [(0,73,1.5),(1.5,71,0.5),(2,69,1),(3,71,1)],
 [(0,74,1),(1,73,0.5),(1.5,71,0.5),(2,69,1.5),(3.5,66,0.5)],
 [(0,67,1),(1,69,1),(2,71,1),(3,69,1)],
]
bar=4*beat; t=0.0; k=0
while t<DUR:
    c=k%4
    add(pad(chords[c],bar+0.3),t,0,0.045)
    for b in range(4):
        add(pluck(bass[c]-12+12,0.7),t+b*beat,0,0.18 if b%2==0 else 0.10)
        # arpeggio eighths
        for h in range(2):
            m=chords[c][(b*2+h)%3]+12
            add(pluck(m,0.5),t+b*beat+h*beat/2,0.35 if h else -0.35,0.07)
        # shaker on offbeats
        add(shaker(),t+b*beat+beat/2,0.2,0.05); add(shaker(),t+b*beat+beat*0.75,-0.2,0.025)
    if k>=1:  # melody enters from bar 2
        for (bb,m,ln) in mel[c]:
            add(bell(m,1.8,0.5+0.3*ln),t+bb*beat,-0.1,0.16)
    t+=bar; k+=1
mix=np.stack([L,R],1)
# soft reverb-ish: add delayed copies
for dl,g in [(0.11,0.25),(0.23,0.15),(0.37,0.08)]:
    d=int(dl*SR); mix[d:]+=mix[:-d]*g
tt=np.arange(N)/SR
fade=np.minimum(tt/0.6,1)*np.clip((DUR-tt)/2.0,0,1)
mix*=fade[:,None]
mix/=np.abs(mix).max(); mix*=0.85
with wave.open('musik.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
print('ok')
