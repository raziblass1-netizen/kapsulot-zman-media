"""3-second clip, 3 cuts. python3 clip.py -> clip_goal.mp4"""
import shots, ui, subprocess, time
from anim_lib import W, H
CUTS = [(0, 1.1, shots.side, 0., "שפיגלר רץ לשער"), (1.1, 1.75, shots.shoulder, 0., "בועט..."), (1.75, 3.0, shots.behind, .05, "והגול היחיד!")]
shots.shoulder()
p = subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p clip_goal.mp4".split(), stdin=subprocess.PIPE); ts = []
for n in range(90):
    t = n / 30; a, b, fn, o, sub = next(c for c in CUTS if c[0] <= t < c[1]); t0 = time.time(); im = fn(t - a + o)
    goal = fn is shots.behind and t - a + o > .45
    im = ui.dress(im, "גול!!!" if goal else "דקה 55 – שפיגלר!", sub, t=2 + t, red=goal); p.stdin.write(im.tobytes()); ts.append(time.time() - t0)
p.stdin.close(); p.wait(); print("mean s/frame", sum(ts) / 90, "max", max(ts))
