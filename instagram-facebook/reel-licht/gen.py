import json, sys
# Generiert ein Reel-HTML aus einer Konfiguration (Szenen mit Bild, Text, Kamerabewegung + Schlusskarte)
import os
HIER = os.path.dirname(os.path.abspath(__file__))
TPL = open(os.path.join(HIER, 'vorlage_basis.html')).read()
css_start = TPL.index('<style>'); css_end = TPL.index('</style>') + 8
CSS = TPL[css_start:css_end] + '<style>.tx{background:rgba(34,24,40,.66)!important;border-radius:48px!important;padding:30px 26px!important;left:60px!important;width:850px!important;box-shadow:0 0 60px 30px rgba(34,24,40,.35);text-shadow:0 2px 8px rgba(0,0,0,.8)!important}.tx.unter{font:600 50px/1.4 Mont!important;color:#fff!important}.gold{color:#ffd98a!important}#rund{top:720px!important;left:300px!important}#logoBox{top:1350px!important;left:300px!important}</style>'

def build(cfg, out):
    sc = cfg['szenen']; dur = cfg['dauer']; ende = cfg['ende']
    bodies = []
    for i, s in enumerate(sc):
        bodies.append(f'<div class="bg" id="b{i}"><img src="bilder/{s["bild"]}" style="width:1080px;height:1920px;left:0;top:0"></div>')
    # Schluss-Hintergrund: letztes Bild abgedunkelt
    bodies.append(f'<div class="bg" id="b{len(sc)}"><img src="bilder/{ende["bild"]}" style="width:1080px;height:1920px;left:0;top:0;filter:blur(3px)"><div style="position:absolute;inset:0;background:rgba(42,30,48,.45)"></div></div>')
    bodies.append('<canvas id="funken" width="1080" height="1920"></canvas><div id="flash"></div>')
    for i, s in enumerate(sc):
        words = ' '.join(f'<span class="w{(" " + c) if c else ""}">{w}</span>' if w != '<br>' else '<br>' for w, c in s['worte'])
        bodies.append(f'<div class="tx" id="t{i}" style="top:{s["top"]}px;font-size:{s.get("size",112)}px;font-weight:400">{words}</div>')
    n = len(sc)
    t = ''.join(f'<span class="w gold" style="font-weight:600">{w}</span><br>' for w in ende['titel'])
    bodies.append(f'<div class="tx" id="t{n}" style="top:200px"><div style="font-size:{ende.get("tsize",128)}px">{t}</div></div>')
    bodies.append('<div id="rund"><img src="bilder/portrait.jpg"></div>')
    bodies.append(f'<div class="tx unter" id="t{n+1}" style="top:1100px">{ende["zeilen"]}</div>')
    bodies.append('<div id="logoBox"><img src="bilder/logo_t.png"></div>')
    grenzen = cfg['grenzen'] + [dur]
    js = f"""
<script>
const SZ={json.dumps([[grenzen[i], grenzen[i+1]] for i in range(len(grenzen)-1)])};
const K={json.dumps([s['kamera'] for s in sc] + [[1.0,1.06,0,0]])};
const N={n};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>1-Math.pow(1-clamp(x),3);
const eio=x=>{{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}};
const $=s=>document.querySelector(s);
const fx=$('#funken').getContext('2d');
let s=7; const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
const F=[...Array(70)].map(()=>({{x:rnd()*1080,y:rnd()*1920,r:1+rnd()*3.5,v:-(20+rnd()*50),p:rnd()*6.28,a:.3+rnd()*.55}}));
window.__setzeZeit=function(t){{
  for(let i=0;i<=N;i++){{
    const [a,b]=SZ[i]; const ein=i===0?eo(t/1.0):eio((t-a+0.5)/1.0), aus=i<N?eio((t-b+0.5)/1.0):0;
    $('#b'+i).style.opacity=clamp(ein-aus);
    const p=clamp((t-a+0.5)/(b-a+1)); const k=K[i];
    $('#b'+i).firstElementChild.style.transform=`translateY(${{k[2]+(k[3]-k[2])*p}}px) scale(${{k[0]+(k[1]-k[0])*p}})`;
    const tx=$('#t'+i); const tin=eo((t-a-0.5)/0.6), tout=i<N?eio((t-b+0.8)/0.5):0;
    tx.style.opacity=clamp(tin-tout);
    [...tx.querySelectorAll('.w')].forEach((w,j)=>{{const e=eo((t-a-0.6-j*0.17)/0.8);
      w.style.opacity=e; w.style.filter=`blur(${{(1-e)*10}}px)`; w.style.transform=`translateY(${{(1-e)*18}}px)`;}});
  }}
  const fl=Math.max(0,1-Math.abs(t-(SZ[N][0]-0.1))/0.45)*0.6; $('#flash').style.opacity=fl;
  const te=t-SZ[N][0];
  [['#rund',1.2],['#t'+(N+1),2.0],['#logoBox',2.8]].forEach(([id,d])=>{{const e=eo((te-d)/1); const el=$(id); el.style.opacity=e;
    el.style.transform=id==='#rund'?`scale(${{0.9+0.1*e}})`:`translateY(${{(1-e)*24}}px)`;}});
  fx.clearRect(0,0,1080,1920);
  for(const f of F){{const yy=((f.y+f.v*t)%1920+1920)%1920, xx=f.x+Math.sin(t*0.8+f.p)*26;
    const tw=.5+.5*Math.sin(t*2.4+f.p*3);
    const gg=fx.createRadialGradient(xx,yy,0,xx,yy,f.r*3.5);
    gg.addColorStop(0,`rgba(255,236,190,${{f.a*tw*clamp(t/1.2)}})`); gg.addColorStop(1,'rgba(255,236,190,0)');
    fx.fillStyle=gg; fx.beginPath(); fx.arc(xx,yy,f.r*3.5,0,6.283); fx.fill();}}
}};
const imgs=[...document.images];
Promise.all([document.fonts.ready,...imgs.map(i=>new Promise(r=>i.complete?r():i.onload=r))])
 .then(()=>document.fonts.load('300 40px Corm')).then(()=>{{window.__setzeZeit(0);window.__bereit=true}});
</script>"""
    html = '<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">' + CSS + '</head><body>' + '\n'.join(bodies) + js + '</body></html>'
    open(out, 'w').write(html)

def W(txt, gold=()):
    """'Zeile eins|Zeile zwei' -> Wortliste; Wörter in gold werden goldfarben."""
    out = []
    for line in txt.split('|'):
        for w in line.split():
            out.append((w, 'gold' if w.strip('.,?!') in gold else ''))
        out.append(('<br>', ''))
    return out[:-1]

if __name__ == '__main__':
    # Aufruf: python3 gen.py konfig.json ziel.html
    cfg = json.load(open(sys.argv[1]))
    for s_ in cfg['szenen']:
        s_['worte'] = W(s_['text'], tuple(s_.get('gold', [])))
    build(cfg, sys.argv[2])
    print('ok')
