import numpy as np, cv2, onnxruntime as ort, sys, json, subprocess, os
sys.path.insert(0,'.')
import look
segs=json.load(open('segmente.json'))
grenzen=[int(round(g['neu']*30)) for g in segs]; ende=[int(round((g['neu']+g['e']-g['s'])*30)) for g in segs]
so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession('../modelle/rvm_mobilenetv3_fp32.onnx',so,providers=['CPUExecutionProvider'])
cap=cv2.VideoCapture('basis.mp4'); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
   '-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','neu-video.tmp.mp4'],stdin=subprocess.PIPE)
ds=np.array([0.3],np.float32); rec=None; letzte=None
for i in range(n):
    ok,f=cap.read()
    if not ok: break
    if i in grenzen or rec is None:
        rec=[np.zeros((1,1,1,1),np.float32)]*4
        # Vorlauf: 8 Bilder, damit die Maske sofort stabil ist
        pos=cap.get(cv2.CAP_PROP_POS_FRAMES); vor=[f]
        for _ in range(7):
            ok2,f2=cap.read()
            if ok2: vor.append(f2)
        cap.set(cv2.CAP_PROP_POS_FRAMES,pos)
        for v in vor[::-1]:
            x=(v[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
            _,_,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds})
        si=max(k for k,g in enumerate(grenzen) if g<=i)
    x=(f[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
    fgr,pha,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds})
    fg=(fgr[0].transpose(1,2,0)[:,:,::-1]*255).astype(np.uint8); a=look.gruen_weg(fg,pha[0,0])
    ges=look.gesicht(f)
    if ges is not None: letzte=ges
    fg=look.schoen(fg,letzte)
    comp=look.glow((fg*a[...,None]+look.hintergrund(i/30)*(1-a[...,None])).astype(np.uint8))
    # langsamer Zoom innerhalb des Abschnitts
    prog=(i-grenzen[si])/max(1,ende[si]-grenzen[si]); z=1+0.035*prog
    if z>1.001:
        w,h=int(1080/z),int(1920/z); cx,cy=540,820
        x0=min(max(cx-w//2,0),1080-w); y0=min(max(cy-h//2,0),1920-h)
        comp=cv2.resize(comp[y0:y0+h,x0:x0+w],(1080,1920),interpolation=cv2.INTER_CUBIC)
    p.stdin.write(comp.tobytes())
    if i%100==0: print(i,n,flush=True)
p.stdin.close(); p.wait(); os.rename('neu-video.tmp.mp4','neu-video.mp4'); print('fertig',flush=True)
