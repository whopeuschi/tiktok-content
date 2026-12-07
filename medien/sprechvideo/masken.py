import numpy as np, cv2, onnxruntime as ort, json
segs=json.load(open('segmente.json')); grenzen=[int(round(g['neu']*30)) for g in segs]
so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession('../modelle/rvm_resnet50_fp32.onnx',so,providers=['CPUExecutionProvider'])
cap=cv2.VideoCapture('basis.mp4'); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); ds=np.array([0.35],np.float32); rec=None
for i in range(n):
    ok,f=cap.read()
    if not ok: break
    if i in grenzen or rec is None:
        rec=[np.zeros((1,1,1,1),np.float32)]*4; pos=cap.get(cv2.CAP_PROP_POS_FRAMES); vor=[f]
        for _ in range(7):
            ok2,f2=cap.read()
            if ok2: vor.append(f2)
        cap.set(cv2.CAP_PROP_POS_FRAMES,pos)
        for v in vor[::-1]:
            x=(v[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
            _,_,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds})
    x=(f[:,:,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
    _,pha,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds})
    cv2.imwrite(f'alpha/{i:05d}.png',(pha[0,0]*255).astype(np.uint8))
    if i%100==0: print(i,n,flush=True)
print('fertig',flush=True)
