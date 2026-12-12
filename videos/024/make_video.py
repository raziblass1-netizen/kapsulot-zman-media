"""Video 024 (short-ish, Doctor Roni + original soniox voice) – איך נוצרים עננים.
Facts (USGS Water Science School, EarthDate, Live Science, ZME Science): a typical cumulus ~1 km^3 at ~0.5 g/m^3
of water ~ 500 t ~ 100 elephants; sun evaporates water into invisible vapor; warm air rises; air cools with height,
vapor condenses into tiny droplets around condensation nuclei (dust, sea salt); droplets are so small that
updrafts keep them aloft; droplets merge until heavy -> rain."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v021", os.path.join(ROOT, "videos", "021", "make_video.py"))
v021 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v021)
tag, big = v021.tag, v021.big

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "ענן = 100 פילים",
    2: "השמש מאדה את הים",
    3: "אוויר חם עולה",
    4: "למעלה קר – אדים הופכים לטיפות",
    5: "כל טיפה צריכה גרגר אבק",
    6: "האוויר החם מחזיק אותן",
    7: "טיפות כבדות = גשם",
}
COVER = ("100", "פילים מרחפים", "מעל הראש שלכם", "דוקטור רוני מסביר")
F = lambda n: ImageFont.truetype(FB, n)
SEA = (40, 110, 170)


def sky(t, top=(80, 150, 225), bot=(185, 220, 245)):
    return vgrad(top, bot)


def sun(d, x, y, r=90, t=0.0):
    for i in range(12):
        a = i * math.pi / 6 + t * 0.4
        d.line((x + math.cos(a) * (r + 15), y + math.sin(a) * (r + 15), x + math.cos(a) * (r + 60), y + math.sin(a) * (r + 60)), fill=(255, 215, 80), width=12)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 60))


def cloud_big(d, x, y, s=1.0, col=(255, 255, 255), shade=(220, 228, 240)):
    for dx, dy, r in ((-150, 30, 90), (-70, -30, 120), (40, -60, 140), (150, 0, 110), (0, 40, 120), (-160, 60, 70), (180, 60, 80)):
        d.ellipse((x + (dx - r) * s, y + (dy - r + 14) * s, x + (dx + r) * s, y + (dy + r + 14) * s), fill=shade)
    for dx, dy, r in ((-150, 30, 90), (-70, -30, 120), (40, -60, 140), (150, 0, 110), (0, 40, 120), (-160, 60, 70), (180, 60, 80)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=col)


def elephant(d, x, y, s=1.0, col=(150, 150, 160)):
    d.ellipse((x - 60 * s, y - 40 * s, x + 60 * s, y + 30 * s), fill=col)
    d.ellipse((x + 40 * s, y - 50 * s, x + 90 * s, y), fill=col)
    d.line((x + 85 * s, y - 15 * s, x + 95 * s, y + 35 * s), fill=col, width=max(3, int(12 * s)))
    d.ellipse((x + 30 * s, y - 45 * s, x + 60 * s, y - 5 * s), fill=(125, 125, 135))
    for lx in (-40, -15, 15, 40):
        d.rectangle((x + lx * s - 8 * s, y + 15 * s, x + lx * s + 8 * s, y + 50 * s), fill=col)


def sea(d, t, y0=1150):
    d.rectangle((0, y0, W, H), fill=SEA)
    for i in range(10):
        yy = y0 + 20 + i * 45
        for k in range(8):
            xx = (k * 160 + t * 40 * (1 + i % 3)) % (W + 160) - 80
            d.arc((xx, yy, xx + 80, yy + 24), 200, 340, fill=(140, 195, 235), width=4)


def vapor(d, t, x0, x1, y0, y1, n=40, rise=1.0, col=(235, 245, 255), seed=1):
    rnd = np.random.RandomState(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1) + math.sin(t * 2 + i) * 10
        ph = (rnd.uniform(0, 1) + t * 0.18 * rise) % 1.0
        y = y1 - (y1 - y0) * ph; r = 5 + 6 * rnd.uniform()
        d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=3)


def make_cover(t=0.0):
    im = sky(t); d = ImageDraw.Draw(im)
    cloud_big(d, 540, 1000, 2.0)
    for i in range(5): elephant(d, 300 + i * 120, 1010 + (i % 2) * 40, 0.8)
    return cover(cinematic(im, light=(540, 1000), warm=(255, 240, 210), strength=0.6), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # a cloud full of elephants
        im = sky(t); d = ImageDraw.Draw(im)
        cloud_big(d, 470, 700 + math.sin(t) * 10, 2.0)
        n = int(1 + 7 * ease(min(1, p * 1.5)))
        for i in range(n):
            elephant(d, 200 + (i % 4) * 150, 600 + (i // 4) * 120 + math.sin(t * 2 + i) * 6, 0.95)
        big(d, 540, 260, "100", 200)
        if p > 0.3: tag(d, 540, 420, "פילים בענן אחד", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 480, 700, t=t)
    if k == 2:  # sun heats the sea, invisible vapor
        im = sky(t); d = ImageDraw.Draw(im); sea(d, t)
        sun(d, 820, 280, 100, t)
        vapor(d, t, 80, 640, 500, 1150, 45, seed=2)
        if p > 0.4: tag(d, 380, 420, "אדים שקופים", 64)
        return im
    if k == 3:  # warm air rises like a hot-air balloon
        im = sky(t); d = ImageDraw.Draw(im); sea(d, t, 1300)
        by = 1050 - ease(p) * 550
        d.ellipse((240, by - 260, 540, by + 40), fill=(235, 90, 60))
        for i in range(5): d.line((240 + i * 75, by - 110, 300 + i * 45, by + 120), fill=(200, 60, 40), width=6)
        d.polygon([(300, by + 20), (480, by + 20), (440, by + 110), (340, by + 110)], fill=(235, 90, 60))
        d.rectangle((345, by + 130, 435, by + 200), fill=(150, 100, 50))
        for i in range(4):
            ax = 650 + i * 60; ay = 1100 - ((t * 120 + i * 90) % 500)
            d.line((ax, ay + 80, ax, ay), fill=(255, 140, 60), width=10)
            d.polygon([(ax - 22, ay + 10), (ax + 22, ay + 10), (ax, ay - 25)], fill=(255, 140, 60))
        tag(d, 540, 300, "חם = קל = עולה", 64, fill=RED, tcol=WHITE)
        return im
    if k == 4:  # higher = colder: thermometer drops, vapor becomes droplets
        im = sky(t, (40, 90, 170), (170, 210, 240)); d = ImageDraw.Draw(im)
        tx = 150
        d.rounded_rectangle((tx - 25, 450, tx + 25, 1050), radius=25, fill=WHITE, outline=INK, width=4)
        d.ellipse((tx - 45, 1020, tx + 45, 1110), fill=RED)
        lvl = 1030 - (1 - ease(p)) * 520
        d.rectangle((tx - 12, lvl, tx + 12, 1040), fill=RED)
        rnd = np.random.RandomState(4)
        for i in range(70):
            x = rnd.uniform(300, 900); y = rnd.uniform(500, 1100); r = 7
            if y > 1100 - ease(p) * 650:
                d.ellipse((x - r, y - r, x + r, y + r), outline=(235, 245, 255), width=3)
            else:
                d.ellipse((x - r, y - r * 1.2, x + r, y + r), fill=(90, 160, 230))
        tag(d, 540, 300, "למעלה קר", 70)
        return im
    if k == 5:  # each droplet needs a speck of dust/salt (magnified)
        im = vgrad((20, 30, 60), (50, 70, 120)); d = ImageDraw.Draw(im)
        cx, cy, R = 470, 780, 300
        d.ellipse((cx - R - 20, cy - R - 20, cx + R + 20, cy + R + 20), fill=(60, 60, 70))
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(150, 200, 240))
        g = 0.3 + 0.7 * ease(min(1, p * 1.4))
        d.ellipse((cx - 150 * g, cy - 150 * g, cx + 150 * g, cy + 150 * g), fill=(60, 140, 220), outline=(220, 240, 255), width=6)
        d.polygon([(cx - 26, cy - 10), (cx + 4, cy - 34), (cx + 30, cy - 4), (cx + 10, cy + 28), (cx - 22, cy + 22)], fill=(130, 100, 70))
        d.ellipse((cx - 90 * g, cy - 110 * g, cx - 40 * g, cy - 60 * g), fill=(235, 248, 255))
        d.line((cx + 210, cy + 210, cx + 330, cy + 360), fill=(60, 60, 70), width=40)
        tag(d, 540, 300, "גרגר אבק או מלח", 62, fill=RED, tcol=WHITE)
        if p > 0.55: tag(d, 470, 1150, "בלי לכלוך – אין עננים", 50, fill=WHITE)
        return punch(im, 1 + 0.06 * ease(p), cx, cy, t=t)
    if k == 6:  # billions of droplets held up by rising air
        im = sky(t); d = ImageDraw.Draw(im)
        g = ease(min(1, p * 1.5))
        cloud_big(d, 470, 700, 0.8 + 1.0 * g)
        for i in range(5):
            ax = 230 + i * 100; ay = 1150 - ((t * 140 + i * 70) % 300)
            d.line((ax, ay + 70, ax, ay), fill=(255, 150, 70), width=9)
            d.polygon([(ax - 20, ay + 8), (ax + 20, ay + 8), (ax, ay - 22)], fill=(255, 150, 70))
        tag(d, 540, 300, "מיליארדי טיפות", 64)
        return im
    if k == 7:  # drops merge -> rain
        im = vgrad((80, 90, 110), (150, 160, 175)); d = ImageDraw.Draw(im)
        cloud_big(d, 470, 560, 1.6, col=(150, 155, 170), shade=(115, 120, 135))
        rnd = np.random.RandomState(9)
        for i in range(60):
            x = rnd.uniform(150, 800); ph = (rnd.uniform() + t * 0.9) % 1.0; y = 720 + ph * 600
            if p > 0.25: d.line((x, y, x - 8, y + 40), fill=(150, 200, 245), width=5)
        tag(d, 540, 260, "גשם!", 90, fill=BLUE if hasattr(v021, "BLUE") else GOLD, tcol=WHITE)
        if p > 0.6: tag(d, 470, 420, "מחר: למה השמיים כחולים?", 50, fill=GOLD, tcol=NAVY)
        return im


BLUE = v021.BLUE

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        sys.path.insert(0, os.path.join(ROOT, "tools")); import doctor_rig
        shots = [(1, 0.5), (1, 4), (2, 6), (3, 3), (4, 5), (5, 3), (5, 8), (6, 8), (7, 3), (7, 9)]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        starts = [0, 4, 13, 17, 23, 33, 44]
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 10, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=60)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 55, who="boy", prop="magnifier")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save("/tmp/f024.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "024.mp4"), ROOT, SUB_SIZE=60, DOCTOR=True, WHO="boy", PROP="magnifier")
        print(f"{total:.1f}s")
