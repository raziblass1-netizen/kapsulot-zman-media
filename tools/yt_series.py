"""Shared drawing helpers for the YouTube series (2026-12-29):
מה היה קורה אם (YT01...), עובדות על המוח (YT02...), סודות של מותגים (YT03...).
Fast look: cine() = precomputed vignette + warm spot via cv2 (uint8), much cheaper than anim_lib.cinematic per frame."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from anim_lib import W, H, FB, GOLD, NAVY, WHITE, RED, vgrad, ease

F = lambda n: ImageFont.truetype(FB, n)
_VIG = {}


def cine(im, light=(540, 1000), strength=1.0):
    key = (light, strength)
    if key not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dist = np.sqrt(((xx - light[0]) / 700) ** 2 + ((yy - light[1]) / 900) ** 2)
        m = np.clip(1.18 - 0.62 * dist * strength, 0.35, 1.08)
        _VIG[key] = np.dstack([m * 1.03, m, m * 0.95]).astype(np.float32)
    a = np.asarray(im.convert("RGB"))
    out = cv2.multiply(a.astype(np.float32), _VIG[key])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    w = d.textlength(txt, font=F(size), direction="rtl")
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=F(size), fill=tcol, anchor="mm", direction="rtl")


def big(d, x, y, txt, size=180, col=GOLD, rtl=True):
    kw = dict(direction="rtl") if rtl else {}
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), **kw)


# ---------------------------------------------------------------- space / earth
def space_bg(t, seed=5):
    im = vgrad((4, 8, 26), (18, 24, 60)); d = ImageDraw.Draw(im)
    r = np.random.RandomState(seed)
    for _ in range(260):
        x, y = r.randint(0, W), r.randint(0, H); s = r.choice([1, 1, 2, 3])
        tw = 0.6 + 0.4 * math.sin(t * 3 + x)
        c = int(160 + 90 * tw); d.ellipse((x - s, y - s, x + s, y + s), fill=(c, c, min(255, c + 20)))
    # faint galaxy band + far planet (horizon depth)
    d.ellipse((760, 140, 900, 280), fill=(170, 110, 80)); d.arc((720, 190, 940, 230), 0, 360, fill=(220, 190, 150), width=4)
    return im


_CONT = [  # continent blobs on a lon/lat grid (lon 0..360, lat -90..90): (lon, lat, w, h)
    (20, 10, 60, 70), (40, 45, 50, 30), (100, 45, 90, 40), (120, 10, 40, 30), (150, -25, 40, 30),
    (260, 40, 60, 40), (290, -15, 40, 50), (300, 60, 30, 20), (190, 30, 70, 40), (215, -10, 50, 40), (330, 20, 50, 50), (250, -45, 40, 25), (80, -20, 40, 40), (0, -78, 360, 16), (180, -78, 360, 16), (60, 72, 80, 14)]


def globe(im, cx, cy, r, rot, water_poles=0.0, night=0.0, glow=True):
    """Draws a rotating earth. rot in degrees. water_poles 0..1 morphs to the spin-free planet (oceans at the poles,
    one big land belt at the equator). night 0..1 darkens the left half."""
    layer = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=(30, 100, 190, 255))
    if water_poles < 1:
        for lon, lat, w, h in _CONT:
            for dl in (0,):
                L = (lon + rot + 180) % 360 - 180
                if -95 < L < 95:
                    x = r + r * math.sin(math.radians(max(-89, min(89, L)))) * math.cos(math.radians(lat))
                    y = r - r * math.sin(math.radians(lat))
                    sx = w / 180 * r * math.cos(math.radians(L)) * 1.2; sy = h / 180 * r * 1.3
                    if sx > 2:
                        a = int(255 * (1 - water_poles))
                        d.ellipse((x - sx, y - sy, x + sx, y + sy), fill=(70, 150, 70, a))
                        d.ellipse((x - sx * 0.5, y - sy * 0.6, x + sx * 0.4, y), fill=(150, 130, 80, a))
    if water_poles > 0:
        q = ease(water_poles)
        band = int(r * 0.55 * q)
        d.rectangle((0, r - band, 2 * r, r + band), fill=(150, 125, 75, int(255 * q)))
        d.rectangle((0, r - band // 3, 2 * r, r + band // 3), fill=(110, 140, 70, int(255 * q)))
    # clouds
    for i in range(7):
        a = (rot * 1.3 + i * 51) % 360 - 180
        if -90 < a < 90:
            x = r + r * 0.92 * math.sin(math.radians(a)); y = r * (0.3 + 0.2 * i % 1.5)
            d.ellipse((x - 50, y - 12, x + 50, y + 12), fill=(255, 255, 255, 150))
    # shading + night
    sh = Image.new("L", (2 * r, 2 * r), 0); sd = ImageDraw.Draw(sh)
    for i in range(40):
        k = i / 40; sd.ellipse((int(r * 0.2 + k * r * 0.6), int(r * 0.15 + k * r * 0.5), int(2 * r - k * r * 0.2), int(2 * r - k * r * 0.25)), fill=int(255 * k))
    dark = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 20, 0)); dark.putalpha(sh.point(lambda v: int((255 - v) * 0.55)))
    layer = Image.alpha_composite(layer, dark)
    if night > 0:
        nm = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(nm).rectangle((0, 0, r, 2 * r), fill=int(210 * night))
        layer = Image.alpha_composite(layer, Image.merge("RGBA", (*[Image.new("L", (2 * r, 2 * r), 5)] * 3, nm)))
    mask = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    if glow:
        g = ImageDraw.Draw(im)
        for i in range(10, 0, -1):
            c = (40 + i * 6, 90 + i * 8, 200)
            g.ellipse((cx - r - i * 3, cy - r - i * 3, cx + r + i * 3, cy + r + i * 3), outline=c, width=3)
    im.paste(layer, (cx - r, cy - r), Image.composite(layer.split()[3], Image.new("L", mask.size, 0), mask))


def plane(d, x, y, s=1.0, col=(235, 238, 245)):
    d.ellipse((x - 70 * s, y - 12 * s, x + 70 * s, y + 12 * s), fill=col)
    d.polygon([(x - 10 * s, y), (x + 20 * s, y - 50 * s), (x + 34 * s, y - 50 * s), (x + 22 * s, y)], fill=col)
    d.polygon([(x - 10 * s, y), (x + 20 * s, y + 50 * s), (x + 34 * s, y + 50 * s), (x + 22 * s, y)], fill=col)
    d.polygon([(x - 66 * s, y), (x - 80 * s, y - 30 * s), (x - 70 * s, y - 30 * s), (x - 52 * s, y)], fill=col)


def land_bg(t, sky=((120, 180, 235), (210, 230, 245))):
    """Day landscape with 3 depth layers: far mountains, hills with trees, near ground with stones/grass."""
    im = vgrad(*sky); d = ImageDraw.Draw(im)
    d.ellipse((800, 160, 920, 280), fill=(255, 240, 180))
    for i in range(4):
        x = (i * 330 + t * 20) % (W + 300) - 150
        d.ellipse((x, 260 + i * 40, x + 220, 320 + i * 40), fill=(255, 255, 255))
    pts = [(0, 760)] + [(x, 640 - 90 * abs(math.sin(x / 140))) for x in range(0, W + 40, 40)] + [(W, 760)]
    d.polygon(pts, fill=(150, 160, 190))
    d.polygon([(0, 900)] + [(x, 780 - 40 * math.sin(x / 90)) for x in range(0, W + 30, 30)] + [(W, 900)], fill=(110, 160, 90))
    for x in range(20, W, 70):
        y = 790 - 40 * math.sin(x / 90)
        d.rectangle((x - 3, y - 20, x + 3, y), fill=(90, 60, 40)); d.ellipse((x - 18, y - 52, x + 18, y - 14), fill=(60, 120, 60))
    d.rectangle((0, 900, W, H), fill=(120, 170, 85))
    r = np.random.RandomState(9)
    for _ in range(90):
        x, y = r.randint(0, W), r.randint(920, 1900)
        if r.rand() < 0.3: d.ellipse((x - 10, y - 6, x + 10, y + 6), fill=(150, 150, 150))
        else: d.line((x, y, x + 4, y - 18), fill=(80, 140, 60), width=3)
    return im


def house(d, x, y, s=1.0, col=(235, 220, 190), roof=(190, 70, 55), tilt=0.0):
    w, h = 150 * s, 120 * s; dx = tilt * h
    d.polygon([(x - w / 2, y), (x + w / 2, y), (x + w / 2 + dx, y - h), (x - w / 2 + dx, y - h)], fill=col)
    d.polygon([(x - w / 2 - 15 * s + dx, y - h), (x + w / 2 + 15 * s + dx, y - h), (x + dx * 1.4, y - h - 80 * s)], fill=roof)
    d.rectangle((x - 20 * s + dx * 0.3, y - 60 * s, x + 20 * s + dx * 0.3, y), fill=(120, 80, 50))


# ---------------------------------------------------------------- brain / body
PINK, PINK_D = (245, 160, 175), (205, 110, 130)


def brain(d, cx, cy, s=1.0, t=0.0, glow=0.0):
    rr = lambda a, b, c, e: d.ellipse((cx + a * s, cy + b * s, cx + c * s, cy + e * s), fill=PINK, outline=PINK_D, width=max(2, int(5 * s)))
    rr(-230, -150, 20, 120); rr(-20, -160, 230, 110); rr(-180, -40, 180, 170)
    d.ellipse((cx - 60 * s, cy + 110 * s, cx + 80 * s, cy + 220 * s), fill=(225, 135, 150), outline=PINK_D, width=max(2, int(5 * s)))
    d.line((cx, cy - 150 * s, cx + 6 * s, cy + 100 * s), fill=PINK_D, width=max(2, int(6 * s)))
    for i in range(9):
        a = i * 0.7
        x0 = cx + (-180 + (i % 3) * 120) * s; y0 = cy + (-90 + (i // 3) * 70) * s
        d.arc((x0, y0, x0 + 110 * s, y0 + 60 * s), 200 + 20 * math.sin(a), 340, fill=PINK_D, width=max(2, int(5 * s)))
    if glow > 0:
        r = np.random.RandomState(int(t * 10))
        for _ in range(int(30 * glow)):
            x = cx + r.randint(-200, 200) * s; y = cy + r.randint(-130, 130) * s
            x2 = x + r.randint(-80, 80) * s; y2 = y + r.randint(-60, 60) * s
            d.line((x, y, x2, y2), fill=(255, 245, 140), width=max(2, int(4 * s)))
            d.ellipse((x2 - 7 * s, y2 - 7 * s, x2 + 7 * s, y2 + 7 * s), fill=(255, 255, 200))


def lab_bg(t):
    """Lab interior with a window (horizon: city + hills), shelves with flasks, floor tiles."""
    im = vgrad((30, 44, 70), (50, 66, 96)); d = ImageDraw.Draw(im)
    d.rectangle((90, 180, 520, 620), fill=(255, 190, 120))
    d.rectangle((90, 180, 520, 440), fill=(250, 160, 110))
    d.polygon([(90, 560)] + [(x, 520 - 30 * math.sin(x / 50)) for x in range(90, 521, 20)] + [(520, 620), (90, 620)], fill=(120, 110, 130))
    for i, x in enumerate(range(110, 510, 46)):
        h = 60 + (i * 37) % 90; d.rectangle((x, 560 - h, x + 30, 620), fill=(80, 80, 110))
        for wy in range(int(570 - h), 610, 22): d.rectangle((x + 8, wy, x + 14, wy + 8), fill=(255, 220, 120))
    d.rectangle((80, 170, 530, 630), outline=(200, 200, 215), width=14); d.line((305, 170, 305, 630), fill=(200, 200, 215), width=10)
    for sy in (300, 520):
        d.rectangle((600, sy, 1020, sy + 16), fill=(130, 100, 70))
        for j, x in enumerate(range(620, 1000, 70)):
            c = [(90, 220, 200), (240, 120, 80), (150, 120, 240), (250, 210, 80)][j % 4]
            d.rectangle((x, sy - 70, x + 34, sy), fill=(210, 225, 235)); d.rectangle((x + 3, sy - 40 + 6 * math.sin(t * 2 + j), x + 31, sy - 3), fill=c)
    d.rectangle((0, 1000, W, H), fill=(70, 78, 98))
    for x in range(0, W, 120):
        d.line((x, 1000, x - 200, H), fill=(60, 66, 86), width=3)
    for y in range(1000, H, 110): d.line((0, y, W, y), fill=(60, 66, 86), width=3)
    d.rounded_rectangle((60, 940, 1020, 1010), radius=12, fill=(210, 215, 225))
    return im


def head(d, cx, cy, s=1.0, col=(246, 205, 170)):
    d.ellipse((cx - 210 * s, cy - 250 * s, cx + 210 * s, cy + 230 * s), fill=col, outline=(200, 150, 120), width=6)
    d.rectangle((cx - 90 * s, cy + 200 * s, cx + 90 * s, cy + 330 * s), fill=col)


# ---------------------------------------------------------------- restaurant / cola
COLA = (70, 25, 20)


def cup(d, x, y, s=1.0, t=0.0, straw=1.0, red=(215, 35, 40)):
    """Generic red soda cup (no logos). (x, y) = bottom centre."""
    w0, w1, h = 120 * s, 160 * s, 360 * s
    d.polygon([(x - w0, y), (x + w0, y), (x + w1, y - h), (x - w1, y - h)], fill=red)
    for k in (0.3, 0.55):
        yy = y - h * k; ww = w0 + (w1 - w0) * k
        d.polygon([(x - ww, yy), (x + ww, yy), (x + ww + 6 * s, yy - 26 * s), (x - ww - 6 * s, yy - 26 * s)], fill=(250, 250, 250))
    d.ellipse((x - w1 - 8 * s, y - h - 26 * s, x + w1 + 8 * s, y - h + 18 * s), fill=(240, 240, 240))
    sw = 14 * s * straw
    d.polygon([(x + 30 * s, y - h - 4 * s), (x + 30 * s + sw, y - h - 4 * s), (x + 80 * s + sw, y - h - 200 * s), (x + 80 * s, y - h - 200 * s)], fill=(250, 250, 250))
    for i in range(6):
        k = i / 6; yy = y - h - 4 * s - 196 * s * k; xx = x + 30 * s + 50 * s * k
        d.line((xx, yy, xx + sw, yy - 6 * s), fill=(220, 40, 40), width=max(2, int(6 * s)))
    for i in range(8):  # bubbles rising over the rim
        bx = x - 100 * s + (i * 29 * s) % (200 * s); by = y - h - ((t * 120 * s + i * 40 * s) % (90 * s))
        d.ellipse((bx - 6 * s, by - 6 * s, bx + 6 * s, by + 6 * s), outline=(255, 255, 255), width=2)


def diner_bg(t):
    """Restaurant counter with a street window (horizon: buildings, trees, cars), checker floor."""
    im = vgrad((250, 225, 190), (240, 205, 170)); d = ImageDraw.Draw(im)
    d.rectangle((60, 150, 1020, 640), fill=(150, 200, 240))
    d.polygon([(60, 560)] + [(x, 470 - 50 * abs(math.sin(x / 120))) for x in range(60, 1021, 30)] + [(1020, 640), (60, 640)], fill=(150, 170, 190))
    for i, x in enumerate(range(80, 1000, 110)):
        h = 120 + (i * 53) % 140; d.rectangle((x, 600 - h, x + 80, 600), fill=[(200, 170, 150), (170, 160, 190), (210, 190, 140)][i % 3])
        for wy in range(int(610 - h), 590, 30):
            for wx in (x + 12, x + 48): d.rectangle((wx, wy, wx + 18, wy + 16), fill=(255, 240, 200))
    for x in range(90, 1000, 160):
        d.rectangle((x - 4, 560, x + 4, 630), fill=(90, 60, 40)); d.ellipse((x - 34, 500, x + 34, 575), fill=(70, 140, 70))
    cx = (t * 160) % 1200 - 100
    d.rounded_rectangle((cx, 600, cx + 120, 635), radius=10, fill=(220, 60, 60)); d.ellipse((cx + 15, 625, cx + 40, 650), fill=(30, 30, 30)); d.ellipse((cx + 80, 625, cx + 105, 650), fill=(30, 30, 30))
    d.rectangle((60, 630, 1020, 640), fill=(150, 200, 240))
    d.rectangle((50, 140, 1030, 650), outline=(140, 90, 60), width=16)
    d.rectangle((0, 980, W, H), fill=(245, 245, 245))
    for y in range(980, H, 90):
        for x in range(0, W, 90):
            if ((x + y) // 90) % 2: d.rectangle((x, y, x + 90, y + 90), fill=(40, 40, 50))
    d.rectangle((0, 900, W, 1000), fill=(170, 40, 40)); d.rectangle((0, 880, W, 905), fill=(230, 230, 235))
    return im


def tank(d, x, y, s=1.0, shine=0.0):
    w, h = 130 * s, 300 * s
    d.rounded_rectangle((x - w, y - h, x + w, y), radius=int(60 * s), fill=(180, 188, 198), outline=(120, 128, 140), width=5)
    d.rectangle((x - w * 0.55, y - h + 30 * s, x - w * 0.35, y - 30 * s), fill=(235, 240, 248))
    d.rounded_rectangle((x - 30 * s, y - h - 30 * s, x + 30 * s, y - h + 6 * s), radius=8, fill=(140, 148, 160))
    if shine > 0:
        sx = x - w + 2 * w * (shine % 1)
        d.polygon([(sx, y - h + 20 * s), (sx + 30 * s, y - h + 20 * s), (sx - 10 * s, y - 20 * s), (sx - 40 * s, y - 20 * s)], fill=(250, 252, 255))


def box_bag(d, x, y, s=1.0):
    w, h = 170 * s, 200 * s
    d.polygon([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], fill=(190, 150, 100))
    d.polygon([(x - w, y - h), (x + w, y - h), (x + w - 40 * s, y - h - 50 * s), (x - w + 40 * s, y - h - 50 * s)], fill=(170, 130, 85))
    d.line((x - w, y - h * 0.5, x + w, y - h * 0.5), fill=(150, 110, 70), width=4)
    d.ellipse((x - 90 * s, y - h - 120 * s, x + 90 * s, y - h + 10 * s), fill=(200, 210, 220, 255), outline=(150, 160, 170), width=4)
    d.ellipse((x - 60 * s, y - h - 90 * s, x + 40 * s, y - h - 20 * s), fill=COLA)
