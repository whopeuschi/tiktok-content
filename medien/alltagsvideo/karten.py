from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, cv2
W,H=1080,1920
import json, sys
F='fonts/'
TX=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'karten.json'))
INK=(42,36,51); GOLD=(176,138,62); CREAM=(250,246,239)
S=lambda s,w='700-normal': ImageFont.truetype(F+'cg-%s.ttf'%w,s)
M=lambda s: ImageFont.truetype('../vendor/fonts/montserrat.ttf',s)
def box(lines, y=150, name='x'):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=[d.textbbox((0,0),t,font=f) for t,f,c in lines]
    bw=max(b[2]-b[0] for b in ws)+110; bh=sum(f.size*1.22 for t,f,c in lines)+70
    x0=80
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0+6,y+10,x0+bw+6,y+bh+10),36,fill=(0,0,0,70))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(14))); d=ImageDraw.Draw(im)
    d.rounded_rectangle((x0,y,x0+bw,y+bh),36,fill=CREAM+(242,))
    d.rounded_rectangle((x0,y,x0+12,y+bh),6,fill=GOLD+(255,))
    yy=y+30
    for (t,f,c) in lines:
        d.text((x0+60,yy),t,font=f,fill=c+(255,)); yy+=f.size*1.22
    im.save(name+'.png')
box([(TX['hook'][0],S(96,'600-normal'),INK),(TX['hook'][1],S(104),GOLD)],name='hook')
for n,(p,z) in enumerate([(x,str(i+1)) for i,x in enumerate(TX['produkte'])]):
    box([(p,S(88),INK),(TX['produkt_zeile'],S(64,'600-normal'),GOLD)],name=f'p{n}')
box([(TX['fertig'][0],S(92,'600-normal'),INK),(TX['fertig'][1],S(100),GOLD)],name='fertig')
# Endkarte mit hellem Porträt
bg=np.full((H,W,3),CREAM,np.uint8).astype(np.float32)
y=np.linspace(0,1,H)[:,None,None]**1.3
bg=bg*(1-y)+np.array([236,214,170])*y
ph=Image.open('portrait_b.jpg').convert('RGB').crop((40,0,560,561))
top=820; hh=H-top; ww=int(ph.width*hh/ph.height); ph=ph.resize((ww,hh),Image.LANCZOS)
a=np.array(ph).astype(np.float32)
k=np.clip((238-a.min(axis=2))/30,0,1).astype(np.float32)
k=cv2.GaussianBlur(cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),(0,0),3)
m=np.ones((hh,ww),np.float32); m[:280]=(np.linspace(0,1,280)**1.6)[:,None]; m*=k
x0=(W-ww)//2; reg=bg[top:,x0:x0+ww]; bg[top:,x0:x0+ww]=reg*(1-m[...,None])+a*m[...,None]
im=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
d.text((96,200),TX['ende'][0],font=S(110,'300-normal'),fill=INK)
d.text((96,340),TX['ende'][1],font=S(96),fill=INK)
d.text((96,460),TX['ende'][2],font=S(104),fill=GOLD)
d.text((96,620),TX['ende'][3],font=S(60,"600-normal"),fill=INK)
im.save('ende.png')
print('ok')
