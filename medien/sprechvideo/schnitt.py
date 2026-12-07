import json, subprocess
T=json.load(open('transkript.json'))
W=[list(w) for s in T for w in s['w']]
# (erstes Wort, letztes Wort, Zoom)
SEG=[(40,44,1.20),(0,19,1.0),(20,39,1.12),(45,57,1.0),(58,71,1.12),(72,82,1.0),(83,105,1.12),(106,120,1.0),(121,142,1.12),(143,164,1.0)]
def grenzen(a,b):
    s=W[a][0]-0.15; e=W[b][1]+0.25
    if a>0: s=max(s,(W[a-1][1]+W[a][0])/2)
    if b+1<len(W): e=min(e,(W[b][1]+W[b+1][0])/2)
    return round(s,3),round(e,3)
segs=[]; t=0.0
for a,b,z in SEG:
    s,e=grenzen(a,b)
    if b==164: e=73.8
    segs.append(dict(a=a,b=b,z=z,s=s,e=e,neu=t)); t+=e-s
json.dump(segs,open('segmente.json','w'),indent=1)
print('Gesamtdauer',round(t,2))
G="colorbalance=rs=0.02:gs=-0.03:bs=0.05:rm=0.02:gm=-0.05:bm=0.05:gh=-0.03:bh=0.03,eq=contrast=1.07:brightness=0.01:saturation=0.98:gamma=1.02"
import os
os.makedirs('teile',exist_ok=True); liste=[]
for i,g in enumerate(segs):
    z=g['z']; w=int(round(1080/z/2))*2; h=int(round(1920/z/2))*2
    x=min(max(571-w//2,0),1080-w); y=min(max(866-h//2,0),1920-h)
    d=round(g['e']-g['s'],3)
    vf=f"crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,fps=30,{G},hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.45,format=yuv420p"
    af=f"afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04"
    ziel=f'teile/t{i:02d}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(g['s']),'-i','roh.mp4','-t',str(d),'-vf',vf,'-af',af,
      '-c:v','libx264','-preset','veryfast','-crf','17','-g','60','-c:a','pcm_s16le','-ar','48000','-ac','2',ziel+'.tmp.mov'],check=True)
    os.rename(ziel+'.tmp.mov',ziel.replace('.mp4','.mov')); liste.append(ziel.replace('.mp4','.mov'))
open('liste.txt','w').write(''.join(f"file '{p}'\n" for p in liste))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','liste.txt','-c','copy','zusammen.mov'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','zusammen.mov','-map','0:v','-map','0:a','-c:v','copy',
  '-af','highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000',
  '-c:a','aac','-b:a','192k','-movflags','+faststart','basis-tmp.mp4'],check=True)
os.rename('basis-tmp.mp4','basis.mp4')
