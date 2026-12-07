import numpy as np, cv2
def hex2bgr(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
def hintergrund(f,a,ton,mix=0.8,hell=1.0,sigma=44):
    w=(1-a).astype(np.float32)
    w=cv2.erode(w,np.ones((9,9),np.uint8))  # Personenrand nicht ins Weichzeichnen ziehen
    kl=lambda x: cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA)
    fs=kl(f.astype(np.float32)*w[...,None]); ws=kl(w)
    bl=cv2.GaussianBlur(fs,(0,0),sigma/4); bw=cv2.GaussianBlur(ws,(0,0),sigma/4)[...,None]
    bg=bl/np.maximum(bw,1e-3)
    bg=cv2.resize(bg,(1080,1920),interpolation=cv2.INTER_CUBIC)
    L=cv2.cvtColor(np.clip(bg,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    L=(L-L.mean())*0.22+L.mean()   # Kontraste im Hintergrund dämpfen
    get=hex2bgr(ton)*(L/ max(L.mean(),1))[...,None]*hell
    out=bg*(1-mix)+get*mix
    return np.clip(out,0,255)
def zusammen(f,a,bg):
    a3=cv2.GaussianBlur(a,(0,0),1.2)[...,None]
    return np.clip(f*a3+bg*(1-a3),0,255).astype(np.uint8)
def guided(I,p,r=12,eps=1e-3):
    I=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    box=lambda x: cv2.boxFilter(x,-1,(r,r))
    mI,mp=box(I),box(p); cov=box(I*p)-mI*mp; var=box(I*I)-mI*mI
    a=cov/(var+eps); b=mp-a*mI
    return np.clip(box(a)*I+box(b),0,1)
