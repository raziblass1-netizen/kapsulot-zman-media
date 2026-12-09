"""Video 013 (short) – נפוליאון והארנבים (1807)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "1807: שלום, וציד ארנבים לכבוד הקיסר",
    3: "אלפי ארנבים מהחווה – לא ארנבי בר",
    4: "הכלובים נפתחים... והארנבים מסתערים!",
}
COVER = ("אלפי ארנבים", "נפוליאון יצא לציד", "והארנבים צדו אותו!", "קפסולה מהירה")
BLUE = (38, 55, 120)

def bicorne(d, hx, hy, s=1.0):
    d.chord((hx - 70 * s, hy - 80 * s, hx + 70 * s, hy - 5 * s), 180, 360, fill=(25, 25, 30))
    d.ellipse((hx - 12 * s, hy - 62 * s, hx + 12 * s, hy - 38 * s), fill=(200, 40, 50))
    d.ellipse((hx - 6 * s, hy - 56 * s, hx + 6 * s, hy - 44 * s), fill=WHITE)

def napoleon(d, x, y, s=1.0, t=0.0, arms="down", face="smile", shake=0.0):
    person(d, x, y, s, t, body=BLUE, hair="dark", arms=arms, face=face, shake=shake)
    d.rectangle((x - 36 * s, y - 100 * s, x + 36 * s, y - 86 * s), fill=WHITE)  # white sash
    for sx in (-1, 1):  # gold epaulettes
        d.ellipse((x + sx * 36 * s - 16 * s, y - 172 * s, x + sx * 36 * s + 16 * s, y - 150 * s), fill=GOLD)
    bicorne(d, x + shake, y - 205 * s, s)

def rabbit(d, x, y, s=1.0, t=0.0, ph=0.0, flip=False, col=(235, 232, 225)):
    hop = abs(math.sin(t * 9 + ph)) * 34 * s
    y = y - hop; f = -1 if flip else 1
    d.ellipse((x - 42 * s, y - 50 * s, x + 42 * s, y + 8 * s), fill=col)
    hx = x + f * 40 * s; hy = y - 52 * s
    for e in (-9, 9):
        d.ellipse((hx + e * s - 9 * s, hy - 78 * s, hx + e * s + 9 * s, hy - 10 * s), fill=col)
        d.ellipse((hx + e * s - 4 * s, hy - 68 * s, hx + e * s + 4 * s, hy - 18 * s), fill=(240, 180, 185))
    d.ellipse((hx - 25 * s, hy - 25 * s, hx + 25 * s, hy + 22 * s), fill=col)
    d.ellipse((hx + f * 8 * s - 4 * s, hy - 8 * s, hx + f * 8 * s + 4 * s, hy), fill=INK)
    d.ellipse((hx + f * 22 * s - 4 * s, hy + 4 * s, hx + f * 22 * s + 4 * s, hy + 10 * s), fill=(230, 120, 130))
    d.ellipse((x - f * 46 * s - 12 * s, y - 34 * s, x - f * 46 * s + 12 * s, y - 10 * s), fill=WHITE)

def cage(d, x, y, s=1.0, opened=False):
    d.rectangle((x - 70 * s, y - 100 * s, x + 70 * s, y), fill=(150, 110, 70), outline=(90, 60, 35), width=int(6 * s))
    if not opened:
        for i in range(-50, 60, 25):
            d.line((x + i * s, y - 100 * s, x + i * s, y), fill=(70, 70, 75), width=int(5 * s))
    else:
        d.rectangle((x - 60 * s, y - 92 * s, x + 60 * s, y - 6 * s), fill=(45, 32, 20))

def carriage(d, x, y, s=1.0):
    d.rounded_rectangle((x - 140 * s, y - 230 * s, x + 140 * s, y - 70 * s), radius=int(30 * s), fill=(110, 30, 40), outline=GOLD, width=int(6 * s))
    d.rectangle((x - 60 * s, y - 200 * s, x + 60 * s, y - 130 * s), fill=(200, 225, 240))
    for wx in (-90, 90):
        d.ellipse((x + wx * s - 55 * s, y - 110 * s, x + wx * s + 55 * s, y), outline=(60, 40, 25), width=int(10 * s))
        d.line((x + wx * s - 50 * s, y - 55 * s, x + wx * s + 50 * s, y - 55 * s), fill=(60, 40, 25), width=int(5 * s))

def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    f = ImageFont.truetype(FB, size); w = d.textlength(txt, font=f)
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=f, fill=tcol, anchor="mm", direction="rtl")

def chase(t, p, n=16):
    im = day_bg(); d = ImageDraw.Draw(im)
    carriage(d, 860, 1250, 1.0)
    run = ease(p * 1.4)
    nx = 300 + run * 420
    rnd = np.random.RandomState(3)
    pts = [(rnd.randint(-60, 380), rnd.randint(-140, 120), rnd.rand() * 6) for _ in range(n)]
    for ox, oy, ph in sorted(pts, key=lambda q: q[1]):
        rabbit(d, nx - 230 - ox + run * 40, 1270 + oy * 0.6, 0.85, t, ph)
    napoleon(d, nx, 1240, 1.15, t, arms="up", face="wow", shake=math.sin(t * 30) * 4)
    return im

def make_cover(t=0.0):
    im = chase(t, 0.35, 20)
    return cover(cinematic(im, light=(540, 1100)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 5:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        rabbit(d, 330, 1450, 0.8, t)
        bubble(d, 430, 1280, "?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = day_bg(); d = ImageDraw.Draw(im)
        tag(d, 540, 360, "1807", 110)
        tag(d, 540, 520, "הסכם השלום בטילזיט", 58, fill=WHITE)
        napoleon(d, 380, 1240, 1.3, t, arms="point" if p > 0.4 else "down")
        if p > 0.4:
            q = ease((p - 0.4) * 3)
            d.rounded_rectangle((560, 820, 1010, 980), radius=40, fill=WHITE, outline=INK, width=4)
            d.polygon([(600, 975), (560, 1040), (660, 978)], fill=WHITE)
            d.text((785, 900), "ציד ארנבים!", font=ImageFont.truetype(FB, int(30 + 30 * q)), fill=NAVY, anchor="mm", direction="rtl")
        return im
    if k == 3:
        im = day_bg(); d = ImageDraw.Draw(im)
        shown = int(3 + p * 9)
        for i in range(shown):
            r, c = divmod(i, 4)
            cage(d, 180 + c * 240, 900 + r * 160, 0.9)
            rabbit(d, 180 + c * 240, 875 + r * 160, 0.4, 0, 0)
        tag(d, 540, 520, "אלפי ארנבים", 90)
        if p > 0.5:
            tag(d, 540, 680, "מהחווה, לא מהיער!", 58, fill=RED, tcol=WHITE)
        return im
    if k == 4:
        if p < 0.25:
            im = day_bg(); d = ImageDraw.Draw(im)
            for c in range(4):
                cage(d, 180 + c * 240, 1100, 0.9, opened=True)
            tag(d, 540, 520, "הכלובים נפתחים...", 74)
            return im
        q = (p - 0.25) / 0.75
        im = chase(t, q, 22); d = ImageDraw.Draw(im)
        if q > 0.6:
            tag(d, 540, 520, "הקיסר בורח!", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(560, 1000))
        return punch(im, 1 + 0.12 * ease(q * 2), 600, 1050, shake=6 if q > 0.3 else 0, t=t)

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 6):
            im = scene(k, 4.5, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
            im.resize((360, 640)).save(f"/tmp/f013_{k}.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "013.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
