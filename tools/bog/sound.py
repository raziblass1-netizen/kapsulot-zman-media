"""python sound.py PICTURE.mp4 SOURCE START OUT.mp4 [CUES] : crowd bed under the voice, kick on the first frame. One gain for the whole mix; the voice itself is never processed.
CUES: seconds of roars, "6.72,10.5" or "17.7:GROAN" for another sound."""
import sys,os,subprocess,tempfile; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
import numpy as np,stadium_sound as s
def build(src,st,d,cues,duck=15):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(st),"-t",str(d),"-i",src,"-vn","-ac","1","-ar","44100",t+"/v.wav"],check=True); v=s.load_mono(t+"/v.wav"); n=int(round(float(d)*44100)); v=np.pad(v,(0,max(0,n-len(v))))[:n]
    q=[(0.0,"KICK",-2)]+[(float(c.split(":")[0]),(c.split(":")+["ROAR"])[1],-6) for c in cues.split(",") if c]
    m,st_=s.mix(v,q,fx_duck=duck); f=int(.35*44100); m[-f:]*=np.linspace(1,0,f)[:,None]; b=s.measure(m); g=min(-14-b["I"],-1.5-b["TP"]); return m*10**(g/20),g,st_,v
if __name__=="__main__":
    pic,src,st,out=sys.argv[1:5]; cues=sys.argv[5] if len(sys.argv)>5 else ""; d=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=duration","-of","csv=p=0",pic],capture_output=True,text=True).stdout.strip().strip(",")
    m,g,_,_=build(src,st,d,cues,9 if "," in cues else 15)
    with tempfile.TemporaryDirectory() as t: s._ff([*s.RAW,t+"/m.wav"],m.astype(np.float32).tobytes()); subprocess.run(["ffmpeg","-v","error","-y","-i",pic,"-i",t+"/m.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",out],check=True)
    print("gain",round(g,1),s.measure(out))
