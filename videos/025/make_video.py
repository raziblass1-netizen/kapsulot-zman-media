"""Video 025 (short) – אדווין בות' הציל את רוברט, הבן של לינקולן (ג'רזי סיטי, מלחמת האזרחים)."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "הבן של לינקולן נופל",
    2: "יד של זר תפסה בצווארון",
    3: "השחקן הכי מפורסם באמריקה",
    4: "אח שלו התנקש בלינקולן",
    5: "אחד הציל, השני פגע",
}
COVER = ("אח אחד", "הציל את הבן של לינקולן", "...ומה עשה האח השני?", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
COAT = (35, 38, 52); TRAIN = (70, 30, 28); DARK = (30, 24, 22); GREEN = (60, 160, 80)


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def top_hat(d, x, y, s=1.0, col=(20, 20, 24)):
    """Tall stovepipe hat, x,y = brim center."""
    d.rounded_rectangle((x - 70 * s, y - 12 * s, x + 70 * s, y + 10 * s), radius=int(8 * s), fill=col)
    d.rectangle((x - 46 * s, y - 150 * s, x + 46 * s, y - 8 * s), fill=col)
    d.rectangle((x - 46 * s, y - 40 * s, x + 46 * s, y - 22 * s), fill=(90, 90, 95))


def train(d, x0, y, t=0.0):
    """Row of old train cars starting at x0, floor at y."""
    for i in range(-1, 4):
        cx = x0 + i * 520
        d.rounded_rectangle((cx, y - 380, cx + 500, y), radius=24, fill=TRAIN, outline=(30, 12, 10), width=6)
        d.rectangle((cx - 10, y - 400, cx + 510, y - 370), fill=(45, 20, 18))
        for wx in range(4):
            d.rectangle((cx + 40 + wx * 115, y - 320, cx + 120 + wx * 115, y - 220), fill=(240, 200, 120))
        for wx in (90, 410):
            d.ellipse((cx + wx - 50, y - 30, cx + wx + 50, y + 70), fill=(25, 25, 28))
            a = t * 9
            d.line((cx + wx, y + 20, cx + wx + 40 * math.cos(a), y + 20 + 40 * math.sin(a)), fill=(120, 120, 120), width=6)


def station_bg():
    im = vgrad((14, 18, 34), (34, 30, 40)); d = ImageDraw.Draw(im)
    for lx in (200, 880):  # gas lamps
        d.rectangle((lx - 8, 420, lx + 8, 820), fill=(40, 40, 45))
        d.ellipse((lx - 40, 380, lx + 40, 450), fill=(255, 215, 130))
    d.rectangle((0, 1180, W, 1290), fill=(85, 78, 70))  # platform
    d.line((0, 1180, W, 1180), fill=(200, 180, 90), width=8)
    return im


def robert(d, x, y, s=1.0, t=0.0, face="wow", arms="up"):
    person(d, x, y, s, t, body=COAT, hair="dark", arms=arms, face=face, tie=(200, 40, 50))


def edwin(d, x, y, s=1.0, t=0.0, arms="down", face="smile", stache=False, body=COAT):
    person(d, x, y, s, t, body=body, hair="dark", arms=arms, face=face)
    hx, hy = x, y - 205 * s
    if stache:
        d.ellipse((hx - 22 * s, hy + 8 * s, hx + 22 * s, hy + 20 * s), fill=(45, 32, 26))


def make_cover(t=0.0):
    im = station_bg(); d = ImageDraw.Draw(im)
    train(d, -300, 1180, t)
    d.rectangle((0, 1180, W, 1290), fill=(85, 78, 70)); d.line((0, 1180, W, 1180), fill=(200, 180, 90), width=8)
    robert(d, 560, 1360, 1.6, t)
    d.rectangle((0, 1290, W, H), fill=(10, 10, 14))
    top_hat(d, 820, 1120, 1.1)
    return cover(lift(cinematic(im, light=(560, 1150))), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:
        im = station_bg(); d = ImageDraw.Draw(im)
        train(d, -300 + lt * 120, 1180, t)  # train starts moving
        d.rectangle((0, 1180, 620, 1290), fill=(85, 78, 70)); d.line((0, 1180, 620, 1180), fill=(200, 180, 90), width=8)
        d.rectangle((620, 1180, W, 1290), fill=(10, 10, 14))  # the gap
        tag(d, "ג'רזי סיטי, ארה\"ב", 330)
        grab = 0.45
        if p < grab:  # Robert slips down into the gap
            q = ease(p / grab)
            robert(d, 760, 1150 + q * 160, 1.5, t, face="wow", arms="up")
        else:  # a hand pulls him up by the collar
            q = ease(min(1, (p - grab) / 0.3))
            ry = 1310 - q * 160
            robert(d, 760, ry, 1.5, t, face="wow" if q < 1 else "smile", arms="up")
            edwin(d, 470, 1180, 1.7, t, arms="point", face="wow")
            d.text((560, 700), "תפוס!", font=F(110), fill=GOLD, anchor="mm", direction="rtl", stroke_width=7, stroke_fill=NAVY)
            im = lift(cinematic(im, light=(620, 1000)))
            return punch(im, 1.0 + 0.1 * ease(min(1, (p - grab) * 4)), 620, 900, shake=12 * max(0, 1 - (p - grab) * 6), t=t)
        return lift(cinematic(im, light=(620, 1000)))
    if k == 3:
        im = vgrad((40, 8, 12), (20, 6, 8)); d = ImageDraw.Draw(im)
        for i in range(9):  # curtains
            x = i * 60
            d.rectangle((x, 150, x + 50, 1290), fill=(150, 20, 30) if i % 2 else (120, 14, 24))
            d.rectangle((W - x - 50, 150, W - x, 1290), fill=(150, 20, 30) if i % 2 else (120, 14, 24))
        d.rectangle((0, 1180, W, 1290), fill=(90, 60, 35))  # stage
        q = ease(min(1, p * 2))
        d.polygon([(540, 150), (540 - 330 * q, 1180), (540 + 330 * q, 1180)], fill=(255, 230, 170))  # spotlight
        edwin(d, 540, 1180, 2.2, t, arms="up" if p > 0.4 else "down", face="smile", body=(30, 30, 40))
        tag(d, "אדווין בות' · כוכב התיאטרון", 330)
        if p > 0.4:
            for i, (x, y) in enumerate(((220, 650), (860, 600), (300, 950), (800, 920))):
                r = 26 + 6 * math.sin(t * 6 + i)
                pts = [(x + (r + 14) * (1 if j % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + j * math.pi / 5), y + (r + 14) * (1 if j % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + j * math.pi / 5)) for j in range(10)]
                d.polygon(pts, fill=GOLD)
            d.text((540, 520), "בראבו!", font=F(110), fill=GOLD, anchor="mm", direction="rtl", stroke_width=7, stroke_fill=NAVY)
        return lift(cinematic(im, light=(540, 900)), 1.25)
    if k in (4, 5):
        im = vgrad((18, 20, 32), (38, 30, 36)); d = ImageDraw.Draw(im)
        fr = [(780, "אדווין", False), (300, "ג'ון וילקס", True)]
        for x, name, st in fr:  # two portraits
            d.rectangle((x - 200, 520, x + 200, 1050), fill=(60, 45, 30), outline=GOLD, width=12)
            d.rectangle((x - 180, 540, x + 180, 1030), fill=(70, 70, 80))
            edwin(d, x, 1180, 2.0, t, face="smile" if not st else "sad", stache=st)
            d.rectangle((x - 200, 1050, x + 200, 1290), fill=(18, 20, 32))
            d.text((x, 1110), name, font=F(64), fill=WHITE, anchor="mm", direction="rtl")
        if k == 4:
            q = ease(min(1, p * 2.2))
            if p > 0.35:
                d.text((540, 380), "אחים!", font=F(150), fill=RED, anchor="mm", direction="rtl", stroke_width=8, stroke_fill=WHITE)
                d.line((500, 700, 580, 700), fill=GOLD, width=10)
            hy = 1250 - 0 * q
            d.ellipse((540 - 95, hy - 230, 540 + 95, hy - 30), fill=(200, 190, 170))
            top_hat(d, 540, hy - 70, 0.75)
            d.text((540, hy - 10), "הנשיא לינקולן", font=F(40), fill=GOLD, anchor="mm", direction="rtl")
            im = lift(cinematic(im, light=(540, 800)))
            if p > 0.35:
                return punch(im, 1.0 + 0.12 * ease(min(1, (p - 0.35) * 3)), 540, 760, shake=12 * max(0, 1 - (p - 0.35) * 6), t=t)
            return punch(im, 1.0 + 0.03 * q, 540, 800, t=t)
        # k == 5: verdict badges + share
        s = ease(min(1, p * 2.5))
        for x, txt, col in ((780, "הציל את הבן", GREEN), (300, "פגע באבא", RED)):
            w = 340 * s
            d.rounded_rectangle((x - w / 2, 410, x + w / 2, 490), radius=40, fill=col)
            if s > 0.6: d.text((x, 450), txt, font=F(54), fill=WHITE, anchor="mm", direction="rtl")
        if p > 0.45:
            d.text((540, 300), "שלחו לחבר 📩".replace(" 📩", ""), font=F(90), fill=GOLD, anchor="mm", direction="rtl", stroke_width=6, stroke_fill=NAVY)
        im = lift(cinematic(im, light=(540, 800)))
        return punch(im, 1.0 + 0.05 * ease(p), 540, 760, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 3), (2, 5), (3, 1), (3, 5), (4, 1), (4, 5), (5, 1), (5, 5)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 6.5, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f025.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "025.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
