import sys, os, json, subprocess, glob
sys.path.insert(0, "/home/claude/tevet/scripts")
import compose as C
from PIL import Image, ImageDraw
TL = json.load(open("/home/claude/bog/scripts/timeline.json"))
LINES = ["היי! אני בוג.", "ואני בוגי. זה שאומר את הפאנץ'!", "ביחד, נספר לכם את הסיפורים הכי מטורפים בהיסטוריה.", "וגם את מה שאף אחד לא העז להגיד!"]
FR = "/home/claude/bog/frames/s1"; UP = "/home/claude/bog/up"; OUT = "/home/claude/bog/out"
os.makedirs(UP, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "20", "-i", f"{FR}/%04d.jpg", "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5", "-q:v", "2", f"{UP}/%05d.jpg"], check=True)
C.TOPG = C.make_topg()
files = sorted(glob.glob(f"{UP}/*.jpg"))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "20", "-i", "-",
                      "-i", "/home/claude/bog/vo/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUT}/BOG_test.mp4"], stdin=subprocess.PIPE)
for fi, f in enumerate(files):
    t = fi / 20
    img = Image.open(f).convert("RGBA"); img.alpha_composite(C.TOPG)
    if t < 2.4: C.draw_big(img, "בוג ובוגי", t)
    for k, (spk, a, b) in enumerate(TL["segs"]):
        if a - 0.1 <= t < b + 0.25:
            C.draw_tag(img, "בוג" if spk == "BOG" else "בוגי", t - a, 420, C.GOLD if spk == "BOG" else (0, 140, 150), C.NAVY if spk == "BOG" else C.WHITE)
            C.draw_sub(img, LINES[k], t - a)
    p.stdin.write(img.convert("RGB").tobytes())
p.stdin.close(); p.wait()
print("done")
