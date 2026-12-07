import json, re
from playwright.sync_api import sync_playwright
segs=json.load(open('segmente.json'))
T=json.load(open('transkript.json')); W=[list(w) for s in T for w in s['w']]
def neu(t):
    for g in segs:
        if g['s']-0.01<=t<=g['e']+0.01: return round(g['neu']+t-g['s'],3)
    raise ValueError(t)
ENDE=round(segs[-1]['neu']+segs[-1]['e']-segs[-1]['s'],3)
CSS='''@font-face{font-family:Corm;src:url(fonts/cormorant-garamond-latin-300-normal.woff2);font-weight:300}
@font-face{font-family:Corm;src:url(fonts/cormorant-garamond-latin-600-normal.woff2);font-weight:600}
@font-face{font-family:Mont;src:url(fonts/montserrat.ttf);font-weight:100 900}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.k{position:absolute;left:70px;top:178px;max-width:800px;background:rgba(255,251,245,.9);border:2px solid rgba(176,138,62,.55);border-radius:34px;padding:30px 40px;box-shadow:0 20px 50px rgba(42,36,51,.3)}
.l{font:300 72px/1.02 Corm;color:#2a2433}.g{font:600 72px/1.02 Corm;color:#b08a3e}
.m{font:600 26px Mont;letter-spacing:.3em;color:#b08a3e}.t{font:500 34px/1.35 Mont;color:#4a4356}
.reihe{display:flex;gap:12px;position:absolute;left:70px;top:190px}
.chip{background:rgba(255,251,245,.9);border:2px solid rgba(176,138,62,.55);border-radius:40px;padding:14px 24px;font:600 32px Mont;color:#2a2433;box-shadow:0 12px 30px rgba(42,36,51,.22)}
.p{display:flex;gap:18px;align-items:baseline;font:500 38px/1.3 Mont;color:#2a2433;margin-top:12px}.p i{width:14px;height:14px;border-radius:50%;background:#b08a3e;flex:none;transform:translateY(-5px)}'''
ZUST={}
ZUST['hook']=['<div class="k"><div class="l">Hier starte ich</div><div class="g">hier etwas Neues</div></div>']
ZUST['vilavi']=['<div class="k" style="display:flex;gap:30px;align-items:center"><img src="flasche.png" style="height:210px"><div><div class="m">VILAVI</div><div class="l" style="font-size:58px;margin-top:10px">Produkte, die ich</div><div class="g" style="font-size:58px">selbst nutze</div></div></div>']
ch=['🥗 Ernährung','🚶‍♀️ Bewegung','🌙 Schlaf']
ZUST['chips']=['<div class="reihe">'+''.join(f'<div class="chip">{c}</div>' for c in ch[:n])+'</div>' for n in (1,2,3)]
it=['Mein Alltag','Produkte, die ich selbst nutze','Etwas Eigenes aufbauen ab 60']
ZUST['neu']=['<div class="k"><div class="m">NEU AUF DIESEM KANAL</div>'+''.join(f'<div class="p"><i></i>{x}</div>' for x in it[:n])+'</div>' for n in range(4)]
ZUST['cta']=['<div class="k"><div class="g">Wie alt bist du?</div><div class="t" style="margin-top:10px">Schreib es mir in die Kommentare 💬</div></div>']
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    for k,lst in ZUST.items():
        for i,h in enumerate(lst):
            open('ov.html','w').write(f'<html><head><meta charset=utf-8><style>{CSS}</style></head><body>{h}</body></html>')
            pg.goto('file://"+__import__("os").path.abspath("ov.html")+"'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=f'ov_{k}{i}.png',omit_background=True)
    b.close()
# Zeitplan: (datei, start, ende)
plan=[]
def kette(k,zeiten,ende):
    for i,t in enumerate(zeiten):
        plan.append((f'ov_{k}{i}.png',t,zeiten[i+1] if i+1<len(zeiten) else ende, i==0, i==len(zeiten)-1))
kette('hook',[0.0],neu(4.72)+0.2)
kette('vilavi',[neu(30.5)],neu(38.92)+0.3)
kette('chips',[neu(40.96),neu(42.02),neu(43.82)],neu(44.24)+1.0)
kette('neu',[neu(51.0),neu(55.0),neu(57.78),neu(63.68)],neu(64.98)+0.3)
kette('cta',[neu(67.4)],ENDE)
json.dump(plan,open('plan.json','w'),indent=1)
# Untertitel
fix={'Villavi':'VILAVI'}
woerter=[]
for g in segs:
    for i in range(g['a'],g['b']+1):
        a,e,t=W[i]; t=t.strip()
        for f,r in fix.items(): t=t.replace(f,r)
        woerter.append([neu(max(a,g['s'])),neu(min(e,g['e'])),t])
# 60 plus -> 60+
for i,w in enumerate(woerter):
    if w[2]=='60' and i+1<len(woerter) and woerter[i+1][2]=='plus': w[2]='60+'; w[1]=woerter[i+1][1]; woerter[i+1][2]=None
woerter=[w for w in woerter if w[2]]
chunks=[];cur=[]
for w in woerter:
    cur.append(w)
    txt=' '.join(x[2] for x in cur)
    if re.search(r'[.,!?]$',w[2]) or len(cur)>=3 or len(txt)>=16: chunks.append(cur);cur=[]
if cur: chunks.append(cur)
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f'{h}:{m:02d}:{s:05.2f}'
ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 0','',
'[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
'Style: U,Montserrat,74,&H00FFFFFF,&H00FFFFFF,&H33332A24,&H00000000,-1,0,0,0,100,100,0,0,3,14,0,2,90,170,500,1','',
'[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for ci,c in enumerate(chunks):
    nxt=chunks[ci+1][0][0] if ci+1<len(chunks) else 1e9
    for j,w in enumerate(c):
        st=w[0] if j else c[0][0]
        en=c[j+1][0] if j+1<len(c) else min(w[1]+0.15,nxt)
        txt=' '.join(('{\\c&H7AC6EE&}'+x[2].upper()+'{\\c&HFFFFFF&}') if k==j else x[2].upper() for k,x in enumerate(c))
        pop='{\\fscx80\\fscy80\\t(0,110,\\fscx100\\fscy100)}' if j==0 else ''
        ass.append(f'Dialogue: 0,{ts(st)},{ts(en)},U,,0,0,0,,{pop}{txt}')
open('untertitel.ass','w').write('\n'.join(ass))
print(len(chunks),'Untertitel-Blöcke, Ende',ENDE)
