import subprocess, sys, json
d, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
vo = sys.argv[4] if len(sys.argv)>4 else None
X=0.4; LEAD=0.3; TAIL=0.9
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
durs=[(dur(f"{vo}/{i}.wav")+LEAD+TAIL) if vo else 4.5 for i in range(1,n+1)]
inp=[]; filt=[]
for i in range(n):
    inp+=["-framerate","30","-loop","1","-t",f"{durs[i]:.3f}","-i",f"{d}/card_{i+1}.jpg"]
    filt.append(f"[{i}:v]scale=1188:2112,zoompan=z='min(zoom+0.0006,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
prev="v0"; start=[0.0]; acc=durs[0]
for i in range(1,n):
    off=acc-X; start.append(off)
    filt.append(f"[{prev}][v{i}]xfade=transition=fade:duration={X}:offset={off:.3f}[x{i}]"); prev=f"x{i}"; acc=off+durs[i]
total=acc
if vo:
    for i in range(n):
        inp+=["-i",f"{vo}/{i+1}.wav"]; ms=int((start[i]+LEAD)*1000)
        filt.append(f"[{n+i}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,apad,atrim=0:{total:.3f}[aout]")
else:
    inp+=["-f","lavfi","-t",f"{total:.3f}","-i","anullsrc=r=44100:cl=stereo"]; filt.append(f"[{n}:a]anull[aout]")
cmd=["ffmpeg","-y","-loglevel","error",*inp,"-filter_complex",";".join(filt),"-map",f"[{prev}]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-movflags","+faststart",out]
subprocess.run(cmd,check=True); print(f"{total:.1f}s")
