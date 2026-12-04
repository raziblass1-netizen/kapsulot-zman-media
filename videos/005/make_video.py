"""Video 005 – איינשטיין קיבל הצעה להיות נשיא ישראל (1952): hook -> animated story -> closing card."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(ROOT, "tools", "fonts", "LiberationSans-Regular.ttf")

SUBS = {
    2: "אלברט איינשטיין: המדען הכי מפורסם בעולם",
    3: "1952: הנשיא הראשון, חיים ויצמן, נפטר. ישראל צריכה נשיא חדש",
    4: "ראש הממשלה דוד בן-גוריון שלח לאיינשטיין מכתב רשמי",
    5: "תעבור לגור בישראל, ותוכל להמשיך במחקר שלך",
    6: "איינשטיין התרגש מאוד... אבל אמר לא",
    7: "בסוף, יצחק בן-צבי נבחר לנשיא השני של ישראל",
}

# ---------------------------------------------------------------- hook card
def make_hook():
    im = vgrad((20, 30, 58), (24, 38, 72)); d = ImageDraw.Draw(im)
    d.rectangle((48, 48, W - 49, H - 49), outline=GOLD, width=4)
    cx = W // 2
    d.line((cx - 52, 228, cx + 52, 228), fill=GOLD, width=8); d.line((cx - 52, 372, cx + 52, 372), fill=GOLD, width=8)
    d.line((cx - 40, 232, cx + 40, 368), fill=GOLD, width=3); d.line((cx + 40, 232, cx - 40, 368), fill=GOLD, width=3)
    d.polygon([(cx - 34, 368), (cx, 332), (cx + 34, 368)], fill=(240, 210, 140))
    fb = ImageFont.truetype(FB, 54); d.text((cx, 470), "קפסולה בתנועה", font=fb, fill=GOLD, anchor="mm", direction="rtl")
    d.line((cx - 110, 525, cx + 110, 525), fill=GOLD, width=3)
    f = ImageFont.truetype(FB, 92)
    for i, ln in enumerate(("איינשטיין...", "נשיא ישראל?!")):
        d.text((cx, 790 + i * 110, ), ln, font=f, fill=WHITE, anchor="mm", direction="rtl")
    fr = ImageFont.truetype(FR, 54); d.text((cx, 1050), "סיפור אמיתי. תישארו עד הסוף", font=fr, fill=(240, 210, 140), anchor="mm", direction="rtl")
    d.text((cx, 1750), "@kapsulot.zman", font=ImageFont.truetype(FB, 46), fill=GOLD, anchor="mm")
    im.save(f"{D}/card_hook.jpg", quality=93)

COVER = ("1952", "ישראל הציעה לאיינשטיין", "להיות הנשיא שלה", "סיפורים יהודיים שלא סיפרו לכם")
def make_cover(t=0.0):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    israel_flag(d, 820, 1080, 1.0, t)
    chair(d, 700, 1560, 1.15, glow=1.0)
    einstein(d, 360, 1560, 1.45, t, arms="hold", face="wow")
    envelope(d, 360, 1440, 0.7, opened=True)
    return cover(cinematic(im, light=(540, 1300)), *COVER)

# ---------------------------------------------------------------- characters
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

def einstein(d, x, y, s=1.0, t=0.0, **kw):
    person(d, x, y, s, t, body=(120, 120, 130), hair="wild", mustache=True, **kw)

def leader(d, x, y, s=1.0, t=0.0, **kw):
    person(d, x, y, s, t, body=(40, 45, 60), hair="dark", tie=(70, 110, 200), **kw)

def israel_flag(d, x, y, s=1.0, t=0.0):
    d.line((x, y, x, y + 260 * s), fill=(90, 70, 50), width=int(8 * s))
    fw, fh = 160 * s, 110 * s
    wav = lambda u: math.sin(t * 5 + u * 4) * 6 * s * u
    d.polygon([(x, y), (x + fw, y + wav(1)), (x + fw, y + fh + wav(1)), (x, y + fh)], fill=WHITE, outline=(200, 200, 210))
    for yy in (0.12, 0.78):
        d.polygon([(x, y + fh * yy), (x + fw, y + fh * yy + wav(1)), (x + fw, y + fh * (yy + 0.1) + wav(1)), (x, y + fh * (yy + 0.1))], fill=(30, 70, 180))
    cx, cy, r = x + fw / 2, y + fh / 2 + wav(0.5), 22 * s
    for k in (0, 1):
        pts = [(cx + r * math.cos(math.pi / 2 + k * math.pi / 3 + j * 2 * math.pi / 3), cy - r * math.sin(math.pi / 2 + k * math.pi / 3 + j * 2 * math.pi / 3)) for j in range(3)]
        d.polygon(pts, outline=(30, 70, 180), width=max(2, int(4 * s)))

def envelope(d, x, y, s=1.0, opened=False):
    w, h = 150 * s, 100 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(250, 245, 225), outline=INK, width=max(2, int(4 * s)))
    if opened:
        d.polygon([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x, y - h * 1.3)], fill=(240, 232, 205), outline=INK)
    else:
        d.line((x - w / 2, y - h / 2, x, y + 8 * s, x + w / 2, y - h / 2), fill=INK, width=max(2, int(4 * s)))
    d.ellipse((x - 14 * s, y - 6 * s, x + 14 * s, y + 22 * s), fill=(200, 40, 50))

def chair(d, x, y, s=1.0, glow=0.0):
    if glow > 0:
        for r in range(6, 0, -1):
            a = int(40 * glow * r / 6)
            d.ellipse((x - r * 45 * s, y - 200 * s - r * 40 * s, x + r * 45 * s, y - 200 * s + r * 40 * s), outline=(255, 230, 150), width=3)
    d.rounded_rectangle((x - 90 * s, y - 380 * s, x + 90 * s, y - 150 * s), radius=int(30 * s), fill=(150, 30, 45), outline=GOLD, width=int(8 * s))
    d.rectangle((x - 110 * s, y - 160 * s, x + 110 * s, y - 110 * s), fill=(170, 40, 55), outline=GOLD, width=int(6 * s))
    for sx in (-1, 1):
        d.line((x + sx * 95 * s, y - 110 * s, x + sx * 95 * s, y), fill=GOLD, width=int(12 * s))

def blackboard(d, x, y, s=1.0, p=1.0):
    d.rectangle((x - 260 * s, y - 330 * s, x + 260 * s, y), fill=(40, 70, 55), outline=(140, 100, 60), width=int(14 * s))
    f = ImageFont.truetype(FB, int(110 * s))
    txt = "E=mc"; n = max(0, int(5 * min(1, p * 1.6)))
    d.text((x - 20 * s, y - 170 * s), txt[:n], font=f, fill=(240, 240, 230), anchor="mm")
    if n >= 5:
        tw = d.textlength(txt, font=f)
        d.text((x - 20 * s + tw / 2 + 8 * s, y - 230 * s), "2", font=ImageFont.truetype(FB, int(60 * s)), fill=(240, 240, 230), anchor="lm")

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 8:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        einstein(d, 300, 1640, 1.2, t, arms="up", face="smile"); return im
    if k == 2:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 100, 380, 0.8)
        blackboard(d, 540, 1050, 1.15, p)
        einstein(d, 300 + 30 * math.sin(t * 1.5), 1300, 1.1, t, arms="point")
        if p > 0.55:
            for i in range(5):
                a = t * 2 + i * 1.25
                cx, cy = 820 + math.cos(a) * 90, 420 + math.sin(a) * 40
                d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=GOLD)
            bubble(d, 820, 560, "מפורסם!", 0.8, col=(255, 240, 170))
        return im
    if k == 3:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 640, 420, 0.8)
        israel_flag(d, 160, 760, 1.2, t)
        chair(d, 620, 1250, 1.2, glow=p)
        if p > 0.5:
            f = ImageFont.truetype(FB, 64)
            d.text((620, 690 - 20 * (1 - ease((p - 0.5) * 3))), "דרוש נשיא!", font=f, fill=NAVY, anchor="mm", direction="rtl")
        return im
    if k == 4:
        im = sea_bg(t); d = ImageDraw.Draw(im); cloud(d, 420, 420, 0.7)
        island(d, 200, 1270, 0.6); island(d, 880, 1270, 0.6)
        israel_flag(d, 90, 820, 0.9, t)
        leader(d, 200, 1240, 1.0, t, arms="point" if p < 0.4 else "down")
        flag(d, 820, 820, "us", 0.9, t)
        einstein(d, 900, 1240, 1.0, t, face="wow" if p > 0.8 else "smile")
        q = ease((p - 0.15) / 0.65)
        ex = 320 + 480 * q; ey = 1000 - math.sin(q * math.pi) * 380
        envelope(d, ex, ey, 1.0)
        return im
    if k == 5:
        im = day_bg(); d = ImageDraw.Draw(im)
        einstein(d, 300, 1300, 1.2, t, arms="hold")
        envelope(d, 300, 1200, 0.8, opened=True)
        if p > 0.15:
            d.rounded_rectangle((520, 520, 1020, 960), radius=30, fill=(250, 245, 225), outline=INK, width=4)
            f = ImageFont.truetype(FB, 52)
            lines = ("לכבוד איינשטיין:", "עבור לגור בישראל", "והמשך במחקר שלך")
            for i, ln in enumerate(lines):
                if p > 0.2 + i * 0.2:
                    d.text((770, 610 + i * 120), ln, font=f, fill=INK, anchor="mm", direction="rtl")
            israel_flag(d, 900, 300, 0.6, t)
        return im
    if k == 6:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 600, 420, 0.8)
        sh = math.sin(t * 9) * 14 if p > 0.35 else 0
        einstein(d, 380, 1300, 1.3, t, face="sad" if p > 0.35 else "wow", shake=sh, arms="hold")
        if p < 0.4:
            bubble(d, 560, 700, "וואו... אני?!", 0.85, col=(255, 240, 170))
        else:
            bubble(d, 600, 700, "תודה, אבל לא", 0.9, col=(255, 225, 225))
        chair(d, 860, 1290, 0.6)
        return im
    if k == 7:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 120, 420, 0.7)
        israel_flag(d, 80, 760, 0.9, t)
        if p < 0.45:
            leader(d, 380, 1260, 1.15, t, face="smile")
            bubble(d, 420, 760, "פיו!", 0.95, col=(220, 240, 255))
            einstein(d, 820, 1260, 0.9, t, arms="up")
        else:
            q = ease((p - 0.45) * 3)
            person(d, 560, 1260, 1.2, t, body=(55, 60, 80), hair="dark", tie=(200, 170, 60), arms="up")
            crown(d, 560, 780 - 120 * (1 - q), 0.7)
            bubble(d, 560, 560, "הנשיא השני!", 0.85, col=(255, 240, 170))
        return im

if __name__ == "__main__":
    make_hook(); make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 9):
            im = scene(k, 3.0, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=58)
            im.resize((360, 640)).save(f"/tmp/f005_{k}.jpg")
    else:
        total = render_video(D, 8, scene, SUBS, os.path.join(D, "..", "005.mp4"), ROOT)
        print(f"{total:.1f}s")
