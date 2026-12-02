"""Small cartoon animation library for קפסולות זמן videos (PIL, 1080x1920).

Building blocks: backgrounds (day / night / sky), soldier, tank (with inflate), plane, truck with speaker,
bicycle rider, painter with easel, speech/thought bubbles, subtitles, and the professor corner box.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf")
GOLD = (233, 185, 73); NAVY = (20, 33, 61); WHITE = (255, 255, 255); INK = (30, 30, 40)
SKIN = (246, 205, 170); OLIVE = (98, 120, 70); OLIVE_D = (72, 90, 52); OLIVE_L = (126, 150, 92)

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def vgrad(top, bot, h=H, w=W):
    a = np.linspace(0, 1, h)[:, None]
    arr = (np.array(top)[None, None, :] * (1 - a[..., None]) + np.array(bot)[None, None, :] * a[..., None])
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))

_BG = {}
def day_bg():
    if "day" not in _BG:
        im = vgrad((120, 190, 235), (205, 230, 245)); d = ImageDraw.Draw(im)
        d.ellipse((-200, 1180, 700, 1700), fill=(120, 170, 90)); d.ellipse((400, 1150, 1400, 1720), fill=(105, 158, 80))
        d.rectangle((0, 1420, W, H), fill=(110, 160, 82))
        _BG["day"] = im
    return _BG["day"].copy()

def night_bg(t):
    if "night" not in _BG:
        im = vgrad((12, 18, 45), (40, 50, 95)); d = ImageDraw.Draw(im)
        d.ellipse((760, 180, 900, 320), fill=(245, 240, 210)); d.ellipse((800, 170, 930, 300), fill=(14, 20, 48))
        d.ellipse((-200, 1180, 700, 1700), fill=(30, 50, 45)); d.ellipse((400, 1150, 1400, 1720), fill=(26, 44, 40))
        d.rectangle((0, 1420, W, H), fill=(28, 46, 40))
        _BG["night"] = im
    im = _BG["night"].copy(); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(4)
    for i in range(45):
        x, y = rnd.randint(0, W), rnd.randint(0, 900); tw = 0.5 + 0.5 * math.sin(t * 3 + i)
        r = 2 + 2 * tw; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, int(200 + 55 * tw)))
    return im

def cloud(d, x, y, s=1.0, col=(255, 255, 255)):
    for dx, dy, r in ((0, 0, 60), (60, -25, 70), (130, 0, 55), (65, 20, 60)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=col)

def soldier(d, x, y, s=1.0, t=0.0, walk=False, arms="down", face="smile", helmet=OLIVE):
    """x,y = feet center."""
    leg = math.sin(t * 9) * 18 * s if walk else 0
    d.line((x - 12 * s, y - 70 * s, x - 14 * s - leg, y), fill=OLIVE_D, width=int(16 * s))
    d.line((x + 12 * s, y - 70 * s, x + 14 * s + leg, y), fill=OLIVE_D, width=int(16 * s))
    for fx in (x - 14 * s - leg, x + 14 * s + leg):
        d.ellipse((fx - 14 * s, y - 8 * s, fx + 16 * s, y + 6 * s), fill=(60, 45, 35))
    d.rounded_rectangle((x - 34 * s, y - 165 * s, x + 34 * s, y - 62 * s), radius=int(18 * s), fill=OLIVE)
    d.line((x - 30 * s, y - 120 * s, x + 30 * s, y - 120 * s), fill=OLIVE_D, width=int(5 * s))
    if arms == "up":
        for sx in (-1, 1):
            d.line((x + sx * 30 * s, y - 150 * s, x + sx * 40 * s, y - 230 * s), fill=OLIVE, width=int(16 * s))
            d.ellipse((x + sx * 40 * s - 11 * s, y - 242 * s, x + sx * 40 * s + 11 * s, y - 220 * s), fill=SKIN)
    elif arms == "pump":
        p = (math.sin(t * 8) + 1) / 2
        hy = y - 130 * s + p * 50 * s
        for sx in (-1, 1):
            d.line((x + sx * 30 * s, y - 150 * s, x + sx * 12 * s + 40 * s, hy), fill=OLIVE, width=int(16 * s))
        d.ellipse((x + 40 * s, hy - 12 * s, x + 64 * s, hy + 12 * s), fill=SKIN)
    elif arms == "point":
        d.line((x - 30 * s, y - 150 * s, x - 40 * s, y - 85 * s), fill=OLIVE, width=int(16 * s))
        d.line((x + 30 * s, y - 150 * s, x + 95 * s, y - 175 * s), fill=OLIVE, width=int(16 * s))
        d.ellipse((x + 88 * s, y - 186 * s, x + 110 * s, y - 164 * s), fill=SKIN)
    else:
        sw = math.sin(t * 9) * 10 * s if walk else 0
        for sx in (-1, 1):
            d.line((x + sx * 32 * s, y - 150 * s, x + sx * 40 * s + sw * sx, y - 85 * s), fill=OLIVE, width=int(16 * s))
    # head
    hy = y - 200 * s
    d.ellipse((x - 34 * s, hy - 34 * s, x + 34 * s, hy + 34 * s), fill=SKIN)
    d.chord((x - 42 * s, hy - 52 * s, x + 42 * s, hy + 22 * s), 180, 360, fill=helmet)
    d.rectangle((x - 46 * s, hy - 16 * s, x + 46 * s, hy - 10 * s), fill=OLIVE_D)
    for sx in (-1, 1):
        d.ellipse((x + sx * 13 * s - 5 * s, hy - 2 * s, x + sx * 13 * s + 5 * s, hy + 8 * s), fill=INK)
    if face == "smile":
        d.arc((x - 15 * s, hy + 2 * s, x + 15 * s, hy + 22 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    elif face == "wow":
        d.ellipse((x - 7 * s, hy + 12 * s, x + 7 * s, hy + 26 * s), fill=INK)

def tank(d, x, y, s=1.0, inflate=1.0, wobble=0.0, col=(108, 132, 78)):
    """x,y = bottom center. inflate 0 = flat bag, 1 = full tank."""
    f = max(0.08, inflate); hs = s * f; ws = s * (1.15 - 0.15 * f)
    dark = tuple(int(c * 0.72) for c in col); light = tuple(min(255, int(c * 1.18)) for c in col)
    wob = math.sin(wobble) * 6 * s * (1 - f) if inflate < 1 else 0
    # treads
    d.rounded_rectangle((x - 230 * ws, y - 70 * hs, x + 230 * ws, y), radius=int(35 * hs), fill=(70, 72, 70))
    if f > 0.4:
        for i in range(7):
            wx = x - 180 * ws + i * 60 * ws
            d.ellipse((wx - 24 * ws, y - 58 * hs, wx + 24 * ws, y - 10 * hs), fill=(110, 112, 108))
    # hull
    d.polygon([(x - 250 * ws, y - 70 * hs), (x + 250 * ws, y - 70 * hs), (x + 210 * ws, y - 140 * hs + wob), (x - 210 * ws, y - 140 * hs - wob)], fill=col)
    d.line((x - 205 * ws, y - 132 * hs, x + 205 * ws, y - 132 * hs), fill=light, width=max(2, int(6 * s)))
    # turret + barrel
    if f > 0.2:
        d.rounded_rectangle((x - 95 * ws, y - 215 * hs, x + 75 * ws, y - 138 * hs), radius=int(30 * hs), fill=col)
        d.rounded_rectangle((x + 60 * ws, y - 192 * hs, x + 300 * ws, y - 168 * hs), radius=int(10 * hs), fill=dark)
        d.ellipse((x - 40 * ws, y - 228 * hs, x + 10 * ws, y - 205 * hs), fill=dark)
        if hs > 0.4:
            sx0, sy0, r = x - 40 * ws, y - 105 * hs, 18 * hs
            pts = [(sx0 + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5), sy0 - (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5)) for i in range(10)]
            d.polygon(pts, fill=WHITE)

def plane(d, x, y, s=1.0, t=0.0):
    d.ellipse((x - 150 * s, y - 32 * s, x + 150 * s, y + 32 * s), fill=(170, 175, 185))
    d.polygon([(x - 30 * s, y), (x + 40 * s, y), (x - 10 * s, y + 120 * s), (x - 70 * s, y + 120 * s)], fill=(140, 145, 158))
    d.polygon([(x - 30 * s, y), (x + 40 * s, y), (x - 10 * s, y - 110 * s), (x - 70 * s, y - 110 * s)], fill=(150, 155, 168))
    d.polygon([(x - 150 * s, y - 10 * s), (x - 120 * s, y - 10 * s), (x - 150 * s, y - 70 * s), (x - 175 * s, y - 70 * s)], fill=(140, 145, 158))
    d.ellipse((x + 70 * s, y - 26 * s, x + 120 * s, y + 6 * s), fill=(120, 190, 230))
    pr = abs(math.sin(t * 30)) * 50 * s
    d.ellipse((x + 145 * s, y - pr, x + 160 * s, y + pr), fill=(90, 90, 100))

def binoculars_eye(d, x, y, s=1.0):
    for dx in (-30, 30):
        d.ellipse((x + (dx - 26) * s, y - 26 * s, x + (dx + 26) * s, y + 26 * s), fill=INK)
        d.ellipse((x + (dx - 15) * s, y - 15 * s, x + (dx + 15) * s, y + 15 * s), fill=(120, 190, 230))

def truck_speaker(d, x, y, s=1.0, t=0.0, waves=True, night=False):
    body = (88, 108, 70) if not night else (60, 74, 52)
    d.rounded_rectangle((x - 220 * s, y - 170 * s, x + 90 * s, y - 40 * s), radius=int(14 * s), fill=body)
    d.rounded_rectangle((x + 90 * s, y - 140 * s, x + 220 * s, y - 40 * s), radius=int(20 * s), fill=body)
    d.rectangle((x + 130 * s, y - 125 * s, x + 200 * s, y - 85 * s), fill=(150, 200, 230) if not night else (60, 80, 110))
    for wx in (-150, 0, 160):
        d.ellipse((x + (wx - 38) * s, y - 76 * s, x + (wx + 38) * s, y), fill=(40, 40, 45)); d.ellipse((x + (wx - 15) * s, y - 53 * s, x + (wx + 15) * s, y - 23 * s), fill=(140, 140, 140))
    # loudspeaker horn on roof
    hx, hy = x - 60 * s, y - 200 * s
    d.rectangle((hx - 10 * s, hy, hx + 10 * s, y - 170 * s), fill=(70, 70, 75))
    d.polygon([(hx - 10 * s, hy - 25 * s), (hx - 10 * s, hy + 25 * s), (hx - 130 * s, hy + 75 * s), (hx - 130 * s, hy - 75 * s)], fill=(170, 170, 180))
    if waves:
        for i in range(4):
            ph = (t * 1.6 + i / 4) % 1
            r = (90 + ph * 330) * s; a = int(255 * (1 - ph))
            col = (255, 230, 120) if night else (255, 255, 255)
            d.arc((hx - 130 * s - r, hy - r, hx - 130 * s + r, hy + r), 150, 210, fill=col, width=max(3, int(9 * s * (1 - ph) + 2)))

def cyclist(d, x, y, s=1.0, t=0.0, shocked=False, flip=False):
    sg = -1 if flip else 1
    for wx in (-70, 70):
        d.ellipse((x + (wx - 48) * s, y - 96 * s, x + (wx + 48) * s, y), outline=INK, width=int(8 * s))
        a = t * 8
        d.line((x + wx * s, y - 48 * s, x + wx * s + 44 * s * math.cos(a), y - 48 * s + 44 * s * math.sin(a)), fill=INK, width=int(3 * s))
    d.line((x - 70 * s, y - 48 * s, x, y - 48 * s, x + 70 * s, y - 48 * s), fill=(200, 60, 60), width=int(8 * s))
    d.line((x, y - 48 * s, x - 15 * s * sg, y - 120 * s), fill=(200, 60, 60), width=int(8 * s))
    d.line((x + 55 * s * sg, y - 48 * s, x + 60 * s * sg, y - 125 * s), fill=(200, 60, 60), width=int(8 * s))
    # rider
    d.rounded_rectangle((x - 40 * s, y - 230 * s, x + 25 * s, y - 120 * s), radius=int(20 * s), fill=(80, 110, 170))
    d.line((x - 10 * s, y - 120 * s, x + 10 * s, y - 50 * s), fill=(60, 60, 80), width=int(14 * s))
    d.line((x + 10 * s, y - 210 * s, x + 60 * s * sg, y - 130 * s), fill=(80, 110, 170), width=int(12 * s))
    hy = y - 265 * s
    d.ellipse((x - 38 * s, hy - 36 * s, x + 32 * s, hy + 34 * s), fill=SKIN)
    d.chord((x - 42 * s, hy - 46 * s, x + 36 * s, hy + 6 * s), 180, 360, fill=(40, 40, 60))  # beret
    for sx in (-1, 1):
        r = 9 if shocked else 5
        d.ellipse((x + sx * 12 * s - r * s, hy - r * s, x + sx * 12 * s + r * s, hy + r * s), fill=WHITE if shocked else INK)
        if shocked: d.ellipse((x + sx * 12 * s - 3 * s, hy - 3 * s, x + sx * 12 * s + 3 * s, hy + 3 * s), fill=INK)
    if shocked: d.ellipse((x - 9 * s, hy + 12 * s, x + 7 * s, hy + 30 * s), fill=INK)
    else: d.arc((x - 12 * s, hy + 6 * s, x + 12 * s, hy + 22 * s), 20, 160, fill=INK, width=int(3 * s))

def painter(d, x, y, s=1.0, t=0.0, progress=1.0):
    # easel + canvas
    cx = x + 200 * s
    d.line((cx - 120 * s, y, cx - 60 * s, y - 380 * s), fill=(130, 85, 50), width=int(12 * s))
    d.line((cx + 120 * s, y, cx + 60 * s, y - 380 * s), fill=(130, 85, 50), width=int(12 * s))
    d.rectangle((cx - 150 * s, y - 360 * s, cx + 150 * s, y - 140 * s), fill=(250, 248, 240), outline=(130, 85, 50), width=int(8 * s))
    sub = Image.new("RGBA", (int(300 * s), int(220 * s)), (0, 0, 0, 0)); sd = ImageDraw.Draw(sub)
    tank(sd, 150 * s, 190 * s, 0.45 * s)
    reveal = int(300 * s * ease(progress))
    if reveal > 0:
        d._image.paste(sub.crop((0, 0, reveal, sub.height)), (int(cx - 150 * s), int(y - 360 * s)), sub.crop((0, 0, reveal, sub.height)))
    # painter (soldier with beret) with brush
    soldier(d, x - 40 * s, y, s, t, arms="point", helmet=(170, 40, 50))
    bx, by = x + 55 * s + math.sin(t * 6) * 15 * s, y - 175 * s + math.cos(t * 6) * 10 * s
    d.line((x + 55 * s, y - 175 * s, bx + 40 * s, by - 40 * s), fill=(120, 80, 40), width=int(6 * s))
    # palette
    px, py = x - 130 * s, y - 120 * s
    d.ellipse((px - 55 * s, py - 35 * s, px + 55 * s, py + 35 * s), fill=(210, 170, 120))
    for i, c in enumerate(((220, 60, 60), (60, 120, 220), (240, 200, 60), (80, 170, 80))):
        d.ellipse((px - 35 * s + i * 22 * s, py - 18 * s, px - 21 * s + i * 22 * s, py - 4 * s), fill=c)

def bubble(d, x, y, text, s=1.0, col=WHITE, tcol=INK, size=64):
    f = ImageFont.truetype(FB, int(size * s))
    w = d.textlength(text, font=f) + 50 * s; h = size * s + 40 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=int(h / 2), fill=col, outline=INK, width=max(2, int(4 * s)))
    d.polygon([(x - 15 * s, y + h / 2 - 2), (x + 15 * s, y + h / 2 - 2), (x - 20 * s, y + h / 2 + 30 * s)], fill=col)
    d.text((x, y), text, font=f, fill=tcol, anchor="mm", direction="rtl")

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f, direction="rtl") <= maxw: cur = t
        else: out.append(cur); cur = w_
    out.append(cur); return out

def subtitle(img, text, y=230, alpha=1.0, x0=60, x1=W - 60, size=62):
    if not text or alpha <= 0: return
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(FB, size); lines = wrap(d, text, f, (x1 - x0) - 70)
    lh = int(size * 1.27); h = len(lines) * lh + 44
    d.rounded_rectangle((x0, y - h / 2, x1, y + h / 2), radius=36, fill=(20, 33, 61, int(225 * alpha)), outline=(233, 185, 73, int(255 * alpha)), width=4)
    yy = y - (len(lines) - 1) * lh / 2
    for ln in lines:
        d.text(((x0 + x1) / 2, yy), ln, font=f, fill=(255, 255, 255, int(255 * alpha)), anchor="mm", direction="rtl"); yy += lh
    img.paste(ov, (0, 0), ov)

def title(img, text, y, size=96, col=GOLD):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FB, size)
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (3, 3)):
        d.text((W / 2 + dx, y + dy), text, font=f, fill=NAVY, anchor="mm", direction="rtl")
    d.text((W / 2, y), text, font=f, fill=col, anchor="mm", direction="rtl")
