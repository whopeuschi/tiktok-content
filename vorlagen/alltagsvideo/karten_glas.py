from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, cv2
W,H=1080,1920
I='/usr/share/fonts/opentype/inter/'
IB=lambda s: ImageFont.truetype(I+'InterDisplay-Bold.otf',s)
IX=lambda s: ImageFont.truetype(I+'InterDisplay-ExtraBold.otf',s)
IS=lambda s: ImageFont.truetype(I+'InterDisplay-SemiBold.otf',s)
IM=lambda s: ImageFont.truetype(I+'InterDisplay-Medium.otf',s)
CI=lambda s: ImageFont.truetype('fonts/cg-400-italic.ttf',s)
GOLD=(244,212,150); WHITE=(255,255,255)
TX=100   # Textbeginn, innerhalb Safe Zone (links >= 65)
def track(d,xy,t,f,fill,sp):
    x,y=xy
    for ch in t: d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)+sp
def glas(name,y0,h,breite):
    m=np.zeros((H,W),np.float32); m[y0:y0+h,:breite]=1
    ramp=np.clip((breite-np.arange(W))/260,0,1)**1.4   # läuft nach rechts weich aus
    m*=ramp[None,:]; m=cv2.GaussianBlur(m,(0,0),24)
    Image.fromarray((m*255).astype(np.uint8)).save(name+'_maske.png'); return m
def text(name,m,zeilen):
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    t=np.zeros((H,W,4),np.uint8); t[...,:3]=255; t[...,3]=(m*26).astype(np.uint8)
    im=Image.alpha_composite(im,Image.fromarray(t))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    for (x,y,s,f,c,kind) in zeilen:
        if kind!='label': sd.text((x,y+3),s,font=f,fill=(0,0,0,140))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(im)
    for (x,y,s,f,c,kind) in zeilen:
        if kind=='label':
            d.ellipse((x,y+8,x+14,y+22),fill=GOLD+(255,)); track(d,(x+28,y),s.upper(),f,c+(255,),5)
        else: d.text((x,y),s,font=f,fill=c+(255,))
    im.save(name+'.png')
# Hook: Suchbegriff groß in den ersten Sekunden
m=glas('hook',200,430,760)
text('hook',m,[(TX,236,'Älterwerden, aber anders',IS(30),GOLD,'label'),
               (TX,282,'Zeile 1',IX(104),WHITE,''),(TX,392,'Suchbegriff',IX(104),WHITE,''),(TX+4,500,'Untertitel',CI(92),GOLD,'')])
for i,p in enumerate(['T8 Extra','T8 Stone','T8 Feel']):
    m=glas(f'p{i}',200,300,560)
    text(f'p{i}',m,[(TX,236,f'Schritt {i+1} von 3',IS(30),GOLD,'label'),(TX,282,p,IB(92),WHITE,''),(TX+2,392,'kommt ins Glas',CI(62),GOLD,'')])
m=glas('fertig',200,300,620)
text('fertig',m,[(TX,236,'Bereit für den Tag',IS(30),GOLD,'label'),(TX,282,'Fertig.',IB(92),WHITE,''),(TX+2,392,'Mein Glas für heute',CI(62),GOLD,'')])
# Endkarte mit Aufforderung
bg=np.zeros((H,W,3),np.float32); y=np.linspace(0,1,H)[:,None,None]
bg[:]=np.array([250,246,239])*(1-y)+np.array([238,220,188])*y
ph=Image.open('portrait_b.jpg').convert('RGB').crop((40,0,560,561))
top=900; hh=H-top; ww=int(ph.width*hh/ph.height); ph=ph.resize((ww,hh),Image.LANCZOS)
a=np.array(ph).astype(np.float32)
k=np.clip((238-a.min(axis=2))/30,0,1).astype(np.float32)
k=cv2.GaussianBlur(cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),(0,0),2)
mm=np.ones((hh,ww),np.float32); mm[:240]=(np.linspace(0,1,240)**1.6)[:,None]; mm*=k
x0=(W-ww)//2; bg[top:,x0:x0+ww]=bg[top:,x0:x0+ww]*(1-mm[...,None])+a*mm[...,None]
im=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
INK=(30,26,38); G2=(176,138,62)
d.ellipse((TX,238,TX+14,252),fill=G2); track(d,(TX+28,230),'UND DU?',IS(32),G2,6)
d.text((TX-4,280),'Wie sieht deine',font=IX(84),fill=INK)
d.text((TX-4,384),'Morgenroutine aus?',font=IX(84),fill=INK)
d.rounded_rectangle((TX,520,TX+640,520+96),48,fill=G2)
d.text((TX+44,520+26),'Schreib es mir in die Kommentare',font=IS(36),fill=(255,255,255))
d.text((TX+2,652),'Folge mir für mehr: Älterwerden, aber anders.',font=IM(34),fill=INK)
im.convert('RGB').save('ende.png')
print('ok')
