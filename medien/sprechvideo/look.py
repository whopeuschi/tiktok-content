import numpy as np, cv2
B,H=1080,1920
rng=np.random.default_rng(4)
def hex2bgr(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
# Hintergrund: ruhiges, gleichmäßig ausgeleuchtetes Studio (ohne dunkle Ränder)
yy,xx=np.mgrid[0:H,0:B].astype(np.float32)
oben,unten=hex2bgr('#e4d9cb'),hex2bgr('#d3c4b1')
g=(yy/H)[...,None]; basis=oben*(1-g)+unten*g
halo=np.exp(-(((xx-540)/700)**2+((yy-820)/900)**2))[...,None]
basis=basis*(1-0.45*halo)+hex2bgr('#efe7dc')*0.45*halo
basis=np.clip(basis+rng.normal(0,1.2,basis.shape).astype(np.float32),0,255)
def hintergrund(t):
    return basis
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
