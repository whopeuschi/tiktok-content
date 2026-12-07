import json, subprocess
plan=json.load(open('plan.json')); ENDE=69.34
args=['ffmpeg','-v','error','-y','-i','neu-video.mp4','-i','ton-neu.m4a']
fc=[]; last='[0:v]'
for i,(f,a,b,fin,fout) in enumerate(plan):
    args+=['-loop','1','-framerate','30','-t',str(ENDE),'-i',f]
    fx='format=rgba'
    if fin: fx+=f',fade=t=in:st={a}:d=0.3:alpha=1'
    if fout: fx+=f',fade=t=out:st={max(a,b-0.3):.3f}:d=0.3:alpha=1'
    fc.append(f'[{i+2}:v]{fx}[o{i}]')
    xe=f"if(lt(t\\,{a+0.45})\\,-760*pow(1-(t-{a})/0.45\\,3)\\,0)" if fin else '0'
    fc.append(f"{last}[o{i}]overlay=x='{xe}':y=0:eval=frame:enable='between(t,{a},{b})':shortest=1[x{i}]"); last=f'[x{i}]'
fc.append(f"{last}ass=untertitel.ass,format=yuv420p[v]")
args+=['-filter_complex',';'.join(fc),'-map','[v]','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','copy','-movflags','+faststart','-t',str(ENDE),'final-tmp.mp4']
subprocess.run(args,check=True)
subprocess.run(['mv','final-tmp.mp4','tiktok-kanalwechsel-v2.mp4'])
