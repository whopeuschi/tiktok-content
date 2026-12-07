import numpy as np, cv2
B,H=1080,1920
rng=np.random.default_rng(4)
def hex2bgr(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
# Hintergrund-Grundbild
yy,xx=np.mgrid[0:H,0:B].astype(np.float32)
oben,unten=hex2bgr('#a99079'),hex2bgr('#5e4c40')
g=(yy/H)[...,None]; basis=oben*(1-g)+unten*g
licht=np.exp(-(((xx-860)/520)**2+((yy-420)/560)**2))[...,None]
basis=basis*(1-0.6*licht)+hex2bgr('#e9d3b4')*0.6*licht
licht2=np.exp(-(((xx-540)/600)**2+((yy-900)/700)**2))[...,None]
basis=basis*(1-0.25*licht2)+hex2bgr('#c4a98c')*0.25*licht2
vign=1-0.18*(((xx-540)/760)**2+((yy-900)/1150)**2)[...,None]
basis=np.clip(basis*vign,0,255)
# Bokeh-Ebene (größer, wird langsam verschoben)
BW,BH=B+400,H+400
bok=np.zeros((BH,BW,3),np.float32)
farben=[hex2bgr(c) for c in ('#f3d9a4','#e8c07a','#f7e6c8','#d9a86c','#fff4e2')]
for _ in range(38):
    x,y=rng.uniform(0,BW),rng.uniform(0,BH*0.75); r=rng.uniform(25,95); a=rng.uniform(0.18,0.5)
    c=farben[rng.integers(len(farben))]
    m=np.zeros((BH,BW),np.float32); cv2.circle(m,(int(x),int(y)),int(r),1.0,-1,cv2.LINE_AA)
    bok+= (m*a)[...,None]*c
bok=cv2.GaussianBlur(bok,(0,0),9)
bokA=np.clip(cv2.cvtColor(bok,cv2.COLOR_BGR2GRAY)/255,0,1)
def hintergrund(t):
    dx=int(200+60*np.sin(t*0.07)); dy=int(200-t*2.2)%200+100
    b=bok[dy:dy+H,dx:dx+B]; a=bokA[dy:dy+H,dx:dx+B][...,None]
    out=255-(255-basis)*(255-b*0.45)/255  # Screen: Lichter hellen auf
    return np.clip(out,0,255)
# Grünreste (Pflanze) aus der Maske nehmen
def gruen_weg(fg,pha):
    hsv=cv2.cvtColor(fg,cv2.COLOR_BGR2HSV)
    gr=(((hsv[...,0]>=33)&(hsv[...,0]<=95)&(hsv[...,1]>55))|((hsv[...,0]>=24)&(hsv[...,0]<=100)&(hsv[...,1]>25)&(hsv[...,2]<125))).astype(np.float32)
    gr=cv2.GaussianBlur(gr,(0,0),3)
    return pha*(1-np.clip(gr*1.3,0,1)*(pha<0.995))
# Haut weichzeichnen
_det=None
def gesicht(img):
    global _det
    if _det is None:
        _det=cv2.FaceDetectorYN.create('../modelle/yunet.onnx','',(B,H),0.7)
    kl=cv2.resize(img,(540,960),interpolation=cv2.INTER_AREA)
    _det.setInputSize((540,960)); _,f=_det.detect(kl)
    if f is None: return None
    r=f[0].copy(); r[:14]*=2; return r
def schoen(img,f,staerke=0.72):
    if f is None: return img
    x,y,w,h=[int(v) for v in f[:4]]
    pad=int(0.25*w); x0,y0=max(x-pad,0),max(y-pad,0); x1,y1=min(x+w+pad,B),min(y+h+int(0.35*h),H)
    roi=img[y0:y1,x0:x1].astype(np.float32)
    hh,ww=roi.shape[:2]
    kl=cv2.resize(roi.astype(np.uint8),(ww//2,hh//2),interpolation=cv2.INTER_AREA)
    kl=cv2.bilateralFilter(kl,9,40,5)
    glatt=cv2.resize(kl,(ww,hh),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    glatt=cv2.GaussianBlur(glatt,(0,0),1.2)
    detail=roi-cv2.GaussianBlur(roi,(0,0),3)
    ycc=cv2.cvtColor(roi.astype(np.uint8),cv2.COLOR_BGR2YCrCb)
    haut=((ycc[...,1]>133)&(ycc[...,1]<178)&(ycc[...,2]>80)&(ycc[...,2]<130)).astype(np.float32)
    ell=np.zeros(haut.shape,np.float32)
    cx,cy=x+w/2-x0,y+h*0.52-y0
    cv2.ellipse(ell,(int(cx),int(cy)),(int(w*0.62),int(h*0.72)),0,0,360,1.0,-1)
    m=haut*ell
    lm=f[4:14].reshape(5,2)-[x0,y0]
    for i,(px,py) in enumerate(lm):
        if i in (0,1): cv2.ellipse(m,(int(px),int(py)),(int(w*0.15),int(h*0.07)),0,0,360,0,-1)
    mx,my=(lm[3]+lm[4])/2; cv2.ellipse(m,(int(mx),int(my)),(int(w*0.22),int(h*0.09)),0,0,360,0,-1)
    m=cv2.GaussianBlur(m,(0,0),7)[...,None]*staerke
    neu=glatt+0.3*detail
    neu=neu+(255-neu)*0.03
    neu[...,2]*=1.02
    out=roi*(1-m)+neu*m
    img=img.copy(); img[y0:y1,x0:x1]=np.clip(out,0,255).astype(np.uint8)
    return img
def glow(img):
    f=img.astype(np.float32); kl=cv2.resize(img,(270,480),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(kl,(0,0),3.5),(1080,1920),interpolation=cv2.INTER_LINEAR).astype(np.float32)
    scr=255-(255-f)*(255-b)/255
    out=f*0.94+scr*0.06
    out=(out-128)*1.06+128
    return np.clip(out,0,255).astype(np.uint8)
