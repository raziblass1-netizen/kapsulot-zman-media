"""Video 058 (football short, Doctor Roni, original soniox voice) – פיקלס, הכלב שמצא את גביע העולם הגנוב.
Facts (Wikipedia 'Pickles (dog)' and '1966 theft of the Jules Rimet Trophy'; FIFA 'Pickles and the stolen World Cup' 20.3.2020;
Sports Illustrated, Irish Times): the Jules Rimet Trophy was stolen on Sunday 20 March 1966 from the Stampex stamp exhibition
at Methodist Central Hall, Westminster, London – four months before the 1966 World Cup in England. On Sunday 27 March 1966
David Corbett took his black-and-white collie Pickles for a walk in Beulah Hill, Upper Norwood (south London); Pickles sniffed
out a parcel wrapped in newspaper and string by the wheel of a parked car (FIFA quote: "against my neighbour's car wheel").
Corbett: "I personally thought it was a bomb"; he tore the paper and saw the trophy. Police briefly suspected him ("I was the
A1 suspect"). England won the World Cup; Pickles was invited to the celebration banquet. Promo: the trophy was stolen again
in Rio in December 1983 and never recovered (Wikipedia 'Pickles (dog)')."""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v056", os.path.join(ROOT, "videos", "056", "make_video.py"))
v056 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v056)
stadium, shadow, ball, tag, big, policeman = v056.stadium, v056.shadow, v056.ball, v056.tag, v056.big, v056.policeman

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "כלב מצא את גביע העולם",
    2: "לונדון, מרץ 1966",
    3: "פיקלס מרחרח חבילה...",
    4: "פצצה? לא – הגביע!",
    5: "מי הגיבור? 1 או 2",
}
COVER = ("1966", "גביע העולם נגנב בלונדון", "וכלב מצא אותו!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
GOLDT = (240, 190, 60)
GOLDD = (170, 120, 30)
COAT = (120, 95, 70)     # David's coat
PAPER = (225, 220, 200)


# ------------------------------------------------------------------ backgrounds
_BG = {}
def street():
    """South-London street at dusk: sky with moon, far hills with trees, row of houses, hedge, pavement, road, lamp posts."""
    if "s" in _BG: return _BG["s"].copy()
    im = vgrad((30, 34, 80), (235, 140, 90)); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(5)
    for i in range(40):
        x, y = rnd.randint(0, W), rnd.randint(40, 420); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(240, 235, 220))
    d.ellipse((800, 140, 900, 240), fill=(250, 240, 210))
    # far hills + tiny trees (horizon)
    for k, (yb, col) in enumerate(((640, (70, 60, 90)), (700, (60, 70, 80)))):
        pts = [(0, H)] + [(x, yb - 50 * math.sin(x / 170 + k) - 30 * math.sin(x / 63 + 2 * k)) for x in range(0, W + 20, 20)] + [(W, H)]
        d.polygon(pts, fill=col)
        for x in range(10 + 30 * k, W, 46):
            y = yb - 50 * math.sin(x / 170 + k) - 30 * math.sin(x / 63 + 2 * k)
            d.ellipse((x - 14, y - 34, x + 14, y + 2), fill=tuple(c - 15 for c in col))
    # row of brick houses with lit windows
    for i in range(6):
        x0 = -40 + i * 190; hgt = 260 + (i % 3) * 30
        d.rectangle((x0, 900 - hgt, x0 + 180, 900), fill=(130 - 10 * (i % 2), 70, 55))
        d.polygon([(x0 - 10, 900 - hgt), (x0 + 90, 900 - hgt - 90), (x0 + 190, 900 - hgt)], fill=(60, 50, 55))
        d.rectangle((x0 + 120, 900 - hgt - 70, x0 + 145, 900 - hgt - 20), fill=(90, 60, 50))  # chimney
        for wx in (x0 + 25, x0 + 105):
            for wy in (900 - hgt + 40, 900 - hgt + 140):
                lit = rnd.rand() > 0.35
                d.rectangle((wx, wy, wx + 50, wy + 60), fill=(250, 210, 120) if lit else (50, 55, 75), outline=(230, 225, 215), width=4)
        d.rectangle((x0 + 70, 820, x0 + 110, 900), fill=(30, 60, 110))  # door
    # hedge
    for x in range(-20, W + 40, 34):
        d.ellipse((x - 30, 860 - rnd.randint(0, 20), x + 30, 940), fill=(35, 95 + rnd.randint(0, 25), 45))
    d.rectangle((0, 920, W, 960), fill=(35, 100, 45))
    # pavement + kerb + road
    d.rectangle((0, 960, W, 1110), fill=(150, 145, 140))
    for x in range(0, W, 120): d.line((x, 960, x - 40, 1110), fill=(125, 120, 118), width=3)
    d.rectangle((0, 1110, W, 1130), fill=(200, 195, 185))
    d.rectangle((0, 1130, W, H), fill=(60, 62, 70))
    for x in range(40, W, 220): d.rectangle((x, 1560, x + 120, 1575), fill=(230, 225, 200))
    for x in (90, 990):  # lamp posts
        d.line((x, 1110, x, 640), fill=(30, 30, 35), width=12)
        d.rectangle((x - 22, 600, x + 22, 650), fill=(255, 225, 150))
    im = im.convert("RGB")
    glow = Image.new("RGB", (W // 4, H // 4)); gd = ImageDraw.Draw(glow)
    for x in (90, 990): gd.ellipse((x / 4 - 40, 625 / 4 - 40, x / 4 + 40, 625 / 4 + 40), fill=(170, 140, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(16)).resize((W, H))
    im = Image.fromarray(np.clip(np.asarray(im, np.int16) + np.asarray(glow, np.int16) // 2, 0, 255).astype(np.uint8))
    _BG["s"] = im
    return im.copy()


def hall():
    """Exhibition hall: big arched windows with the London skyline (Big Ben) outside, columns, stamp frames, red carpet."""
    if "h" in _BG: return _BG["h"].copy()
    im = vgrad((60, 45, 40), (110, 85, 65)); d = ImageDraw.Draw(im)
    for i, x0 in enumerate((60, 420, 780)):  # arched windows with skyline
        d.rectangle((x0, 300, x0 + 240, 760), fill=(40, 50, 100))
        d.pieslice((x0, 180, x0 + 240, 420), 180, 360, fill=(40, 50, 100))
        for k in range(5):
            bx = x0 + 10 + k * 48; bh = 60 + (k * 37 + i * 20) % 90
            d.rectangle((bx, 760 - bh, bx + 40, 760), fill=(25, 30, 60))
        if i == 1:  # Big Ben far away
            d.rectangle((x0 + 100, 470, x0 + 140, 760), fill=(30, 35, 65)); d.polygon([(x0 + 95, 470), (x0 + 120, 420), (x0 + 145, 470)], fill=(30, 35, 65))
            d.ellipse((x0 + 106, 490, x0 + 134, 518), fill=(240, 220, 150))
        d.line((x0 + 120, 200, x0 + 120, 760), fill=(200, 180, 140), width=6); d.line((x0, 520, x0 + 240, 520), fill=(200, 180, 140), width=6)
        d.rectangle((x0, 300, x0 + 240, 760), outline=(200, 180, 140), width=8)
    for x in (20, 370, 730, 1060):  # columns
        d.rectangle((x - 22, 140, x + 22, 1000), fill=(190, 170, 140)); d.rectangle((x - 32, 140, x + 32, 170), fill=(210, 190, 160))
    rnd = np.random.RandomState(2)
    for i in range(10):  # stamp frames on the wall
        x = 40 + i * 104; y = 830 + (i % 2) * 70
        d.rectangle((x, y, x + 80, y + 56), fill=(240, 235, 220), outline=(120, 90, 50), width=4)
        d.rectangle((x + 14, y + 10, x + 66, y + 46), fill=[(180, 60, 60), (60, 90, 170), (70, 140, 80)][i % 3])
    d.rectangle((0, 1000, W, H), fill=(95, 70, 55))
    d.polygon([(380, 1000), (700, 1000), (1000, H), (80, H)], fill=(150, 30, 40))  # red carpet
    im = im.convert("RGB"); _BG["h"] = im
    return im.copy()


# ------------------------------------------------------------------ props & characters
def trophy(d, x, y, s=1.0, glow=False):
    """Simple gold winged figure holding a cup on a blue base (no logos)."""
    if glow:
        for r in range(6, 0, -1):
            d.ellipse((x - 70 * s * r / 3, y - 200 * s - 50 * s * r / 3, x + 70 * s * r / 3, y - 80 * s + 40 * s * r / 3), fill=(255, 230, 140) if r < 2 else None, outline=(255, 220, 120))
    d.rectangle((x - 45 * s, y - 50 * s, x + 45 * s, y), fill=(40, 70, 160), outline=GOLDD, width=max(2, int(4 * s)))
    d.polygon([(x - 30 * s, y - 50 * s), (x + 30 * s, y - 50 * s), (x + 14 * s, y - 150 * s), (x - 14 * s, y - 150 * s)], fill=GOLDT, outline=GOLDD)
    d.polygon([(x - 12 * s, y - 140 * s), (x - 75 * s, y - 230 * s), (x - 20 * s, y - 175 * s)], fill=GOLDT, outline=GOLDD)  # wings
    d.polygon([(x + 12 * s, y - 140 * s), (x + 75 * s, y - 230 * s), (x + 20 * s, y - 175 * s)], fill=GOLDT, outline=GOLDD)
    d.ellipse((x - 14 * s, y - 175 * s, x + 14 * s, y - 147 * s), fill=GOLDT, outline=GOLDD)
    d.polygon([(x - 50 * s, y - 250 * s), (x + 50 * s, y - 250 * s), (x + 24 * s, y - 185 * s), (x - 24 * s, y - 185 * s)], fill=GOLDT, outline=GOLDD)  # cup
    d.ellipse((x - 50 * s, y - 262 * s, x + 50 * s, y - 238 * s), fill=(255, 220, 110), outline=GOLDD)
    d.line((x - 30 * s, y - 230 * s, x - 18 * s, y - 195 * s), fill=(255, 245, 200), width=max(2, int(5 * s)))


def parcel(d, x, y, s=1.0, open_=0.0):
    """Newspaper parcel tied with string; open_ 0..1 tears the paper and shows gold."""
    d.rounded_rectangle((x - 70 * s, y - 110 * s, x + 70 * s, y), radius=int(14 * s), fill=PAPER, outline=(150, 145, 130), width=3)
    for i in range(5): d.line((x - 55 * s, y - 95 * s + i * 18 * s, x + 50 * s, y - 95 * s + i * 18 * s), fill=(150, 150, 150), width=max(1, int(3 * s)))
    d.line((x, y - 110 * s, x, y), fill=(140, 100, 50), width=max(2, int(5 * s)))
    d.line((x - 70 * s, y - 55 * s, x + 70 * s, y - 55 * s), fill=(140, 100, 50), width=max(2, int(5 * s)))
    if open_ > 0:
        r = 50 * s * open_
        d.polygon([(x - r, y - 60 * s), (x - r * 0.3, y - 60 * s - r), (x + r, y - 70 * s), (x + r * 0.4, y - 60 * s + r * 0.6)], fill=GOLDT, outline=GOLDD)


def car(d, x, y, s=1.0):
    """1960s small car seen from the side; (x, y) = ground under the front wheel."""
    c = (150, 30, 40)
    d.rounded_rectangle((x - 40 * s, y - 120 * s, x + 340 * s, y - 40 * s), radius=int(30 * s), fill=c)
    d.rounded_rectangle((x + 60 * s, y - 185 * s, x + 260 * s, y - 110 * s), radius=int(36 * s), fill=c)
    d.rounded_rectangle((x + 80 * s, y - 172 * s, x + 155 * s, y - 120 * s), radius=int(14 * s), fill=(170, 200, 220))
    d.rounded_rectangle((x + 165 * s, y - 172 * s, x + 240 * s, y - 120 * s), radius=int(14 * s), fill=(170, 200, 220))
    d.rectangle((x - 40 * s, y - 70 * s, x + 340 * s, y - 60 * s), fill=(220, 220, 225))
    d.ellipse((x - 34 * s, y - 108 * s, x - 10 * s, y - 84 * s), fill=(255, 240, 180))
    for wx in (x + 20 * s, x + 270 * s):
        d.ellipse((wx - 45 * s, y - 90 * s, wx + 45 * s, y), fill=(25, 25, 30)); d.ellipse((wx - 20 * s, y - 65 * s, wx + 20 * s, y - 25 * s), fill=(180, 180, 190))


def pickles(d, x, y, s=1.0, t=0.0, run=False, sniff=0.0, flip=False, medal=False):
    """Black-and-white collie. (x, y) = ground. Faces left unless flip. sniff 0..1 lowers the head."""
    k = 1 if flip else -1
    B, Wt = (25, 25, 30), (245, 245, 240)
    ph = t * 14 if run else t * 2
    for i, lx in enumerate((-60, -35, 35, 60)):
        sw = math.sin(ph + i * 1.6) * (22 if run else 3) * s
        d.line((x + k * lx * s, y - 55 * s, x + k * lx * s + sw, y), fill=Wt if i in (0, 1) else B, width=int(15 * s))
    d.ellipse((x - 90 * s, y - 120 * s, x + 90 * s, y - 45 * s), fill=B)
    d.ellipse((x + k * 25 * s - 45 * s, y - 100 * s, x + k * 25 * s + 45 * s, y - 50 * s), fill=Wt)  # white belly
    wag = math.sin(t * 18) * 18 * s
    d.line((x - k * 85 * s, y - 95 * s, x - k * 140 * s, y - 140 * s + wag), fill=B, width=int(16 * s))
    d.ellipse((x - k * 140 * s - 10 * s, y - 150 * s + wag, x - k * 140 * s + 10 * s, y - 130 * s + wag), fill=Wt)
    hy = y - 150 * s + 70 * s * sniff; hx = x + k * 95 * s
    d.ellipse((hx - 42 * s, hy - 40 * s, hx + 42 * s, hy + 38 * s), fill=B)
    d.polygon([(hx + k * 20 * s, hy - 12 * s), (hx + k * 78 * s, hy + 18 * s), (hx + k * 20 * s, hy + 34 * s)], fill=Wt)  # white muzzle
    d.ellipse((hx + k * 70 * s - 9 * s, hy + 9 * s, hx + k * 70 * s + 9 * s, hy + 27 * s), fill=B)  # nose
    d.ellipse((hx + k * 18 * s - 7 * s, hy - 14 * s, hx + k * 18 * s + 7 * s, hy), fill=(250, 250, 250)); d.ellipse((hx + k * 18 * s - 3 * s, hy - 10 * s, hx + k * 18 * s + 4 * s, hy - 3 * s), fill=B)
    d.polygon([(hx - k * 20 * s, hy - 30 * s), (hx - k * 5 * s, hy - 68 * s), (hx + k * 6 * s, hy - 30 * s)], fill=B)  # ear
    d.line((hx - 30 * s, hy + 34 * s, hx + 20 * s, hy + 40 * s), fill=(200, 40, 40), width=max(2, int(7 * s)))  # red collar
    if medal:
        d.line((hx - 10 * s, hy + 40 * s, hx - 4 * s, hy + 80 * s), fill=(40, 80, 190), width=max(2, int(6 * s)))
        d.ellipse((hx - 22 * s, hy + 70 * s, hx + 14 * s, hy + 106 * s), fill=(220, 220, 230), outline=(150, 150, 160), width=3)


def david(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=COAT, hair="dark", arms=arms, face=face)


def dusk(im, light=(420, 1050)):
    return cinematic(im, light=light, warm=(255, 215, 160), strength=0.8)


# ------------------------------------------------------------------ cover + scenes
def make_cover(t=0.0):
    im = street(); d = ImageDraw.Draw(im)
    car(d, 120, 1240, 1.25)
    parcel(d, 470, 1250, 1.2, open_=1.0)
    trophy(d, 470, 1190, 0.55, glow=True)
    pickles(d, 700, 1250, 1.25, t, sniff=0.6)
    return cover(dusk(im, (520, 1100)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: dog + parcel + gold glowing out
        im = street(); d = ImageDraw.Draw(im)
        car(d, 60, 1240, 1.25)
        parcel(d, 420, 1250, 1.2, open_=ease(p * 1.5))
        if p > 0.4: trophy(d, 420, 1180, 0.55 * ease((p - 0.4) * 2.5), glow=True)
        pickles(d, 700, 1250, 1.25, t, sniff=0.5 + 0.3 * math.sin(t * 6))
        im = dusk(im, (440, 1100)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "כלב אחד מצא", 100, fill=GOLD, tcol=NAVY)
        if p > 0.35: tag(d, 540, 470, "את גביע העולם!", 92, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 440, 1050, shake=6 if 0.35 < p < 0.5 else 0, t=t)
    if k == 2:  # March 1966, exhibition in London – the case is empty
        im = hall(); d = ImageDraw.Draw(im)
        gone = p > 0.55
        d.rectangle((300, 1000, 560, 1240), fill=(80, 55, 40), outline=(50, 35, 25), width=6)  # plinth
        if not gone: trophy(d, 430, 990, 0.9)
        d.rectangle((310, 700, 550, 1000), outline=(220, 235, 245), width=6)  # glass case
        if gone:
            for a in range(7):
                ang = a * 0.9; d.line((430, 850, 430 + 130 * math.cos(ang), 850 + 140 * math.sin(ang)), fill=(230, 240, 250), width=3)
            big(d, 430, 860, "?", 160)
        im = cinematic(im, light=(430, 950), warm=(255, 225, 170), strength=0.8); d = ImageDraw.Draw(im)
        tag(d, 540, 230, "לונדון, מרץ 1966", 66)
        if p < 0.55: tag(d, 540, 400, "4 חודשים למונדיאל", 72, fill=GOLD, tcol=NAVY)
        else: tag(d, 540, 400, "הגביע נגנב!", 104, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p) + (0.08 if gone else 0), 430, 900, shake=10 if 0.55 < p < 0.68 else 0, t=t)
    if k == 3:  # a week later: David walks Pickles, Pickles runs to the parcel by the car wheel
        im = street(); d = ImageDraw.Draw(im)
        car(d, 40, 1240, 1.15)
        parcel(d, 380, 1250, 1.0)
        q = ease(min(1, p * 1.4))
        dx = 1000 - 380 * q
        david(d, 1040 - 300 * q, 1250, 1.2, t, arms="down")
        pickles(d, dx - 60 * ease(max(0, p - 0.6) * 2.5), 1250, 1.05, t, run=p < 0.75, sniff=0.8 if p > 0.75 else 0.0)
        d.line((dx + 20, 1130, 1040 - 300 * q - 40, 1110), fill=(120, 40, 40), width=4)  # lead
        im = dusk(im, (480, 1100)); d = ImageDraw.Draw(im)
        tag(d, 540, 260, "שבוע אחר כך", 70)
        tag(d, 540, 420, "פיקלס", 120, fill=GOLD, tcol=NAVY)
        if p > 0.7: tag(d, 540, 590, "מה זה שם?!", 78, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.6) * 2.5), 420, 1100, t=t)
    if k == 4:  # bomb? -> the World Cup! -> police suspect David (twist punch)
        im = street(); d = ImageDraw.Draw(im)
        reveal = p > 0.35
        david(d, 330, 1250, 1.35, t, arms="up" if reveal else "down", face="wow")
        if reveal: trophy(d, 330, 960, 0.75, glow=p < 0.7)
        else: parcel(d, 330, 1150, 0.7)
        pickles(d, 600, 1250, 1.0, t, flip=False)
        if p > 0.68:
            q = ease(min(1, (p - 0.68) * 4))
            policeman(d, 1050 - 250 * q, 1250, 1.3, t, arms="point")
        im = dusk(im, (380, 1050)); d = ImageDraw.Draw(im)
        if not reveal: tag(d, 540, 300, "פצצה?!", 120, fill=RED, tcol=WHITE)
        elif p < 0.68: tag(d, 540, 300, "גביע העולם!", 110, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 300, "החשוד: דייוויד!", 92, fill=RED, tcol=WHITE)
        zoom = 1 + 0.14 * ease(max(0, p - 0.35) * 3) + 0.06 * ease(max(0, p - 0.68) * 4)
        return punch(im, zoom, 380, 1000, shake=10 if (0.35 < p < 0.45 or 0.68 < p < 0.76) else 0, t=t)
    if k == 5:  # England champions, Pickles at the party + question
        im = stadium(); d = ImageDraw.Draw(im)
        for i, x0 in enumerate((180, 560)):
            shadow(d, x0, 1250, 1.15)
            person(d, x0, 1250, 1.15, t, body=(245, 245, 250), hair="dark", arms="up", face="smile")
            d.text((x0, 1250 - 120 * 1.15), str(9 + i), font=F(38), fill=(200, 30, 40), anchor="mm")
        trophy(d, 180, 1250 - 1.15 * 250, 0.55)
        pickles(d, 380, 1250, 1.05, t, flip=True, medal=True)
        rnd = np.random.RandomState(int(t * 8) % 50)
        for i in range(40):  # confetti
            x = rnd.randint(0, 720); y = (rnd.randint(0, 1200) + int(t * 300)) % 1200 + 100
            d.rectangle((x, y, x + 12, y + 18), fill=[(200, 30, 40), (245, 245, 250), (30, 60, 160), GOLD][i % 4])
        im = cinematic(im, light=(400, 1050), warm=(255, 230, 190), strength=0.7); d = ImageDraw.Draw(im)
        if p < 0.45:
            tag(d, 540, 300, "אנגליה אלופה!", 100, fill=GOLD, tcol=NAVY)
            tag(d, 540, 470, "ופיקלס במסיבה", 76)
        else:
            tag(d, 540, 280, "מי הגיבור?", 104, fill=GOLD, tcol=NAVY)
            tag(d, 540, 450, "1. פיקלס   2. המשטרה", 64)
            if p > 0.55: tag(d, 540, 610, "מחר: הגביע נגנב שוב", 58, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 400, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2.0), (2, 2), (2, 7), (3, 2), (3, 7), (4, 2), (4, 5.5), (4, 8.6), (5, 2), (5, 8)]
        durs = {1: 2.8, 2: 8.5, 3: 8.6, 4: 9.6, 5: 9.8}
        starts = [0, 2.5, 10.7, 19.0, 28.3]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = sys.argv[2] if len(sys.argv) > 2 else D
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            im = doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 38, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f058_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save(f"{sp}/f058.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "058.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
