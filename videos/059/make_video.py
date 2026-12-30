"""Video 059 (football short, Doctor Roni, original soniox voice) – גביע ז'ול רימה נגנב שוב בריו 1983 ולא נמצא עד היום.
Promised in the promo of 058. Facts: Wikipedia '1983 theft of the Jules Rimet Trophy' and 'Jules Rimet Trophy'; Fox News
'World Cup 2014: the mystery of the Jules Rimet trophy'; FourFourTwo 'Missing for 30 years'; AETV 16.7.2026; History UK
'19 December – World Cup is stolen'. Brazil won its third World Cup in 1970 and kept the trophy in perpetuity. On the night
of 19–20 December 1983 thieves overpowered the night watchman at the CBF headquarters in Rio de Janeiro and took it from a
bullet-proof glass case by breaking through its plywood backing (Fox: "broke through a plywood backing"; FourFourTwo:
"breached the trophy's bullet-proof glass casing"). It was claimed it was melted into gold bars (Argentine Juan Carlos
Hernández) – but it was not solid gold (gold-plated silver) and has never been recovered; a replica went to the CBF in 1984.
Promo: Ottorino Barassi (Italy) hid the trophy in a shoebox under his bed during World War II (Wikipedia 'Ottorino Barassi')."""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v058", os.path.join(ROOT, "videos", "058", "make_video.py"))
v058 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v058)
stadium, shadow, tag, big, trophy = v058.stadium, v058.shadow, v058.tag, v058.big, v058.trophy

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גביע העולם נעלם לתמיד",
    2: "ברזיל: 3 מונדיאלים",
    3: "ריו, דצמבר 1983",
    4: "הגב – מעץ דק!",
    5: "הותך? או מסתתר?",
}
COVER = ("1983", "גביע העולם נגנב בריו", "ועד היום לא נמצא!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
BRA, BRAN = (250, 215, 30), (20, 120, 60)   # yellow shirt, green number (team colours, no logos)
THIEF = (35, 35, 45)
WOOD, WOODD = (150, 100, 55), (100, 65, 35)
GLASS = (200, 230, 250)

# ------------------------------------------------------------------ background: CBF office at night, Rio outside
_BG = {}
def office():
    """Dark office: big window with Rio at night (Sugarloaf-like hills, sea with moon, city lights, palms),
    wooden floor, picture frames, a plinth for the trophy case."""
    if "o" in _BG: return _BG["o"].copy()
    im = vgrad((40, 38, 55), (70, 60, 60)); d = ImageDraw.Draw(im)
    wx0, wy0, wx1, wy1 = 80, 220, 1000, 860
    win = vgrad((15, 20, 60), (60, 50, 110), h=wy1 - wy0, w=wx1 - wx0).convert("RGB"); wd = ImageDraw.Draw(win)
    rnd = np.random.RandomState(9)
    for i in range(50):
        x, y = rnd.randint(0, wx1 - wx0), rnd.randint(0, 260); wd.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(240, 235, 220))
    wd.ellipse((90, 60, 170, 140), fill=(250, 240, 210))  # moon
    # far hills + Sugarloaf-like domes
    pts = [(0, 640)] + [(x, 420 - 40 * math.sin(x / 120) - 25 * math.sin(x / 47)) for x in range(0, 940, 20)] + [(920, 640)]
    wd.polygon(pts, fill=(35, 40, 75))
    wd.ellipse((560, 230, 720, 520), fill=(28, 32, 62)); wd.ellipse((690, 330, 800, 520), fill=(28, 32, 62))
    wd.line((640, 240, 745, 335), fill=(120, 120, 150), width=2)  # cable car wire
    # sea with moon reflection
    wd.rectangle((0, 470, 920, 640), fill=(20, 35, 80))
    for k in range(10): wd.line((110 + rnd.randint(-30, 30), 480 + k * 15, 150 + rnd.randint(-30, 30), 480 + k * 15), fill=(200, 190, 160), width=3)
    # city: buildings with lit windows on the shore
    for i in range(16):
        bx = i * 60 - 10; bh = 60 + (i * 37) % 120
        wd.rectangle((bx, 640 - bh, bx + 52, 640), fill=(25, 25, 45))
        for yy in range(640 - bh + 10, 630, 22):
            for xx in (bx + 8, bx + 28):
                if rnd.rand() > 0.45: wd.rectangle((xx, yy, xx + 10, yy + 10), fill=(250, 210, 120))
    for px in (40, 860):  # palms
        wd.line((px, 640, px + 15, 520), fill=(20, 25, 30), width=10)
        for a in range(6): wd.line((px + 15, 520, px + 15 + 70 * math.cos(a * 1.05), 520 + 35 * math.sin(a * 1.05) - 10), fill=(20, 35, 30), width=8)
    im.paste(win, (wx0, wy0))
    d.rectangle((wx0, wy0, wx1, wy1), outline=(110, 95, 80), width=14)
    d.line(((wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1), fill=(110, 95, 80), width=10)
    d.line((wx0, 540, wx1, 540), fill=(110, 95, 80), width=8)
    for x in (60, 830):  # curtains
        d.rectangle((x, 200, x + 190, 900), fill=(110, 30, 40)); [d.line((x + k, 200, x + k, 900), fill=(85, 20, 30), width=4) for k in range(20, 190, 40)]
    d.rectangle((0, 900, W, 1010), fill=(60, 52, 55))
    for i in range(4):  # framed photos of teams (abstract, no real people)
        fx = 120 + i * 230
        d.rectangle((fx, 925, fx + 150, 985), fill=(230, 220, 190), outline=(150, 120, 60), width=5)
        for k in range(5): d.ellipse((fx + 15 + k * 26, 945, fx + 35 + k * 26, 965), fill=BRA)
    d.rectangle((0, 1010, W, H), fill=(105, 70, 45))
    for y in range(1040, H, 70): d.line((0, y, W, y), fill=(85, 55, 35), width=3)
    im = im.convert("RGB"); _BG["o"] = im
    return im.copy()


def case(d, x, y, s=1.0, back_open=0.0, glass_glint=0.0):
    """Trophy display case: plinth + bullet-proof glass front + wooden back panel. (x, y) = floor under plinth.
    back_open 0..1: the wooden back splits apart (planks pushed out sideways)."""
    d.rectangle((x - 150 * s, y - 220 * s, x + 150 * s, y), fill=(70, 45, 30), outline=(40, 25, 15), width=6)  # plinth
    top = y - 220 * s
    # wooden back panel (drawn behind the trophy)
    if back_open < 1:
        off = 160 * s * back_open
        for i in range(4):
            px = x - 140 * s + i * 70 * s
            dx = -off if i < 2 else off
            d.rectangle((px + dx, top - 380 * s, px + 70 * s + dx, top), fill=WOOD if i % 2 else (160, 110, 60), outline=WOODD, width=3)
            d.line((px + dx + 15 * s, top - 300 * s, px + dx + 50 * s, top - 280 * s), fill=WOODD, width=2)
    else:
        d.rectangle((x - 140 * s, top - 380 * s, x + 140 * s, top), fill=(20, 20, 28))  # dark hole
    return top


def glass(im, x, top, s=1.0, a=0.35, crack=False):
    """Semi-transparent bullet-proof glass front over the case."""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle((x - 150 * s, top - 390 * s, x + 150 * s, top), fill=GLASS + (int(255 * a * 0.35),), outline=(230, 245, 255, 230), width=7)
    od.line((x - 110 * s, top - 360 * s, x - 40 * s, top - 260 * s), fill=(255, 255, 255, 160), width=8)
    od.line((x - 80 * s, top - 360 * s, x - 30 * s, top - 290 * s), fill=(255, 255, 255, 110), width=5)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def thief(d, x, y, s, t, arms="down", torch=False, face="smile"):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=THIEF, hair="none", arms=arms, face=face)
    hx, hy = x, y - 205 * s  # black beanie
    d.chord((hx - 36 * s, hy - 40 * s, hx + 36 * s, hy + 20 * s), 180, 360, fill=(20, 20, 25))
    if torch:
        for r in range(3):
            d.polygon([(x - 45 * s, y - 140 * s), (x - 300 * s, y - (220 - 25 * r) * s), (x - 300 * s, y - (80 + 25 * r) * s)], outline=(250, 235, 160), fill=None)
        d.polygon([(x - 45 * s, y - 140 * s), (x - 300 * s, y - 190 * s), (x - 300 * s, y - 110 * s)], fill=(200, 185, 120))
        d.rectangle((x - 60 * s, y - 150 * s, x - 30 * s, y - 130 * s), fill=(60, 60, 70))


def night(im, light=(420, 900), strength=0.85):
    return cinematic(im, light=light, warm=(255, 215, 160), strength=strength)


def crowd_brazil(d, t):
    for i, x0 in enumerate((150, 330, 510)):
        shadow(d, x0, 1240, 1.1)
        person(d, x0, 1240, 1.1, t, body=BRA, hair="dark", arms="up", face="smile")
        d.text((x0, 1240 - 120 * 1.1), str(8 + i), font=F(38), fill=BRAN, anchor="mm")


# ------------------------------------------------------------------ cover + scenes
def make_cover(t=0.0):
    im = office(); d = ImageDraw.Draw(im)
    top = case(d, 420, 1150, 1.0, back_open=1.0)
    im = glass(im, 420, top, 1.0); d = ImageDraw.Draw(im)
    thief(d, 760, 1230, 1.45, t, arms="hold", face="wow")
    trophy(d, 760, 1230 - 150 * 1.45, 0.5)
    return cover(night(im, (420, 1000)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: the trophy in the case fades away, a big "?" remains
        im = office(); d = ImageDraw.Draw(im)
        top = case(d, 420, 1150, 1.0)
        if p < 0.6:
            trophy(d, 420, top, 0.9 * (1 - 0.6 * ease(p / 0.6)), glow=True)
        else:
            big(d, 420, top - 190, "?", int(120 + 80 * ease((p - 0.6) * 2.5)))
        im = glass(im, 420, top); d = ImageDraw.Draw(im)
        im = night(im, (420, 950)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "גביע העולם", 110, fill=GOLD, tcol=NAVY)
        if p > 0.3: tag(d, 540, 470, "נעלם לתמיד!", 100, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.1 * ease(p), 420, 950, shake=8 if 0.55 < p < 0.7 else 0, t=t)
    if k == 2:  # Brazil 1970 – third World Cup, the cup is theirs forever
        im = stadium(); d = ImageDraw.Draw(im)
        crowd_brazil(d, t)
        trophy(d, 330, 1240 - 1.1 * 250, 0.6 + 0.08 * math.sin(t * 4), glow=p > 0.5)
        rnd = np.random.RandomState(int(t * 8) % 50)
        for i in range(40):  # confetti
            x = rnd.randint(0, 720); y = (rnd.randint(0, 1100) + int(t * 300)) % 1100 + 100
            d.rectangle((x, y, x + 12, y + 18), fill=[BRA, BRAN, (30, 60, 160), WHITE][i % 4])
        im = cinematic(im, light=(330, 1000), warm=(255, 230, 190), strength=0.7); d = ImageDraw.Draw(im)
        n = 1 + min(2, int(p * 3.5))
        tag(d, 540, 260, "ברזיל", 90)
        big(d, 540, 470, f"{n} מונדיאלים" if n > 1 else "מונדיאל 1", 120)
        if p > 0.6: tag(d, 540, 660, "1970: הגביע שלה לתמיד", 66, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.06 * ease(p) + (0.05 if p > 0.6 else 0), 330, 1000, shake=6 if 0.6 < p < 0.7 else 0, t=t)
    if k == 3:  # Rio, Dec 1983: case behind bullet-proof glass, then thieves sneak in with a torch
        im = office(); d = ImageDraw.Draw(im)
        top = case(d, 360, 1150, 1.0)
        trophy(d, 360, top, 0.9)
        if p > 0.5:
            q = ease((p - 0.5) * 2.2)
            for j, x0 in enumerate((1300, 1150)):
                thief(d, x0 - 520 * q, 1150, 1.35, t, torch=(j == 1))
        im = glass(im, 360, top); d = ImageDraw.Draw(im)
        im = night(im, (360, 950), 0.9); d = ImageDraw.Draw(im)
        tag(d, 540, 240, "ריו דה ז'ניירו, 1983", 66)
        tag(d, 540, 400, "זכוכית חסינת כדורים", 76, fill=GOLD, tcol=NAVY)
        if p > 0.55: tag(d, 540, 570, "ואז... גנבים", 84, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 420, 950, t=t)
    if k == 4:  # twist: the glass is strong – but the back is thin wood. Planks split, the cup is gone
        im = office(); d = ImageDraw.Draw(im)
        br = ease(max(0, p - 0.35) * 2.5)
        top = case(d, 360, 1150, 1.0, back_open=min(1.0, br) if br < 1 else 1.0)
        if p < 0.7: trophy(d, 360, top, 0.9)
        thief(d, 640, 1150, 1.4, t, arms="up" if p < 0.4 else "hold", face="wow")
        if p >= 0.7:
            trophy(d, 640, 1150 - 150 * 1.4, 0.5)
        if 0.35 < p < 0.6:  # wood splinters
            rnd = np.random.RandomState(int(t * 20) % 30)
            for i in range(14):
                a = rnd.rand() * 6.28; r = 60 + 200 * (p - 0.35) * 4
                cx, cy = 360 + r * math.cos(a), top - 200 + r * math.sin(a)
                d.rectangle((cx, cy, cx + 30, cy + 10), fill=WOOD)
        im = glass(im, 360, top); d = ImageDraw.Draw(im)
        im = night(im, (400, 950), 0.85); d = ImageDraw.Draw(im)
        if p < 0.35:
            tag(d, 540, 300, "הזכוכית: חזקה", 96, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 300, "אבל הגב – מעץ!", 104, fill=RED, tcol=WHITE)
        zoom = 1 + 0.16 * ease(max(0, p - 0.35) * 3)
        return punch(im, zoom, 380, 950, shake=12 if 0.35 < p < 0.5 else 0, t=t)
    if k == 5:  # ending: empty case + "?" ; melted or hidden? ; promo for tomorrow
        im = office(); d = ImageDraw.Draw(im)
        top = case(d, 360, 1150, 1.0, back_open=1.0)
        big(d, 360, top - 190, "?", int(170 + 15 * math.sin(t * 5)))
        im = glass(im, 360, top); d = ImageDraw.Draw(im)
        im = night(im, (360, 950), 0.85); d = ImageDraw.Draw(im)
        if p < 0.3:
            tag(d, 540, 260, "התיכו לזהב?", 96, fill=GOLD, tcol=NAVY)
            if p > 0.12: tag(d, 540, 430, "הוא בכלל לא זהב מלא!", 66, fill=RED, tcol=WHITE)
        elif p < 0.68:
            tag(d, 540, 240, "עד היום – לא נמצא", 84, fill=RED, tcol=WHITE)
            tag(d, 540, 410, "1. הותך   2. מסתתר", 70, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 260, "1. הותך   2. מסתתר", 70, fill=GOLD, tcol=NAVY)
            tag(d, 540, 430, "מחר: הגביע מתחת למיטה", 60, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 360, 950, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.3), (1, 1.9), (2, 1), (2, 6.5), (3, 2), (3, 7.5), (4, 1.5), (4, 4.5), (4, 7.5), (5, 2), (5, 10)]
        durs = {1: 2.4, 2: 8.1, 3: 9.2, 4: 8.9, 5: 12.0}
        starts = [0, 2.1, 9.9, 18.8, 27.4]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = sys.argv[2] if len(sys.argv) > 2 else D
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            im = doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 39, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f059_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save(f"{sp}/f059.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "059.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
