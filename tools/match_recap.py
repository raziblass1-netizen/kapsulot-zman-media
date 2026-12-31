"""סיכום משחק באולפן של בוג ובוגי, מתוך קובץ נתונים אחד.
python3 tools/match_recap.py matches/<name>.json out.mp4 [--frames sheet.jpg]

הלוח נבנה כך שכל קבוצה מופיעה בתא משלה עם המספר שלה, ולכן אי אפשר להפוך תוצאה.
התוצאה הסופית מחושבת מרשימת הגולים ומושווית לשדה final; אם יש סתירה, הכלי עוצר.
נדרשים לפחות שני מקורות בקובץ. כלי זה לא מפרסם ולא מקליט קול.
"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
NAVY, TEAL, ORANGE, YELLOW, CREAM = (15, 26, 51), (20, 140, 148), (232, 100, 27), (245, 184, 30), (243, 230, 208)
PLATE = os.path.join(HERE, "assets/studio/listening_loop.mp4")
X0, X1, Y0 = 350, 1030, 285          # panel sits in the window; never above y=270


def F(size, w=900):
    f = ImageFont.truetype(os.path.join(HERE, "fonts/Heebo.ttf"), size); f.set_variation_by_axes([w]); return f


def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pop(x): return 1 if x >= 1 else 1 + 0.45 * math.sin(math.pi * max(0, x)) * (1 - max(0, x))


def text(d, xy, s, size, fill, w=900, anchor="mm", stroke=0, maxw=None):
    f = F(size, w)
    while maxw and d.textlength(s, font=f, direction="rtl") > maxw and size > 24: size -= 2; f = F(size, w)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction="rtl", stroke_width=stroke, stroke_fill=NAVY)


def load(path):
    m = json.load(open(path)); goals = m["goals"]
    calc = [sum(g["team"] == i for g in goals) for i in (0, 1)]
    if calc != m["final"]: sys.exit(f"STOP: goals give {calc}, final says {m['final']}")
    if len({s.split('/')[2] for s in m["sources"]}) < 2: sys.exit("STOP: fewer than two independent sources")
    return m


def timeline(m):
    hook, step = m.get("hook_sec", 1.8), m.get("goal_sec", 1.45)
    ts = [hook + i * step for i in range(len(m["goals"]))]
    q = ts[-1] + step + 0.5
    return ts, q, q + 3.4


def overlay(m, t):
    ts, tq, T = timeline(m); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = (X0 + X1) // 2
    if t < ts[0]:                                             # hook, complete from frame 0
        k = pop(t / 0.35 + 0.35)
        text(d, (cx, 420), m["hook"][0], int(172 * k), YELLOW, stroke=12, maxw=660)
        text(d, (cx, 580), m["hook"][1], 82, CREAM, stroke=10, maxw=660)
        return im
    n = sum(t >= x for x in ts); sc = [sum(g["team"] == i for g in m["goals"][:n]) for i in (0, 1)]
    dt = t - ts[n - 1]; slide = int((1 - ease((t - ts[0]) / 0.3)) * -60)
    a = int(255 * ease((t - ts[0]) / 0.25)); y = Y0 + slide
    d.rounded_rectangle((X0, y, X1, y + 262), 30, fill=(*NAVY, int(a * .93)), outline=(*YELLOW, a), width=4)
    mid = cx; last = m["goals"][n - 1]["team"]
    text(d, (cx, y + 32), m["title"], 32, (*CREAM, a), 700, maxw=620)
    for i, tm in enumerate(m["teams"]):                      # team 0 on the right (Hebrew reading order)
        x = (mid + X1) // 2 if i == 0 else (X0 + mid) // 2
        hot = i == last and dt < 0.9
        if hot: d.rounded_rectangle((x - 158, y + 58, x + 158, y + 250), 22, fill=(*[int(n + (o - n) * (1 - dt / 0.9)) for n, o in zip(NAVY, ORANGE)], int(a * .97)))
        text(d, (x, y + 88), tm, 42, (*CREAM, a), 800, maxw=305)
        text(d, (x, y + 180), str(sc[i]), int(128 * (pop(dt / 0.4) if hot else 1)), (*(CREAM if hot else YELLOW), a))
    d.line((mid, y + 75, mid, y + 238), fill=(*TEAL, a), width=4)
    if t < tq:
        g = m["goals"][n - 1]; k = ease(dt / 0.22); w2 = int(300 * k)
        d.rounded_rectangle((cx - w2, 566, cx + w2, 646), 40, fill=(*(ORANGE if g.get("hot") else TEAL), 245))
        if k > .85: text(d, (cx, 605), g["label"], 46, CREAM, 800, maxw=560)
    else:
        q = ease((t - tq) / 0.3); al = int(255 * q)
        text(d, (cx, 610), m["question"][0], 60, (*CREAM, al), stroke=8, maxw=660)
        for i, (lab, col) in enumerate(zip(m["question"][1:3], (YELLOW, (110, 220, 225)))):
            if t > tq + 0.35 + 0.3 * i:
                kk = pop((t - tq - 0.35 - 0.3 * i) / 0.3); x = cx + (165 if i == 0 else -165)
                text(d, (x, 700), lab, int(70 * kk), col, stroke=9, maxw=320)
    return im


def shade(fr, im):
    """soft shadow behind the graphics, so they sit in the room rather than on top of it"""
    al = im.getchannel("A").resize((270, 480)).filter(ImageFilter.GaussianBlur(5)).resize((W, H)).point(lambda v: int(v * .55))
    fr.paste((4, 8, 20), (0, 10), al); fr.alpha_composite(im) if fr.mode == "RGBA" else fr.paste(im, (0, 0), im)
    return fr


def frames(m):
    T = timeline(m)[2]; n = int(T * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", PLATE, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    for i in range(n):
        fr = Image.frombytes("RGB", (W, H), p.stdout.read(W * H * 3)); yield i / FPS, shade(fr, overlay(m, i / FPS))
    p.stdout.close(); p.wait()


if __name__ == "__main__":
    m = load(sys.argv[1]); ts, tq, T = timeline(m)
    if "--frames" in sys.argv:
        base = Image.frombytes("RGB", (W, H), subprocess.run(["ffmpeg", "-v", "error", "-i", PLATE, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout)
        pts = [0, ts[0] + .12, ts[1] + .6, ts[3] + .6, ts[-1] + .7, tq + 1.4]; sh = Image.new("RGB", (6 * 360, 640))
        for i, t in enumerate(pts): sh.paste(shade(base.copy(), overlay(m, t)).resize((360, 640)), (i * 360, 0))
        sh.save(sys.argv[sys.argv.index("--frames") + 1], quality=92); sys.exit()
    tmp, wav = sys.argv[2] + ".v.mp4", sys.argv[2] + ".wav"
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-b:v", "12M", "-maxrate", "16M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for _, fr in frames(m): e.stdin.write(fr.tobytes())
    e.stdin.close(); e.wait()
    sys.path.insert(0, HERE); import stadium_sound as A      # crowd only; an approved voice track is never processed here
    cues = [(0.0, "KICK", 0), (max(0, ts[0] - .45), "WHISTLE", -6)] + [(x, "ROAR", 2 if g.get("hot") else -2) for x, g in zip(ts, m["goals"])] + [(x - .12, "KICK", 0) for x in ts]
    A.master(A.mix(np.zeros(int(T * A.SR)), cues)[0], wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", sys.argv[2]], check=True)
    os.remove(tmp); os.remove(wav); print(f"{sys.argv[2]}: {T:.1f}s, goals at", [round(x, 2) for x in ts])
