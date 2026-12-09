"""Video 016 (short) – נמלה נופלת ממגדל אייפל: האם תשבור את הרגל?"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v014", os.path.join(ROOT, "videos", "014", "make_video.py"))
v014 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v014)
tower, paris_bg, tag = v014.tower, v014.paris_bg, v014.tag

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "אדם: כמעט 200 קמ\"ש",
    3: "נמלה: רק כ-6 קמ\"ש – האוויר בולם אותה",
    4: "נוחתת... וממשיכה ללכת!",
}
COVER = ("330 מטר", "נמלה נופלת ממגדל אייפל", "האם היא תשבור רגל?", "הידעתם?")
F = lambda n: ImageFont.truetype(FB, n)

def ant(d, x, y, s=1.0, t=0.0, walk=True, ang=0.0, face="smile"):
    """Cartoon ant, x,y = body center; ang rotates the whole ant (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)
    k = math.sin(t * 14) * 10 if walk else 0
    for i, lx in enumerate((-30, 0, 30)):  # legs
        sw = k if i % 2 else -k
        for side in (-1, 1):
            a = R(lx, 10); b = R(lx + sw * side * 0.6 - 10, 55); c = R(lx + sw * side - 20, 85) if side > 0 else R(lx - sw - 20, 80)
            d.line([a, b, c], fill=(40, 25, 20), width=max(2, int(7 * s)))
    for cx, cy, rx, ry in ((-60, 0, 42, 34), (0, 0, 26, 22), (52, -10, 30, 28)):  # abdomen, thorax, head
        p0 = R(cx, cy)
        d.ellipse((p0[0] - rx * s, p0[1] - ry * s, p0[0] + rx * s, p0[1] + ry * s), fill=(60, 35, 25))
    for ex in (8, 22):  # antennae
        a = R(52 + ex * 0.3, -34); b = R(60 + ex, -80); d.line([a, b], fill=(40, 25, 20), width=max(2, int(5 * s)))
    e = R(62, -16); d.ellipse((e[0] - 9 * s, e[1] - 9 * s, e[0] + 9 * s, e[1] + 9 * s), fill=WHITE)
    d.ellipse((e[0] - 4 * s, e[1] - 4 * s, e[0] + 4 * s, e[1] + 4 * s), fill=INK)
    m = R(66, 2)
    if face == "wow": d.ellipse((m[0] - 6 * s, m[1] - 6 * s, m[0] + 6 * s, m[1] + 6 * s), fill=INK)
    else: d.arc((m[0] - 10 * s, m[1] - 8 * s, m[0] + 10 * s, m[1] + 6 * s), 20, 160, fill=WHITE, width=max(2, int(3 * s)))

def speed_meter(d, x, y, val, maxv, label, col):
    d.rounded_rectangle((x - 230, y - 150, x + 230, y + 90), radius=30, fill=(20, 28, 50), outline=GOLD, width=5)
    d.arc((x - 170, y - 120, x + 170, y + 220), 200, 340, fill=(80, 90, 120), width=22)
    a = math.radians(200 + 140 * min(1, val / maxv))
    d.arc((x - 170, y - 120, x + 170, y + 220), 200, math.degrees(a), fill=col, width=22)
    d.line((x, y + 50, x + math.cos(a) * 150, y + 50 + math.sin(a) * 150), fill=WHITE, width=8)
    d.text((x, y + 30), f"{int(val)}", font=F(84), fill=WHITE, anchor="mm")
    d.text((x, y - 175), label, font=F(52), fill=WHITE, anchor="mm", direction="rtl")

def make_cover(t=0.0):
    im = paris_bg(t, night=True); d = ImageDraw.Draw(im)
    tower(d, 640, 1290, 0.95)
    ant(d, 360, 1110, 1.6, t, walk=False, ang=0.5, face="wow")
    for i in range(4): d.line((330 - i * 30, 980 - i * 40, 330 - i * 30, 900 - i * 40), fill=(220, 230, 255), width=6)
    return cover(cinematic(im, light=(460, 1100)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = vgrad((120, 180, 230), (200, 225, 245)); d = ImageDraw.Draw(im)
        for i in range(10):  # speed lines
            yy = (i * 190 + t * 2400) % H; d.line((140 + i * 90, yy, 140 + i * 90, yy + 160), fill=(255, 255, 255), width=6)
        person(d, 300, 1150 + math.sin(t * 20) * 6, 1.3, t, body=(70, 110, 180), hair="dark", arms="up", face="wow")
        speed_meter(d, 760, 620, 195 * ease(p * 1.5), 200, "אדם", RED)
        d.text((760, 760), "קמ\"ש", font=F(46), fill=WHITE, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = vgrad((120, 180, 230), (200, 225, 245)); d = ImageDraw.Draw(im)
        for cx, cy in ((200, 1200), (820, 1000)):  # gentle air puffs
            d.ellipse((cx - 90 + math.sin(t) * 10, cy - 40, cx + 90 + math.sin(t) * 10, cy + 40), fill=(235, 242, 250))
        ay = 900 + math.sin(t * 2) * 20
        ant(d, 330 + math.sin(t * 1.5) * 40, ay, 1.6, t, walk=False, ang=math.sin(t * 2) * 0.4)
        for i in range(5):  # air pushing up
            xx = 230 + i * 50; d.polygon([(xx, 1090), (xx - 16, 1120), (xx + 16, 1120)], fill=(255, 255, 255))
        speed_meter(d, 760, 620, 6.4 * ease(p * 1.5), 200, "נמלה", (90, 200, 90))
        d.text((760, 760), "קמ\"ש", font=F(46), fill=WHITE, anchor="mm", direction="rtl")
        if p > 0.5: tag(d, 540, 300, "כמו הליכה מהירה!", 66)
        return im
    if k == 4:
        im = paris_bg(t); d = ImageDraw.Draw(im)
        tower(d, 760, 1290, 0.95)
        if p < 0.35:
            ant(d, 300, 900 + p / 0.35 * 300, 1.4, t, walk=False, ang=0.3)
        else:
            q = (p - 0.35) / 0.65
            if q < 0.3:
                for i in range(6):  # dust puff
                    a = i * math.pi / 5 + math.pi; r = 40 + q * 300
                    d.ellipse((300 + math.cos(a) * r - 25, 1250 + math.sin(a) * r * 0.4 - 25, 300 + math.cos(a) * r + 25, 1250 + math.sin(a) * r * 0.4 + 25), fill=(210, 200, 180))
            ant(d, 300 + max(0, q - 0.3) * 500, 1200, 1.4, t, walk=q > 0.3)
            if q > 0.25: tag(d, 540, 360, "בלי שריטה!", 96, fill=(60, 170, 90), tcol=WHITE)
        return im
    if k == 5:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        ant(d, 330, 1450, 0.8, t)
        bubble(d, 440, 1280, "?", 0.8, col=(255, 240, 170))
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 2), (2, 4), (3, 4), (4, 1), (4, 4.5), (5, 2)]
        o = Image.new("RGB", (270 * 6, 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 5.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=70)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save("/tmp/f016.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "016.mp4"), ROOT, SUB_SIZE=62)
        print(f"{total:.1f}s")
