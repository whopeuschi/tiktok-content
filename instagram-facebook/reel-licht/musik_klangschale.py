import numpy as np, wave
SR=44100; DUR=21.0; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
t_all=np.arange(N)/SR
def f(m): return 440*2**((m-69)/12)
def add(sig,start,pan=0,g=1):
    i=int(start*SR); j=min(N,i+len(sig)); s=sig[:j-i]*g; L[i:j]+=s*(1-pan); R[i:j]+=s*(1+pan)
def bowl(fr,dur=9):
    n=int(SR*dur); t=np.arange(n)/SR
    parts=[(1,1,0.9),(2.71,0.45,1.6),(5.2,0.2,2.6),(1.003,0.6,1.0)]
    s=sum(a*np.sin(2*np.pi*fr*r*t+0.8*np.sin(2*np.pi*3.1*t))*np.exp(-t/(dur/d)) for r,a,d in parts)
    s*=(1+0.15*np.sin(2*np.pi*4.2*t)); att=np.minimum(t/0.01,1); return s*att
def pad(ms,dur):
    n=int(SR*dur); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f(m)*t)+0.5*np.sin(2*np.pi*f(m)*1.004*t)+0.25*np.sin(2*np.pi*f(m)*2*t) for m in ms)
    a=np.clip(np.minimum(t/2.0,(dur-t)/2.0),0,1); return s*a
def chime(m):
    n=int(SR*2.5); t=np.arange(n)/SR; fr=f(m)
    return (np.sin(2*np.pi*fr*t)+0.3*np.sin(2*np.pi*2.01*fr*t)*np.exp(-t*4))*np.exp(-t/0.9)*np.minimum(t/0.003,1)
# Pad chords (D major / sus feel), changing every ~5s
for st,ch in [(0,[50,57,62,66]),(5,[47,54,59,62]),(10,[43,50,55,59]),(15,[45,52,57,61,64])]:
    add(pad(ch,6.5),st,0,0.05)
add(bowl(f(62)/2*1.0,10),0.0,0,0.35); add(bowl(f(57)/2*1.0,10),9.6,0.1,0.30); add(bowl(f(62)/2,8),14.6,-0.1,0.33)
mel=[(1.2,74),(2.4,76),(3.6,78),(6.0,76),(7.2,74),(8.4,71),(10.8,74),(12.0,78),(13.2,81),(16.0,78),(17.2,76),(18.4,74)]
for tt,m in mel: add(chime(m),tt,0.3 if m%2 else -0.3,0.10)
mix=np.stack([L,R],1)
for dl,g in [(0.17,0.3),(0.33,0.2),(0.51,0.12),(0.79,0.07)]:
    d=int(dl*SR); mix[d:]+=mix[:-d]*g*np.array([1,0.9])
fade=np.minimum(t_all/1.0,1)*np.clip((DUR-t_all)/2.5,0,1); mix*=fade[:,None]
mix/=np.abs(mix).max(); mix*=0.85
with wave.open('klang.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
print('ok')
