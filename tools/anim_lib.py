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

# ---------------------------------------------------------------- more props (added for video 004)
def sea_bg(t, night=False):
    im = vgrad((120, 190, 235), (200, 228, 245)) if not night else vgrad((12, 18, 45), (40, 50, 95))
    d = ImageDraw.Draw(im)
    sea_top = 1060
    d.rectangle((0, sea_top, W, H), fill=(60, 130, 190) if not night else (18, 38, 70))
    for i in range(14):
        y = sea_top + 30 + i * 60; off = (t * 40 + i * 37) % 160
        for x in range(-160, W + 160, 160):
            d.arc((x + off - 40, y - 12, x + off + 40, y + 12), 200, 340, fill=(170, 215, 240) if not night else (55, 90, 130), width=4)
    return im

def island(d, cx, cy, s=1.0):
    d.ellipse((cx - 330 * s, cy - 70 * s, cx + 330 * s, cy + 80 * s), fill=(230, 210, 150))
    d.ellipse((cx - 290 * s, cy - 120 * s, cx + 290 * s, cy + 40 * s), fill=(110, 165, 85))
    for dx in (-180, -60, 90, 200):
        d.polygon([(cx + dx * s, cy - 230 * s), (cx + (dx - 45) * s, cy - 90 * s), (cx + (dx + 45) * s, cy - 90 * s)], fill=(50, 115, 70))
        d.rectangle((cx + (dx - 7) * s, cy - 95 * s, cx + (dx + 7) * s, cy - 70 * s), fill=(110, 75, 45))

def flag(d, x, y, kind, s=1.0, t=0.0):
    """Pole at x, top at y. kind: 'us' or 'uk' (simplified, cartoon)."""
    d.line((x, y, x, y + 260 * s), fill=(90, 70, 50), width=int(8 * s))
    fw, fh = 150 * s, 95 * s
    wav = lambda u: math.sin(t * 5 + u * 4) * 6 * s * u
    if kind == "us":
        for i in range(7):
            col = (200, 40, 50) if i % 2 == 0 else WHITE
            y0 = y + i * fh / 7
            d.polygon([(x, y0), (x + fw, y0 + wav(1)), (x + fw, y0 + fh / 7 + wav(1)), (x, y0 + fh / 7)], fill=col)
        d.polygon([(x, y), (x + fw * 0.45, y + wav(0.45)), (x + fw * 0.45, y + fh * 0.55 + wav(0.45)), (x, y + fh * 0.55)], fill=(40, 60, 140))
        for j in range(6):
            sx, sy = x + 10 * s + (j % 3) * 20 * s, y + 12 * s + (j // 3) * 22 * s
            d.ellipse((sx - 3 * s, sy - 3 * s, sx + 3 * s, sy + 3 * s), fill=WHITE)
    else:
        d.polygon([(x, y), (x + fw, y + wav(1)), (x + fw, y + fh + wav(1)), (x, y + fh)], fill=(30, 50, 130))
        d.line((x, y, x + fw, y + fh + wav(1)), fill=WHITE, width=int(16 * s)); d.line((x, y + fh, x + fw, y + wav(1)), fill=WHITE, width=int(16 * s))
        d.line((x, y, x + fw, y + fh + wav(1)), fill=(200, 40, 50), width=int(5 * s)); d.line((x, y + fh, x + fw, y + wav(1)), fill=(200, 40, 50), width=int(5 * s))
        d.line((x, y + fh / 2, x + fw, y + fh / 2 + wav(1)), fill=WHITE, width=int(22 * s))
        d.line((x + fw / 2, y + wav(0.5), x + fw / 2, y + fh + wav(0.5)), fill=WHITE, width=int(22 * s))
        d.line((x, y + fh / 2, x + fw, y + fh / 2 + wav(1)), fill=(200, 40, 50), width=int(10 * s))
        d.line((x + fw / 2, y + wav(0.5), x + fw / 2, y + fh + wav(0.5)), fill=(200, 40, 50), width=int(10 * s))

def pig(d, x, y, s=1.0, t=0.0, walk=False, munch=False, angel=False, flip=False):
    """x,y = feet center."""
    g = -1 if flip else 1
    bob = math.sin(t * 10) * 4 * s if walk else 0
    P, P2 = (245, 170, 185), (230, 140, 160)
    leg = math.sin(t * 10) * 10 * s if walk else 0
    for i, dx in enumerate((-70, -35, 30, 65)):
        lo = leg if i % 2 == 0 else -leg
        d.rounded_rectangle((x + (dx - 11) * s + lo, y - 50 * s, x + (dx + 11) * s + lo, y), radius=int(6 * s), fill=P2)
    d.ellipse((x - 110 * s, y - 150 * s + bob, x + 100 * s, y - 35 * s + bob), fill=P)
    hx = x + g * 95 * s; hy = y - 120 * s + bob + (math.sin(t * 12) * 6 * s if munch else 0)
    d.ellipse((hx - 55 * s, hy - 55 * s, hx + 55 * s, hy + 50 * s), fill=P)
    d.polygon([(hx - 40 * s, hy - 40 * s), (hx - 20 * s, hy - 85 * s), (hx - 5 * s, hy - 45 * s)], fill=P2)
    d.polygon([(hx + 5 * s, hy - 45 * s), (hx + 25 * s, hy - 85 * s), (hx + 40 * s, hy - 40 * s)], fill=P2)
    sx = hx + g * 40 * s
    d.ellipse((sx - 22 * s, hy - 5 * s, sx + 22 * s, hy + 28 * s), fill=P2)
    for k in (-8, 8):
        d.ellipse((sx + k * s - 4 * s, hy + 5 * s, sx + k * s + 4 * s, hy + 16 * s), fill=(170, 90, 110))
    if angel:
        for k in (-18, 18):
            d.arc((hx + k * s - 12 * s, hy - 20 * s, hx + k * s + 12 * s, hy - 4 * s), 200, 340, fill=INK, width=int(4 * s))
        d.ellipse((hx - 50 * s, hy - 115 * s, hx + 50 * s, hy - 90 * s), outline=(250, 215, 90), width=int(8 * s))
        for side in (-1, 1):
            wx = x + side * 20 * s
            d.ellipse((wx - 60 * s if side < 0 else wx, y - 200 * s + bob, wx if side < 0 else wx + 60 * s, y - 120 * s + bob), fill=WHITE, outline=(220, 220, 230), width=3)
    else:
        for k in (-18, 18):
            d.ellipse((hx + k * s - 7 * s, hy - 20 * s, hx + k * s + 7 * s, hy - 6 * s), fill=INK)
    # curly tail
    tx = x - g * 105 * s
    d.arc((tx - 22 * s, y - 120 * s + bob, tx + 8 * s, y - 90 * s + bob), 0, 300, fill=P2, width=int(6 * s))

def potato(d, x, y, s=1.0):
    d.ellipse((x - 26 * s, y - 16 * s, x + 26 * s, y + 16 * s), fill=(190, 145, 90), outline=(150, 110, 65), width=2)
    for dx, dy in ((-8, -4), (6, 5), (12, -6)):
        d.ellipse((x + dx * s - 2, y + dy * s - 2, x + dx * s + 2, y + dy * s + 2), fill=(120, 85, 50))

def farmer(d, x, y, s=1.0, t=0.0, angry=False):
    soldier(d, x, y, s, t, arms="point" if angry else "down", face="wow" if angry else "smile", helmet=(205, 170, 90))
    hy = y - 200 * s
    d.ellipse((x - 70 * s, hy - 30 * s, x + 70 * s, hy - 10 * s), fill=(205, 170, 90))  # straw hat brim
    d.rectangle((x - 30 * s, y - 165 * s, x + 30 * s, y - 70 * s), outline=(60, 90, 150), width=int(6 * s))  # overalls straps
    if angry:
        for k in (-1, 1):
            d.line((x + k * 22 * s, hy - 12 * s, x + k * 6 * s, hy - 4 * s), fill=INK, width=int(4 * s))
        sh = math.sin(t * 25) * 4 * s
        bubble(d, x + sh, hy - 110 * s, "!!!", s, col=(255, 200, 180))

def warship(d, x, y, s=1.0, t=0.0, flag_kind="uk"):
    bob = math.sin(t * 2 + x) * 6 * s
    y = y + bob
    d.polygon([(x - 230 * s, y - 70 * s), (x + 250 * s, y - 70 * s), (x + 190 * s, y + 10 * s), (x - 190 * s, y + 10 * s)], fill=(60, 60, 70))
    d.rectangle((x - 200 * s, y - 95 * s, x + 200 * s, y - 70 * s), fill=(90, 90, 100))
    for i in range(5):
        d.ellipse((x - 160 * s + i * 75 * s, y - 52 * s, x - 145 * s + i * 75 * s, y - 37 * s), fill=(230, 200, 90))
    for mx in (-110, 40, 170):
        d.line((x + mx * s, y - 95 * s, x + mx * s, y - 330 * s), fill=(110, 80, 50), width=int(8 * s))
        d.polygon([(x + mx * s - 70 * s, y - 300 * s), (x + mx * s + 70 * s, y - 300 * s), (x + mx * s + 60 * s, y - 140 * s), (x + mx * s - 60 * s, y - 140 * s)], fill=(245, 240, 225))
    flag(d, x - 110 * s, y - 380 * s, flag_kind, 0.45 * s, t)

def admiral(d, x, y, s=1.0, t=0.0):
    soldier(d, x, y, s, t, arms="point", face="smile", helmet=(30, 40, 90))
    hy = y - 200 * s
    d.chord((x - 85 * s, hy - 80 * s, x + 85 * s, hy + 10 * s), 180, 360, fill=(25, 30, 60))  # bicorne
    d.ellipse((x - 10 * s, hy - 62 * s, x + 10 * s, hy - 42 * s), fill=GOLD)
    d.rounded_rectangle((x - 34 * s, y - 165 * s, x + 34 * s, y - 62 * s), radius=int(18 * s), fill=(30, 40, 90))
    for k in (-1, 1):
        d.rectangle((x + k * 34 * s - 12 * s, y - 165 * s, x + k * 34 * s + 12 * s, y - 155 * s), fill=GOLD)
    for j in range(3):
        d.ellipse((x - 5 * s, y - 150 * s + j * 28 * s, x + 5 * s, y - 140 * s + j * 28 * s), fill=GOLD)

def tent(d, x, y, s=1.0, col=(180, 170, 130)):
    d.polygon([(x - 120 * s, y), (x, y - 160 * s), (x + 120 * s, y)], fill=col, outline=(120, 110, 80), width=4)
    d.polygon([(x - 25 * s, y), (x, y - 70 * s), (x + 25 * s, y)], fill=(90, 80, 60))

def crown(d, x, y, s=1.0):
    d.polygon([(x - 100 * s, y + 40 * s), (x - 100 * s, y - 40 * s), (x - 50 * s, y), (x, y - 70 * s), (x + 50 * s, y), (x + 100 * s, y - 40 * s), (x + 100 * s, y + 40 * s)], fill=GOLD, outline=(180, 130, 40), width=4)
    for dx in (-50, 0, 50):
        d.ellipse((x + (dx - 10) * s, y + 12 * s, x + (dx + 10) * s, y + 32 * s), fill=(210, 60, 70))

# ---------------------------------------------------------------- generic renderer
def render_video(D, n, scene_fn, subs, out, root, fps=30, LEAD=0.2, TAIL=0.4, X=0.3, TEMPO=1.12, SUB_SIZE=58, PROF=False, HOOK_MOTION=True, HOOK_MAX=3.0, DOCTOR=False, WHO="boy", PROP="flask"):
    """scene_fn(k, local_t, dur, t) -> RGB Image for scene k (1..n). subs: {k: subtitle}. Professor corner with lip-sync.
    HOOK_MOTION (2026-12-11): scene 1 never sits still - it slams in and keeps pushing in, and its narration starts at frame 0.
    HOOK_MAX: warns when the opening narration runs longer than this many seconds (skip rate rises fast after ~3 s)."""
    import subprocess, wave, sys as _s
    _s.path.insert(0, os.path.join(root, "tools")); import lipsync
    clips = []
    for i in range(1, n + 1):
        src = f"{D}/vo/{i}.wav"
        if TEMPO != 1.0:  # speed up narration a bit (pitch preserved)
            fast = f"{D}/tmp_vo_{i}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter:a", f"atempo={TEMPO}", "-ac", "1", fast], check=True); src = fast
        with wave.open(src) as w:
            sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
        if sr != 44100: a = np.interp(np.linspace(0, len(a), int(len(a) * 44100 / sr), endpoint=False), np.arange(len(a)), a)
        clips.append(a.astype(np.float32))
        if TEMPO != 1.0: os.remove(src)
    if os.path.exists(f"{D}/card_end.jpg") and n > 2:  # 2026-12-11: no closing card - the last line plays over the end of the twist scene, then the Reel loops
        print("NOTE: card_end.jpg found - the closing card is not shown; its narration plays over the final state of the previous scene")
        _orig_scene, _n = scene_fn, n
        def scene_fn(k, lt, dur, t, _o=_orig_scene, _n=_n):
            if k != _n: return _o(k, lt, dur, t)
            return _o(_n - 1, _hold[0] + lt, _hold[0], t)
        _hold = [5.0]
    leads = [0.0 if (HOOK_MOTION and i == 0) else LEAD for i in range(n)]
    durs = [len(c) / 44100 + leads[i] + TAIL for i, c in enumerate(clips)]
    if len(clips[0]) / 44100 > HOOK_MAX:
        print(f"WARNING: opening narration is {len(clips[0]) / 44100:.1f}s - keep the hook under {HOOK_MAX:.0f}s (shorter vo/1.wav, story action by second 3)")
    if "_hold" in locals(): _hold[0] = durs[n - 2]
    starts = [0.0]
    for i in range(1, n): starts.append(starts[-1] + durs[i - 1] - X)
    total = starts[-1] + durs[-1]
    audio = np.zeros(int(total * 44100) + 44100, np.float32)
    for st, c, ld in zip(starts, clips, leads): o = int((st + ld) * 44100); audio[o:o + len(c)] += c
    audio = np.clip(audio[:int(total * 44100)], -1, 1)
    tmpwav = f"{D}/tmp.wav"
    with wave.open(tmpwav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    nfr = int(total * fps); spf = 44100 / fps
    rms = np.array([np.sqrt(np.mean(audio[int(i * spf):int((i + 1) * spf)] ** 2)) for i in range(nfr)])
    rms = rms / np.percentile(rms[rms > 0.005], 85); rms = np.where(rms < 0.12, 0, np.clip(rms, 0, 1.2))
    mo = np.zeros(nfr); cur = 0
    for i, x in enumerate(rms): cur += (x - cur) * (0.75 if x > cur else 0.45); mo[i] = cur
    lipsync.LIP_Y, lipsync.MX, lipsync.MW, lipsync.JAW_END, lipsync.X0, lipsync.X1, lipsync.MAX_DROP = 866, 782, 118, 1110, 560, 1010, 26
    prof = np.array(Image.open(f"{root}/character/professor_cartoon.jpg").convert("RGB"))
    PCROP = (300, 40, 1290, 1330); BW, BH = 340, 442; BX, BY = W - 70 - BW, 1260
    bmask = Image.new("L", (BW, BH), 0); ImageDraw.Draw(bmask).rounded_rectangle((0, 0, BW - 1, BH - 1), radius=34, fill=255)
    shadow = Image.new("L", (BW + 40, BH + 40), 0); ImageDraw.Draw(shadow).rounded_rectangle((20, 26, BW + 20, BH + 26), radius=38, fill=150)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-i", tmpwav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(nfr):
        t = f / fps
        def render(k):
            lt = t - starts[k - 1]; im = scene_fn(k, lt, durs[k - 1], t)
            if k == 1 and HOOK_MOTION:  # slam-in for the first 0.35 s, then a slow push-in: the first frame is never static
                z = 1.15 - 0.15 * ease(lt / 0.35) if lt < 0.35 else 1.0 + 0.09 * ease((lt - 0.35) / max(0.5, durs[0] - 0.35))
                im = punch(im, z, W / 2, H * 0.42, shake=10 * max(0.0, 1 - lt / 0.35), t=t)
            side = PROF or DOCTOR
            if k in subs: subtitle(im, subs[k], 1480, alpha=ease(lt / 0.3), x0=50 if side else 90, x1=660 if side else W - 90, size=SUB_SIZE + (0 if side else 8))
            if DOCTOR and not PROF:  # 3D doctor host (boy = male voice, girl = female voice)
                m = float(mo[f]) if t >= starts[k - 1] + leads[k - 1] else 0.0
                import doctor_rig
                return doctor_rig.draw(im, t, min(1.0, m), starts, total, who=WHO, prop=PROP)
            if not PROF: return im
            m = float(mo[f]) if t >= starts[k - 1] + leads[k - 1] else 0.0
            face = Image.fromarray(lipsync.talk(prof, min(1.0, m * 0.9), t)).crop(PCROP).resize((BW, BH), Image.BILINEAR)
            bob = int(math.sin(t * 2) * 4)
            im.paste((5, 10, 25), (BX - 20, BY - 20 + bob), shadow)
            im.paste(face, (BX, BY + bob), bmask)
            ImageDraw.Draw(im).rounded_rectangle((BX - 3, BY - 3 + bob, BX + BW + 2, BY + BH + 2 + bob), radius=36, outline=GOLD, width=7)
            return im
        k = max(i + 1 for i in range(n) if starts[i] <= t)
        frame = render(k)
        if k > 1 and t < starts[k - 1] + X: frame = Image.blend(render(k - 1), frame, (t - starts[k - 1]) / X)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(tmpwav)
    return total

# ---------------------------------------------------------------- viral cover (added 2026-12-04)
# ---------------------------------------------------------------- 3D doctor host (added 2026-12-12)
_DOC = {}
def doctor_overlay(im, t, m=0.0, root=None, x=None, y=None, h=470, who="boy"):
    """Paste the page's 3D doctor mascot (character/doctor.png, from the user's Canva) bottom-right.
    m = voice energy 0..1 -> talking bounce/sway. Works on a PIL RGB image in place; returns it."""
    key = (h, who)
    if key not in _DOC:
        root = root or os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        src = Image.open(os.path.join(root, "character", "doctor.png" if who == "boy" else "doctor_girl.png")).convert("RGBA")
        _DOC[key] = src.resize((int(src.width * h / src.height), h), Image.LANCZOS)
    d = _DOC[key]
    sq = 1 + 0.035 * m + 0.012 * math.sin(t * 3.1)
    dd = d.resize((int(d.width / (sq ** .5)), int(d.height * sq)), Image.BILINEAR)
    ang = 2.2 * math.sin(t * 1.7) + 4.0 * m * math.sin(t * 9)
    dd = dd.rotate(ang, resample=Image.BICUBIC, expand=True)
    x = W - 40 - dd.width if x is None else x
    base = 1690 if y is None else y
    hop = int(-abs(math.sin(t * 7)) * 14 * m)
    sh = Image.new("RGBA", (d.width, 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((20, 15, d.width - 20, 50), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    im.paste(sh, (x + (dd.width - d.width) // 2, base - 35), sh)
    im.paste(dd, (x, base - dd.height + hop), dd)
    return im


RED = (235, 70, 60)
def _otext(d, xy, text, f, fill, stroke=8):
    d.text(xy, text, font=f, fill=fill, anchor="mm", direction="rtl", stroke_width=stroke, stroke_fill=(10, 14, 30))

def cover(bg, l1, l2, l3, series=None, top=560):
    """Cover/first frame in the high-performing format: darkened scene + 3 lines
    (l1 = huge gold number/hook, l2 = white context, l3 = red twist) + corner brackets + series tag."""
    im = bg.convert("RGB").copy()
    ov = Image.new("RGBA", im.size, (8, 12, 28, 0)); od = ImageDraw.Draw(ov)
    for i in range(60):  # dark top band fading down so text pops
        y0 = i * 22; od.rectangle((0, y0, W, y0 + 22), fill=(8, 12, 28, int(200 * max(0, 1 - i / 60) ** 1.2)))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in ((70, 200, 1, 1), (W - 70, 200, -1, 1), (70, 1700, 1, -1), (W - 70, 1700, -1, -1)):
        d.line((x, y, x + 70 * sx, y), fill=WHITE, width=5); d.line((x, y, x, y + 70 * sy), fill=WHITE, width=5)
    if series:
        f = ImageFont.truetype(FB, 44); w = d.textlength(series, font=f) + 60
        d.rounded_rectangle((W / 2 - w / 2, 250, W / 2 + w / 2, 320), radius=35, fill=GOLD)
        d.text((W / 2, 285), series, font=f, fill=NAVY, anchor="mm", direction="rtl")
    y = top
    for txt, size, col in ((l1, 150, GOLD), (l2, 74, WHITE), (l3, 80, RED)):
        if not txt: continue
        f = ImageFont.truetype(FB, size)
        for ln in wrap(d, txt, f, W - 160):
            _otext(d, (W / 2, y), ln, f, col); y += int(size * 1.12)
        y += 10
    d.text((W / 2, 1780), "@kapsulot.zman", font=ImageFont.truetype(FB, 44), fill=GOLD, anchor="mm", stroke_width=4, stroke_fill=(10, 14, 30))
    return im

# ---------------------------------------------------------------- cinematic look (added 2026-12-04)
def cinematic(im, light=(540, 1250), warm=(255, 210, 140), strength=1.0, seed=7):
    """Darken + spotlight + depth blur on edges + vignette + film grain -> dramatic, more 'real' look."""
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - light[0]) / 620) ** 2 + ((yy - light[1]) / 760) ** 2)
    spot = np.clip(1.15 - dist, 0.18, 1.0)[..., None]
    a = a ** 1.25 * (0.35 + 0.75 * spot)  # contrast + darkness outside the light
    tint = np.array(warm, np.float32) / 255
    a = a * (0.8 + 0.2 * tint) + (spot - 0.18) * 0.12 * tint  # warm glow inside the light
    blur = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    m = np.clip((dist - 0.55) * 1.4, 0, 1)[..., None]
    a = a * (1 - m) + blur * m  # depth of field
    vig = np.clip(1.25 - np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2), 0.25, 1)[..., None]
    a = a * vig
    g = np.random.RandomState(seed).normal(0, 0.035, (H, W, 1)).astype(np.float32)
    a = np.clip(a + g, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))

def night_room_bg():
    """Dark interior: wall, wooden floor, window with moon."""
    im = vgrad((22, 26, 40), (40, 34, 38)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1380, W, H), fill=(70, 48, 34))
    for i in range(12): d.line((0, 1380 + i * 48, W, 1380 + i * 48), fill=(58, 40, 28), width=4)
    d.rectangle((120, 380, 420, 820), fill=(30, 45, 80), outline=(90, 70, 50), width=16)
    d.line((270, 380, 270, 820), fill=(90, 70, 50), width=10); d.line((120, 600, 420, 600), fill=(90, 70, 50), width=10)
    d.ellipse((300, 430, 380, 510), fill=(230, 228, 205))
    return im

# ---------------------------------------------------------------- generic person (from video 005)
def person(d, x, y, s=1.0, t=0.0, body=(90, 95, 110), hair="none", arms="down", face="smile", shake=0.0, mustache=False, tie=None):
    """Generic cartoon person, x,y = feet center."""
    d.line((x - 12 * s, y - 70 * s, x - 14 * s, y), fill=(50, 50, 60), width=int(16 * s))
    d.line((x + 12 * s, y - 70 * s, x + 14 * s, y), fill=(50, 50, 60), width=int(16 * s))
    for fx in (x - 14 * s, x + 14 * s):
        d.ellipse((fx - 14 * s, y - 8 * s, fx + 16 * s, y + 6 * s), fill=(40, 30, 25))
    d.rounded_rectangle((x - 36 * s, y - 165 * s, x + 36 * s, y - 62 * s), radius=int(18 * s), fill=body)
    if tie: d.polygon([(x - 8 * s, y - 160 * s), (x + 8 * s, y - 160 * s), (x, y - 100 * s)], fill=tie)
    if arms == "up":
        for sx in (-1, 1):
            d.line((x + sx * 30 * s, y - 150 * s, x + sx * 45 * s, y - 230 * s), fill=body, width=int(16 * s))
            d.ellipse((x + sx * 45 * s - 11 * s, y - 242 * s, x + sx * 45 * s + 11 * s, y - 220 * s), fill=SKIN)
    elif arms == "hold":  # holding a letter in front
        for sx in (-1, 1):
            d.line((x + sx * 30 * s, y - 150 * s, x + sx * 30 * s, y - 115 * s), fill=body, width=int(16 * s))
    elif arms == "point":
        d.line((x - 30 * s, y - 150 * s, x - 40 * s, y - 85 * s), fill=body, width=int(16 * s))
        d.line((x + 30 * s, y - 150 * s, x + 95 * s, y - 175 * s), fill=body, width=int(16 * s))
        d.ellipse((x + 88 * s, y - 186 * s, x + 110 * s, y - 164 * s), fill=SKIN)
    else:
        for sx in (-1, 1):
            d.line((x + sx * 32 * s, y - 150 * s, x + sx * 40 * s, y - 85 * s), fill=body, width=int(16 * s))
    hx = x + shake; hy = y - 205 * s
    if hair == "wild":
        for i in range(14):
            a = math.pi + i * math.pi / 13
            r = 48 + 10 * math.sin(i * 2.3 + t * 3)
            px, py = hx + math.cos(a) * r * s, hy - 8 * s + math.sin(a) * r * s * 0.9
            d.ellipse((px - 20 * s, py - 20 * s, px + 20 * s, py + 20 * s), fill=(238, 238, 240))
        for sx in (-1, 1):
            d.ellipse((hx + sx * 42 * s - 20 * s, hy - 10 * s, hx + sx * 42 * s + 20 * s, hy + 28 * s), fill=(238, 238, 240))
    d.ellipse((hx - 36 * s, hy - 36 * s, hx + 36 * s, hy + 36 * s), fill=SKIN)
    if hair == "dark":
        d.chord((hx - 38 * s, hy - 42 * s, hx + 38 * s, hy + 10 * s), 180, 360, fill=(60, 45, 35))
    for sx in (-1, 1):
        d.ellipse((hx + sx * 13 * s - 5 * s, hy - 4 * s, hx + sx * 13 * s + 5 * s, hy + 6 * s), fill=INK)
    if mustache:
        d.ellipse((hx - 22 * s, hy + 8 * s, hx + 22 * s, hy + 20 * s), fill=(225, 225, 228))
    if face == "smile":
        d.arc((hx - 15 * s, hy + 6 * s, hx + 15 * s, hy + 26 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    elif face == "wow":
        d.ellipse((hx - 7 * s, hy + 16 * s, hx + 7 * s, hy + 30 * s), fill=INK)
    elif face == "sad":
        d.arc((hx - 14 * s, hy + 20 * s, hx + 14 * s, hy + 36 * s), 200, 340, fill=INK, width=max(2, int(3 * s)))


# ---------------------------------------------------------------- envelope (from video 005)
def envelope(d, x, y, s=1.0, opened=False):
    w, h = 150 * s, 100 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(250, 245, 225), outline=INK, width=max(2, int(4 * s)))
    if opened:
        d.polygon([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x, y - h * 1.3)], fill=(240, 232, 205), outline=INK)
    else:
        d.line((x - w / 2, y - h / 2, x, y + 8 * s, x + w / 2, y - h / 2), fill=INK, width=max(2, int(4 * s)))
    d.ellipse((x - 14 * s, y - 6 * s, x + 14 * s, y + 22 * s), fill=(200, 40, 50))



def punch(im, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0):
    """Camera punch-in / shake for dramatic moments."""
    if zoom <= 1.001 and shake <= 0: return im
    dx = math.sin(t * 47) * shake; dy = math.cos(t * 53) * shake
    w, h = W / zoom, H / zoom
    x0 = min(max(cx - w / 2 + dx, 0), W - w); y0 = min(max(cy - h / 2 + dy, 0), H - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)
