"""python sound.py PICTURE.mp4 SOURCE.mp4 START OUT.mp4 [ROAR_AT] : crowd bed under the voice, kick on the first frame. One gain for the whole mix; the voice itself is never processed."""
import sys,os,subprocess,tempfile; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
import numpy as np,stadium_sound as s
pic,src,st,out=sys.argv[1:5]; d=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=duration","-of","csv=p=0",pic],capture_output=True,text=True).stdout.strip().strip(",")
with tempfile.TemporaryDirectory() as t:
    subprocess.run(["ffmpeg","-v","error","-y","-ss",st,"-t",d,"-i",src,"-vn","-ac","1","-ar","44100",t+"/v.wav"],check=True); v=s.load_mono(t+"/v.wav"); n=int(round(float(d)*44100)); v=np.pad(v,(0,max(0,n-len(v))))[:n]
    m,_=s.mix(v,[(0.0,"KICK",-2)]+([(float(sys.argv[5]),"ROAR",-6)] if len(sys.argv)>5 else [])); b=s.measure(m); g=min(-14-b["I"],-1.5-b["TP"]); s._ff([*s.RAW,"-af",f"volume={g}dB",t+"/m.wav"],m.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",pic,"-i",t+"/m.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out],check=True); print(s.measure(out))
