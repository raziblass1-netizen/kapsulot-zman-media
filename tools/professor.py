"""'פרופסור קפסולה' – semi-realistic storyteller character (soft shading, gradients, shadows).

base(scale) -> RGBA image of the static character (body, head, hair, glasses frame) and a dict of anchor points.
face(img, anchors, mouth, blink, t) draws the animated parts (eyes, brows, mouth) on a copy.
All drawing is done at 2x and downsampled for smooth edges.
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def _radial(size, inner, outer, center=(0.45, 0.4), power=1.4):
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    cx, cy = center[0] * w, center[1] * h
    md = math.hypot(max(cx, w - cx), max(cy, h - cy))
    for y in range(h):
        for x in range(w):
            t = min(1.0, (math.hypot(x - cx, y - cy) / md) ** power)
            px[x, y] = tuple(int(inner[i] + (outer[i] - inner[i]) * t) for i in range(3))
    return img

def _shape(size, draw_fn):
    m = Image.new("L", size, 0); draw_fn(ImageDraw.Draw(m)); return m

def _paint(canvas, mask, fill_img, blur=0):
    if blur: mask = mask.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(fill_img, (0, 0), mask)

def _shadow(canvas, mask, offset=(0, 0), blur=12, opacity=110, color=(10, 15, 30)):
    m = mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * opacity // 255)
    sh = Image.new("L", canvas.size, 0); sh.paste(m, offset)
    canvas.paste(Image.new("RGB", canvas.size, color), (0, 0), sh)

def base(scale=1.0):
    K = 2
    W, H = int(680 * scale * K), int(640 * scale * K)
    s = scale * K
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rgb = Image.new("RGB", (W, H), (0, 0, 0))
    alpha = Image.new("L", (W, H), 0)
    cx = int(250 * s)
    hy = int(215 * s)  # head center y

    def layer(draw_fn, fill, blur=0, shadow=None):
        m = _shape((W, H), draw_fn)
        if shadow: _shadow(rgb, m, *shadow)
        if isinstance(fill, tuple): fill = Image.new("RGB", (W, H), fill)
        _paint(rgb, m, fill, blur)
        alpha.paste(255, (0, 0), m)
        return m

    # --- body: sweater with shading
    sweater = _radial((W, H), (74, 108, 168), (34, 56, 102), center=(0.42, 0.75), power=1.1)
    body = lambda d: (d.ellipse((cx - 205 * s, hy + 120 * s, cx + 205 * s, hy + 330 * s), fill=255), d.rectangle((cx - 205 * s, hy + 225 * s, cx + 205 * s, H), fill=255))
    import random as _r; rr_ = _r.Random(3)
    knit = sweater.copy(); kd = ImageDraw.Draw(knit)
    for yy in range(0, H, int(10 * s)):
        for xx in range(0, W, int(8 * s)):
            c = knit.getpixel((min(W - 1, xx), min(H - 1, yy))); dv = rr_.randint(-7, 7)
            kd.arc((xx, yy, xx + 8 * s, yy + 10 * s), 20, 160, fill=tuple(max(0, min(255, v + dv - 6)) for v in c), width=max(1, int(1.5 * s)))
    sweater = knit
    layer(body, sweater)
    # sweater ribbing / folds
    fold = Image.new("RGB", (W, H), (28, 46, 88))
    for dx in (-110, 110):
        m = _shape((W, H), lambda d, dx=dx: d.line((cx + dx * s, hy + 230 * s, cx + dx * 0.8 * s, H), fill=255, width=int(6 * s)))
        _paint(rgb, m, fold, blur=int(6 * s))
    layer(lambda d: d.ellipse((cx - 82 * s, hy + 118 * s, cx + 82 * s, hy + 175 * s), fill=255), (40, 64, 116))
    # shirt collar V + tie
    layer(lambda d: d.polygon([(cx - 70 * s, hy + 135 * s), (cx + 70 * s, hy + 135 * s), (cx, hy + 250 * s)], fill=255), (246, 242, 232))
    layer(lambda d: d.polygon([(cx - 70 * s, hy + 135 * s), (cx - 10 * s, hy + 150 * s), (cx - 38 * s, hy + 200 * s)], fill=255), (226, 220, 206))
    layer(lambda d: d.polygon([(cx + 70 * s, hy + 135 * s), (cx + 10 * s, hy + 150 * s), (cx + 38 * s, hy + 200 * s)], fill=255), (226, 220, 206))
    # bow tie (gold, shaded)
    bow = _radial((W, H), (246, 205, 100), (190, 135, 40), center=(0.5, 0.42))
    layer(lambda d: d.polygon([(cx - 55 * s, hy + 150 * s), (cx, hy + 172 * s), (cx - 55 * s, hy + 196 * s)], fill=255), bow)
    layer(lambda d: d.polygon([(cx + 55 * s, hy + 150 * s), (cx, hy + 172 * s), (cx + 55 * s, hy + 196 * s)], fill=255), bow)
    layer(lambda d: d.ellipse((cx - 14 * s, hy + 158 * s, cx + 14 * s, hy + 186 * s), fill=255), (205, 150, 50))
    # hourglass pin
    px_, py_ = cx - 100 * s, hy + 275 * s
    layer(lambda d: d.polygon([(px_ - 16 * s, py_ - 26 * s), (px_ + 16 * s, py_ - 26 * s), (px_, py_), (px_ + 16 * s, py_ + 26 * s), (px_ - 16 * s, py_ + 26 * s), (px_, py_)], fill=255), (233, 185, 73))
    # --- neck with shadow under chin
    skin = _radial((W, H), (252, 218, 188), (214, 160, 126), center=(0.42, 0.28), power=1.2)
    layer(lambda d: d.rounded_rectangle((cx - 40 * s, hy + 80 * s, cx + 40 * s, hy + 150 * s), radius=int(14 * s), fill=255), skin)
    neck_sh = _shape((W, H), lambda d: d.ellipse((cx - 50 * s, hy + 70 * s, cx + 50 * s, hy + 120 * s), fill=255))
    _paint(rgb, neck_sh, Image.new("RGB", (W, H), (190, 135, 105)), blur=int(10 * s))
    # --- ears
    for sx in (-1, 1):
        layer(lambda d, sx=sx: d.ellipse((cx + sx * 128 * s - 26 * s, hy - 15 * s, cx + sx * 128 * s + 26 * s, hy + 45 * s), fill=255), skin)
        inner = _shape((W, H), lambda d, sx=sx: d.ellipse((cx + sx * 128 * s - 12 * s, hy - 2 * s, cx + sx * 128 * s + 12 * s, hy + 32 * s), fill=255))
        _paint(rgb, inner, Image.new("RGB", (W, H), (205, 145, 115)), blur=int(4 * s))
    # --- head (slightly oval) with soft drop shadow on collar
    head = lambda d: (d.ellipse((cx - 122 * s, hy - 145 * s, cx + 122 * s, hy + 95 * s), fill=255), d.ellipse((cx - 98 * s, hy - 20 * s, cx + 98 * s, hy + 132 * s), fill=255))
    layer(head, skin, shadow=((0, int(10 * s)), int(14 * s), 90))
    for sx in (-1, 1):
        sock = _shape((W, H), lambda d, sx=sx: d.ellipse((cx + sx * 52 * s - 34 * s, hy - 40 * s, cx + sx * 52 * s + 34 * s, hy + 12 * s), fill=120))
        _paint(rgb, sock, Image.new("RGB", (W, H), (210, 160, 130)), blur=int(10 * s))
        side = _shape((W, H), lambda d, sx=sx: d.ellipse((cx + sx * 118 * s - 40 * s, hy - 100 * s, cx + sx * 118 * s + 30 * s, hy + 110 * s), fill=110))
        _paint(rgb, side, Image.new("RGB", (W, H), (200, 145, 112)), blur=int(18 * s))
    chin = _shape((W, H), lambda d: d.ellipse((cx - 40 * s, hy + 100 * s, cx + 40 * s, hy + 128 * s), fill=90))
    _paint(rgb, chin, Image.new("RGB", (W, H), (205, 150, 118)), blur=int(8 * s))
    # cheek warmth + nose shading
    for sx in (-1, 1):
        ck = _shape((W, H), lambda d, sx=sx: d.ellipse((cx + sx * 72 * s - 28 * s, hy + 20 * s, cx + sx * 72 * s + 28 * s, hy + 58 * s), fill=150))
        _paint(rgb, ck, Image.new("RGB", (W, H), (240, 150, 140)), blur=int(12 * s))
    nose_sh = _shape((W, H), lambda d: d.ellipse((cx - 16 * s, hy - 5 * s, cx + 20 * s, hy + 42 * s), fill=160))
    _paint(rgb, nose_sh, Image.new("RGB", (W, H), (205, 150, 118)), blur=int(6 * s))
    nose = _shape((W, H), lambda d: d.ellipse((cx - 14 * s, hy + 2 * s, cx + 12 * s, hy + 36 * s), fill=255))
    _paint(rgb, nose, _radial((W, H), (255, 226, 200), (226, 172, 140), center=(0.48, 0.33)), blur=int(2 * s))
    for sx in (-1, 1):
        no = _shape((W, H), lambda d, sx=sx: d.ellipse((cx + sx * 9 * s - 5 * s, hy + 28 * s, cx + sx * 9 * s + 5 * s, hy + 35 * s), fill=200))
        _paint(rgb, no, Image.new("RGB", (W, H), (150, 95, 75)), blur=int(1.5 * s))
    # --- hair: curly volume with highlights, receding top
    hair_dark, hair_mid, hair_hi = (70, 44, 30), (104, 68, 45), (150, 105, 72)
    import random; rnd = random.Random(7); curls = []
    for ang in range(150, 391, 9):
        a = math.radians(ang); rr = 128 + rnd.uniform(-6, 10)
        x, y = rr * math.cos(a), -40 + rr * 0.95 * math.sin(a) * (1 if math.sin(a) < 0 else 0.25)
        if y < 10: curls.append((x, y, rnd.uniform(22, 30)))
    for _ in range(26):
        a = math.radians(rnd.uniform(195, 345)); rr = rnd.uniform(70, 118)
        curls.append((rr * math.cos(a), -40 + rr * math.sin(a), rnd.uniform(20, 27)))
    hm = _shape((W, H), lambda d: [d.ellipse((cx + (dx - r) * s, hy + (dy - r) * s, cx + (dx + r) * s, hy + (dy + r) * s), fill=255) for dx, dy, r in curls])
    _shadow(rgb, hm, (0, int(6 * s)), int(8 * s), 120)
    _paint(rgb, hm, Image.new("RGB", (W, H), hair_dark))
    alpha.paste(255, (0, 0), hm)
    for dx, dy, r in curls:
        hl = _shape((W, H), lambda d, dx=dx, dy=dy, r=r: d.ellipse((cx + (dx - r * 0.7) * s, hy + (dy - r * 0.8) * s, cx + (dx + r * 0.3) * s, hy + (dy + r * 0.1) * s), fill=200))
        _paint(rgb, hl, Image.new("RGB", (W, H), hair_mid), blur=int(5 * s))
        hl2 = _shape((W, H), lambda d, dx=dx, dy=dy, r=r: d.ellipse((cx + (dx - r * 0.45) * s, hy + (dy - r * 0.6) * s, cx + (dx - r * 0.05) * s, hy + (dy - r * 0.25) * s), fill=170))
        _paint(rgb, hl2, Image.new("RGB", (W, H), (170, 165, 160) if abs(dx) > 112 and dy > -60 else hair_hi), blur=int(3 * s))
    # forehead shine
    sh = _shape((W, H), lambda d: d.ellipse((cx - 50 * s, hy - 95 * s, cx + 10 * s, hy - 55 * s), fill=90))
    _paint(rgb, sh, Image.new("RGB", (W, H), (255, 240, 225)), blur=int(10 * s))
    # moustache (soft)
    mo = _shape((W, H), lambda d: (d.chord((cx - 46 * s, hy + 36 * s, cx + 2 * s, hy + 62 * s), 180, 360, fill=255), d.chord((cx - 2 * s, hy + 36 * s, cx + 46 * s, hy + 62 * s), 180, 360, fill=255)))
    _paint(rgb, mo, Image.new("RGB", (W, H), hair_mid), blur=int(1.5 * s))
    st = _shape((W, H), lambda d: [d.line((cx + x * s, hy + 40 * s, cx + (x * 1.15) * s, hy + 58 * s), fill=200, width=int(2 * s)) for x in range(-40, 42, 7)])
    _paint(rgb, st, Image.new("RGB", (W, H), hair_dark))
    # glasses (frames are static; eyes drawn per frame beneath via separate layer => draw frames in overlay)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(overlay)
    eyes = []
    for sx in (-1, 1):
        ex, ey = cx + sx * 52 * s, hy - 12 * s
        eyes.append((ex, ey))
        od.ellipse((ex - 38 * s, ey - 32 * s, ex + 38 * s, ey + 32 * s), outline=(150, 110, 45, 255), width=int(4.5 * s))
        od.arc((ex - 30 * s, ey - 28 * s, ex + 8 * s, ey + 6 * s), 200, 260, fill=(255, 255, 255, 140), width=int(4 * s))
    od.arc((cx - 16 * s, hy - 26 * s, cx + 16 * s, hy - 6 * s), 200, 340, fill=(176, 128, 48, 255), width=int(6 * s))
    img = Image.merge("RGBA", (*rgb.split(), alpha))
    anchors = {"eyes": eyes, "mouth": (cx, hy + 72 * s), "brow_y": hy - 62 * s, "s": s, "K": K,
               "hand": (cx + 190 * s, hy + 230 * s), "overlay": overlay}
    return img, anchors

def frame(base_img, anchors, mouth=0.0, blink=False, t=0.0):
    """Return RGBA character (at 2x) with animated eyes, brows, mouth, and pointer arm."""
    im = base_img.copy(); d = ImageDraw.Draw(im); s = anchors["s"]
    # eyes
    for i, (ex, ey) in enumerate(anchors["eyes"]):
        if blink:
            d.arc((ex - 17 * s, ey - 10 * s, ex + 17 * s, ey + 8 * s), 20, 160, fill=(60, 40, 30, 255), width=int(5 * s))
        else:
            d.ellipse((ex - 15 * s, ey - 11 * s, ex + 15 * s, ey + 11 * s), fill=(250, 248, 244, 255))
            look = math.sin(t * 0.7) * 3 * s
            d.ellipse((ex - 10 * s + look, ey - 10 * s, ex + 10 * s + look, ey + 11 * s), fill=(92, 62, 40, 255))
            d.ellipse((ex - 5 * s + look, ey - 5 * s, ex + 5 * s + look, ey + 6 * s), fill=(20, 14, 10, 255))
            d.ellipse((ex - 2 * s + look, ey - 7 * s, ex + 3 * s + look, ey - 2 * s), fill=(255, 255, 255, 255))
            d.arc((ex - 16 * s, ey - 13 * s, ex + 16 * s, ey + 9 * s), 195, 345, fill=(70, 45, 35, 255), width=int(4 * s))
            d.arc((ex - 15 * s, ey - 9 * s, ex + 15 * s, ey + 13 * s), 30, 150, fill=(200, 150, 125, 255), width=int(2 * s))
        rise = 7 * s * min(1.0, mouth * 2)
        sx = -1 if i == 0 else 1
        by = anchors["brow_y"] - rise
        for j in range(14):
            u = j / 13; bx = ex - sx * 24 * s + sx * 46 * s * u; byy = by + 6 * s - math.sin(u * math.pi) * 8 * s
            d.line((bx, byy + 3 * s, bx + sx * 6 * s, byy - 4 * s), fill=(78, 50, 34, 255), width=max(2, int(3 * s)))
    # mouth
    mx, my = anchors["mouth"]; mw = 30 * s
    if mouth < 0.08:
        d.chord((mx - mw * 0.8, my - 8 * s, mx + mw * 0.8, my + 14 * s), 0, 180, fill=(190, 105, 100, 255))
        d.arc((mx - mw, my - 20 * s, mx + mw, my + 8 * s), 25, 155, fill=(130, 60, 60, 255), width=int(4 * s))
    else:
        oh = (8 + 30 * min(1.0, mouth)) * s
        d.chord((mx - mw, my - 8 * s, mx + mw, my + oh), 0, 180, fill=(110, 40, 45, 255))
        d.rectangle((mx - mw * 0.75, my - 6 * s, mx + mw * 0.75, my + 2 * s), fill=(250, 248, 240, 255))
        d.ellipse((mx - mw * 0.45, my + oh * 0.4, mx + mw * 0.45, my + oh * 0.95), fill=(220, 105, 110, 255))
        d.arc((mx - mw, my - 10 * s, mx + mw, my + oh + 2 * s), 0, 180, fill=(185, 100, 95, 255), width=int(6 * s))
        d.line((mx - mw, my - 8 * s, mx + mw, my - 8 * s), fill=(175, 95, 90, 255), width=int(5 * s))
    im.alpha_composite(anchors["overlay"])
    # arm + pointer
    ax, ay = anchors["hand"]; ax += 10 * s; ay -= 20 * s
    ang = math.radians(-40 + math.sin(t * 4) * 16 * min(1.0, mouth * 3))
    hx, hy = ax + 95 * s * math.cos(ang), ay + 95 * s * math.sin(ang)
    d = ImageDraw.Draw(im)
    d.line((ax - 30 * s, ay + 10 * s, hx, hy), fill=(46, 72, 128, 255), width=int(46 * s))
    d.ellipse((hx - 26 * s, hy - 24 * s, hx + 24 * s, hy + 26 * s), fill=(236, 190, 156, 255))
    for j in range(4):
        fx = hx - 16 * s + j * 11 * s
        d.ellipse((fx - 7 * s, hy - 30 * s, fx + 7 * s, hy - 12 * s), fill=(242, 198, 165, 255), outline=(205, 150, 118, 255), width=max(1, int(1.5 * s)))
    d.ellipse((hx + 12 * s, hy - 6 * s, hx + 30 * s, hy + 10 * s), fill=(242, 198, 165, 255), outline=(205, 150, 118, 255), width=max(1, int(1.5 * s)))
    tx, ty = hx + 180 * s * math.cos(ang - 0.5), hy + 180 * s * math.sin(ang - 0.5)
    d.line((hx, hy, tx, ty), fill=(140, 92, 55, 255), width=int(10 * s))
    d.ellipse((tx - 10 * s, ty - 10 * s, tx + 10 * s, ty + 10 * s), fill=(233, 185, 73, 255))
    return im

if __name__ == "__main__":
    import sys
    b, a = base(1.0)
    f = frame(b, a, mouth=0.5, blink=False, t=1.0)
    bg = Image.new("RGBA", f.size, (20, 33, 61, 255)); bg.alpha_composite(f)
    bg.resize((f.width // 2, f.height // 2), Image.LANCZOS).convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/prof.jpg", quality=95)
