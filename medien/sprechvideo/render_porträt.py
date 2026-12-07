import numpy as np, cv2, sys, json, subprocess, os, time
sys.path.insert(0,'.'); import look, porträt as P
segs=json.load(open('segmente.json'))
grenzen=[int(round(g['neu']*30)) for g in segs]; ende=[int(round((g['neu']+g['e']-g['s'])*30)) for g in segs]
cap=cv2.VideoCapture('basis.mp4'); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
   '-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','neu-video.tmp.mp4'],stdin=subprocess.PIPE)
letzte=None
for i in range(n):
    ok,f=cap.read()
    if not ok: break
    pfad=f'alpha/{i:05d}.png'
    while not (os.path.exists(pfad) and (os.path.exists(f'alpha/{i+1:05d}.png') or i==n-1 or 'fertig' in open('masken.log').read())): time.sleep(2)
    a=cv2.imread(pfad,0).astype(np.float32)/255
    a=P.guided(f,P.verbessere_alpha(f,look.gruen_weg(f,a),look.gesicht(f)),r=6)
    g=look.gesicht(f)
    if g is not None: letzte=g
    fg=look.schoen(f,letzte)
    bg=P.hintergrund(f,a,'#d6c2a8',0.97,1.0)
    comp=look.glow(P.zusammen(fg,a,bg))
    si=max(k for k,gg in enumerate(grenzen) if gg<=i)
    prog=(i-grenzen[si])/max(1,ende[si]-grenzen[si]); z=1+0.035*prog
    if z>1.001:
        w,h=int(1080/z),int(1920/z); x0=min(max(540-w//2,0),1080-w); y0=min(max(820-h//2,0),1920-h)
        comp=cv2.resize(comp[y0:y0+h,x0:x0+w],(1080,1920),interpolation=cv2.INTER_CUBIC)
    p.stdin.write(comp.tobytes())
    if i%100==0: print(i,n,flush=True)
p.stdin.close(); p.wait(); os.rename('neu-video.tmp.mp4','neu-video.mp4')
subprocess.run(['python3','komposit.py'],check=True); print('fertig',flush=True)
