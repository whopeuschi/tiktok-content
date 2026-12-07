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
    L=(L-L.mean())*0.05+L.mean()   # Kontraste im Hintergrund dämpfen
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
BRILLE=False
def verbessere_alpha(f,a,ges):
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); Hh,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    # 1) dunkle Reste von Pflanze und Wandschatten im Haarrand entfernen
    rand=(a>0.02)&(a<0.985)
    rest=rand&(V<140)&(Hh>=15)&(Hh<=100)
    innen=np.zeros(a.shape,bool)
    if ges is not None:
        gx,gy,gw,gh=[int(v) for v in ges[:4]]
        e=np.zeros(a.shape,np.uint8); cv2.ellipse(e,(gx+gw//2,gy+gh//2),(int(gw*0.62),int(gh*0.75)),0,0,360,1,-1); innen=e>0
    rest=rest|((a>=0.985)&(V<125)&(S>35)&(Hh>=15)&(Hh<=100)&~innen&(np.arange(a.shape[0])[:,None]<(gy+int(1.6*gh) if ges is not None else 1300)))
    rest=cv2.GaussianBlur(rest.astype(np.float32),(0,0),2)
    a=a*(1-0.85*rest)
    # 2) Brille auf dem Kopf zurückholen (abschaltbar)
    if ges is not None and BRILLE:
        x,y,w,h=[int(v) for v in ges[:4]]
        x0,x1=max(x-int(0.2*w),0),min(x+w+int(0.1*w),f.shape[1])
        spalten=a[:,x+w//4:x+3*w//4]>0.5
        zeilen=np.where(spalten.mean(1)>0.3)[0]
        oben=int(zeilen[0]) if len(zeilen) else y-int(0.3*h)
        y0,y1=max(oben-int(0.08*h),0),oben+int(0.12*h)
        m=np.zeros(a.shape,np.float32)
        reg=((V[y0:y1,x0:x1]<105)&(S[y0:y1,x0:x1]<95)).astype(np.uint8)
        reg=cv2.morphologyEx(reg,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(reg)
        keep=np.zeros_like(reg)
        for k in range(1,n):
            bx,by,bw,bh,ar=st[k]
            if by<=1 and bw<0.35*w: continue   # ragt nach oben hinaus: Pflanze
            if ar<25: continue
            keep[lab==k]=1
        # links oben (Pflanzenstamm) abschneiden
        lx=max(x+int(0.12*w)-x0,0); ly=max(oben+int(0.02*h)-y0,0)
        keep[:ly,:lx]=0
        keep[:,:max(x-int(0.1*w)-x0,0)]=0
        n2,lab2,st2,_=cv2.connectedComponentsWithStats(keep)
        if n2>1:
            g=1+int(np.argmax(st2[1:,4])); gx0,gy0,gw0,gh0=st2[g,:4]
            k2=np.zeros_like(keep)
            for k in range(1,n2):
                bx,by,bw,bh,ar=st2[k]
                if k==g or (bx>=gx0-0.03*w and bx+bw<=gx0+gw0+0.03*w and by>=gy0-5 and bh<=gh0*1.1 and bw>=0.6*bh):
                    k2[lab2==k]=1
            keep=k2
        m[y0:y1,x0:x1]=keep
        m=cv2.GaussianBlur(m,(0,0),1.5)
        a=np.maximum(a,m)
    return a
