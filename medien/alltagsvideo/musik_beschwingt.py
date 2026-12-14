import numpy as np, wave
SR=44100; D=44.0; BPM=112; b=60/BPM
n=int(SR*D); out=np.zeros(n); rng=np.random.default_rng(3)
def hz(m): return 440*2**((m-69)/12)
def add(sig,start,g=1.0):
    s=int(start*SR); e=min(n,s+len(sig))
    if e>s: out[s:e]+=sig[:e-s]*g
def pluck(m,dur,vol):
    t=np.arange(int((dur+0.4)*SR))/SR; f=hz(m)
    w=np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*9)+.25*np.sin(2*np.pi*3*f*t)*np.exp(-t*14)
    return w*np.exp(-t*5.5)*np.minimum(1,t/0.004)*vol
def bell(m,vol):
    t=np.arange(int(1.6*SR))/SR; f=hz(m)
    return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*3)*vol
def kick():
    t=np.arange(int(.25*SR))/SR; f=110*np.exp(-t*18)+45
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
def clap():
    t=np.arange(int(.18*SR))/SR; x=rng.standard_normal(len(t))
    x=np.convolve(x,np.ones(6)/6,'same')-np.convolve(x,np.ones(40)/40,'same')
    return x*np.exp(-t*22)
def shaker():
    t=np.arange(int(.07*SR))/SR; x=rng.standard_normal(len(t)); x=x-np.convolve(x,np.ones(8)/8,'same')
    return x*np.exp(-t*60)
# D-Dur: D A Bm G
akk=[[62,66,69,74],[57,61,64,69],[59,62,66,71],[55,59,62,67]]
bass=[38,33,35,31]
mel=[[78,76,74,76],[73,74,76,73],[74,73,71,74],[71,74,76,79]]
bar=4*b; bars=int(D/bar)+1
for k in range(bars):
    st=k*bar; c=k%4; a=akk[c]
    intro = k<1; outro = st>D-3*bar
    for i in range(8):  # Achtel-Arpeggio
        add(pluck(a[[0,1,2,3,2,1,2,3][i]],b/2,0.10),st+i*b/2)
    for i in range(4):
        add(pluck(bass[c],b*0.9,0.22),st+i*b)
        if not intro:
            if i in (0,2): add(kick(),st+i*b,0.35)
            if i in (1,3): add(clap(),st+i*b,0.07)
    if not intro:
        pass
    if k>=2 and not outro:
        for i,m in enumerate(mel[c]): add(bell(m,0.07),st+i*b)
for dly,g in [(0.09,.25),(0.17,.15)]:
    k=int(dly*SR); out[k:]+=out[:-k]*g
t=np.arange(n)/SR
out*=np.minimum(1,t/0.6)*np.minimum(1,(D-t)/2.5)
out/=np.abs(out).max(); out*=0.5
st=np.stack([out,np.roll(out,int(.008*SR))],1)
with wave.open('musik3.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok')
