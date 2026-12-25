"""2D puppet rig for the page's 3D doctor mascots (character/doctor.png = boy, character/doctor_girl.png = girl).
The source art is a single still, so the rig cuts it into body / left leg / right leg, fakes a talking mouth,
swaps the flask for a story prop, and walks the character around the bottom-right of the frame.
Coordinates below are in a 600-px-tall normalised space of each image."""
import math, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RIG = {  # mouth box, flask box (to cover), hip line, leg split x, glove (where the prop's handle meets the hand)
    "boy":  dict(file="doctor.png",      mouth=(150, 226, 216, 264), flask=(12, 205, 104, 338), hip=468, split=200, glove=(40, 285)),
    "girl": dict(file="doctor_girl.png", mouth=(163, 222, 217, 262), flask=(10, 205, 100, 330), hip=470, split=195, glove=(38, 282)),
}
_CACHE = {}


def _load(who, prop, h):
    key = (who, prop, h)
    if key in _CACHE: return _CACHE[key]
    r = RIG[who]
    src = Image.open(os.path.join(ROOT, "character", r["file"])).convert("RGBA")
    s0 = 600 / src.height
    base = src.resize((round(src.width * s0), 600), Image.LANCZOS)
    w0 = base.width
    # closed-mouth version: paint the mouth with cheek skin and draw a small smile
    mx0, my0, mx1, my1 = r["mouth"]
    import numpy as np, cv2
    arr = np.array(base); rgb = np.ascontiguousarray(arr[..., :3])
    mask = np.zeros(rgb.shape[:2], np.uint8); cv2.ellipse(mask, ((mx0 + mx1) // 2, (my0 + my1) // 2), ((mx1 - mx0) // 2 + 4, (my1 - my0) // 2 + 4), 0, 0, 360, 255, -1)
    rgb = cv2.inpaint(rgb, mask, 9, cv2.INPAINT_TELEA)
    closed = Image.fromarray(np.dstack([rgb, arr[..., 3]]), "RGBA"); d = ImageDraw.Draw(closed)
    cx = (mx0 + mx1) / 2; d.arc((cx - 18, my0 + 4, cx + 18, my0 + 24), 25, 155, fill=(120, 50, 45, 255), width=4)
    mouth_open = base.crop((mx0, my0, mx1, my1))
    # prop instead of the flask
    def with_prop(img):
        if prop == "flask": return img
        out = img.copy(); fx0, fy0, fx1, fy1 = r["flask"]; gx, gy = r["glove"]
        px = out.load()
        for yy in range(fy0, min(fy1 + 1, out.height)):       # erase the glowing flask (cyan pixels), keep the dark glove
            for xx in range(max(0, fx0 - 10), min(out.width, fx1 + 12)):
                rr_, gg_, bb_, aa_ = px[xx, yy]
                if aa_ and (gg_ > rr_ + 18 and bb_ > rr_ + 8 or (rr_ + gg_ + bb_ > 560 and abs(gg_ - bb_) < 40 and xx < fx1 - 8)):
                    px[xx, yy] = (0, 0, 0, 0)
        glove = img.crop((gx - 34, gy - 44, gx + 34, gy + 34))
        gm = glove.convert("L").point(lambda v: 255 if v < 95 else 0)
        gm = Image.composite(gm, Image.new("L", gm.size, 0), glove.split()[3])
        d = ImageDraw.Draw(out)
        if prop == "magnifier":
            cx, cy, rr = (fx0 + fx1) / 2 + 2, fy0 + 40, 48
            d.line((gx + 2, gy + 10, cx - 10, cy + rr), fill=(90, 55, 30, 255), width=16)
            d.ellipse((cx - rr - 8, cy - rr - 8, cx + rr + 8, cy + rr + 8), fill=(200, 160, 60, 255))
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(200, 230, 245, 255))
            d.ellipse((cx - rr + 10, cy - rr + 10, cx - 4, cy - 4), fill=(250, 252, 255, 255))
            d.arc((cx - rr + 6, cy - rr + 6, cx + rr - 6, cy + rr - 6), 200, 260, fill=(255, 255, 255, 255), width=6)
        elif prop == "bamba":
            x0, y0, x1, y1 = fx0 - 6, fy0 + 6, fx1 + 14, fy1 - 4
            d.polygon([(x0, y0 + 10), (x1, y0), (x1 - 4, y1), (x0 + 4, y1 + 6)], fill=(240, 130, 30, 255))
            d.rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 18), fill=(250, 200, 60, 255))
            from PIL import ImageFont
            fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 10)
            try:
                import anim_lib as _al; fnt = ImageFont.truetype(_al.FB, 23)
            except Exception: pass
            d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 6), "במבה", font=fnt, fill=(30, 60, 160, 255), anchor="mm", direction="rtl")
        elif prop == "book":
            d.rounded_rectangle((fx0 - 4, fy0 + 30, fx1 + 8, fy1 - 10), radius=8, fill=(130, 40, 40, 255))
            d.rectangle((fx0 + 4, fy0 + 38, fx1, fy1 - 18), fill=(245, 235, 210, 255))
            for i in range(5): d.line((fx0 + 14, fy0 + 60 + i * 16, fx1 - 10, fy0 + 60 + i * 16), fill=(150, 130, 100, 255), width=3)
        elif prop == "globe":
            cx, cy, rr = (fx0 + fx1) / 2, fy0 + 60, 52
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(50, 120, 200, 255))
            for (ox, oy, a, b) in ((-20, -15, 26, 18), (18, 10, 22, 26), (-8, 28, 16, 10)):
                d.ellipse((cx + ox - a, cy + oy - b, cx + ox + a, cy + oy + b), fill=(80, 170, 90, 255))
            d.line((gx + 6, gy + 18, cx, cy + rr), fill=(200, 160, 60, 255), width=10)
        elif prop == "ball":  # classic black-and-white football
            import math as _m
            cx, cy, rr = (fx0 + fx1) / 2, fy0 + 58, 50
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(250, 250, 250, 255), outline=(40, 40, 45, 255), width=4)
            pent = lambda x, y, s, a0: [(x + s * _m.cos(a0 + k * 2 * _m.pi / 5), y + s * _m.sin(a0 + k * 2 * _m.pi / 5)) for k in range(5)]
            d.polygon(pent(cx, cy, 16, -_m.pi / 2), fill=(30, 30, 35, 255))
            for k in range(5):
                a = -_m.pi / 2 + k * 2 * _m.pi / 5
                px_, py_ = cx + _m.cos(a) * 38, cy + _m.sin(a) * 38
                d.line((cx + _m.cos(a) * 16, cy + _m.sin(a) * 16, px_, py_), fill=(40, 40, 45, 255), width=3)
                d.polygon(pent(px_, py_, 11, a + _m.pi), fill=(30, 30, 35, 255))
        # redraw only the dark glove on top so the hand holds the prop
        out.paste(glove, (gx - 34, gy - 44), gm)
        return out
    open_full, closed_full = with_prop(base), with_prop(closed)
    hip, split = r["hip"], r["split"]
    def parts(img):
        body = img.copy(); ImageDraw.Draw(body).rectangle((0, hip + 6, w0, 600), fill=(0, 0, 0, 0))
        legL = img.crop((0, hip - 6, split, 600)); legR = img.crop((split, hip - 6, w0, 600))
        return body, legL, legR
    res = {"open": parts(open_full), "closed": parts(closed_full), "mouth": mouth_open, "w0": w0, "r": r, "scale": h / 600}
    _CACHE[key] = res
    return res


def track(t, starts, total):
    """Choreography: walk in from the right, then a short stroll on every scene change, alternating sides of the corner."""
    home = [880, 790]
    if t < 1.1:
        q = t / 1.1; x = W + 220 + (home[0] - W - 220) * (1 - (1 - q) ** 2)
        return x, -1, 1.0
    k = max(i for i, s in enumerate(starts) if s <= t)
    a, b = home[(k - 1) % 2] if k > 0 else home[0], home[k % 2]
    lt = t - starts[k]
    if k == 0 or lt > 0.9: return (b if k > 0 else home[0]), (-1 if k % 2 else 1) if k > 0 else 1, 0.0
    q = lt / 0.9; x = a + (b - a) * (q * q * (3 - 2 * q))
    return x, (1 if b > a else -1), 1.0


def draw(im, t, energy, starts, total, who="boy", prop="flask", h=480, base_y=1650):
    x, facing, walking = track(t, starts, total)
    return draw_at(im, t, energy, x, facing, walking, who, prop, h, base_y)


def draw_at(im, t, energy, x, facing=1, walking=0.0, who="boy", prop="flask", h=480, base_y=1650, gesture=0.0):
    """Draw the puppet with its feet centred at (x, base_y). facing 1 = as drawn, -1 = mirrored."""
    R = _load(who, prop, h); r = R["r"]; s = R["scale"]
    talk = max(0.0, min(1.0, energy))
    body, legL, legR = R["closed"]
    body = body.copy()
    if talk > 0.15:  # open mouth, stretched with the voice
        mx0, my0, mx1, my1 = r["mouth"]; mo = R["mouth"]
        hh = max(8, int(mo.height * (0.45 + 0.55 * talk)))
        body.alpha_composite(mo.resize((mo.width, hh), Image.BILINEAR), (mx0, my0))
    w0 = R["w0"]; hip, split = r["hip"], r["split"]
    phase = t * 9.0
    swing = 16 * math.sin(phase) * walking
    bob = (abs(math.sin(phase)) * 9 * walking) + 3 * math.sin(t * 2.2) * (1 - walking) + 10 * gesture
    tilt = (2.5 * math.sin(t * 1.6) + 4 * talk * math.sin(t * 7.5)) * (1 - walking) + 3 * math.sin(phase) * walking
    canvas = Image.new("RGBA", (w0 + 120, 720), (0, 0, 0, 0)); ox, oy = 60, 80
    for leg, px, ang in ((legL, split - 55, swing), (legR, split + 55, -swing)):
        lg = leg.rotate(ang, resample=Image.BICUBIC, center=(px - (0 if leg is legL else split), 6), expand=False)
        lift = max(0, math.sin(phase + (0 if leg is legL else math.pi))) * 10 * walking
        canvas.alpha_composite(lg, (ox + (0 if leg is legL else split), int(oy + hip - 6 - lift)))
    bd = body.rotate(tilt, resample=Image.BICUBIC, center=(w0 / 2, hip), expand=False)
    canvas.alpha_composite(bd, (ox, int(oy - bob)))
    if facing < 0: canvas = canvas.transpose(Image.FLIP_LEFT_RIGHT)
    sq = 1 + 0.02 * talk * (1 - walking)
    cw, ch = int(canvas.width * s), int(canvas.height * s * sq)
    canvas = canvas.resize((cw, ch), Image.BILINEAR)
    sh = Image.new("RGBA", (int(w0 * s), 50), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((10, 10, sh.width - 10, 44), fill=(0, 0, 0, 110)); sh = sh.filter(ImageFilter.GaussianBlur(8))
    feet_y = int((oy + 600) * s * sq)
    im.paste(sh, (int(x - sh.width / 2), base_y - 30), sh)
    im.paste(canvas, (int(x - cw / 2), int(base_y - feet_y)), canvas)
    return im
