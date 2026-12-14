"""Video 027 (short) – ויולט ג'סופ: שרדה את אולימפיק (1911), טיטאניק (1912) ובריטניק (1916)."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "שרדה את הטיטאניק... וזה כלום",
    2: "ספינת מלחמה בריטית נכנסה בה",
    3: "ניצלה עם תינוק בידיים",
    4: "מוקש גרמני – והיא שרדה שוב",
    5: "הייתם עולים איתה לספינה?",
}
COVER = ("3 ספינות", "אישה אחת עלתה על כולן", "הטיטאניק? רק השנייה", "קפסולה מהירה")
F = lambda n: ImageFont.truetype(FB, n)
UNI = (28, 34, 60); RED = (215, 45, 45); GREEN = (60, 160, 80)


def tag(d, text, y=330):
    f = F(60); w = d.textlength(text, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, y - 48, W / 2 + w / 2, y + 48), radius=48, fill=GOLD)
    d.text((W / 2, y), text, font=f, fill=NAVY, anchor="mm", direction="rtl")


def lift(im, g=1.35):
    return im.point(lambda v: min(255, int(v * g + 8)))


def big(d, text, x, y, size=120, col=GOLD):
    d.text((x, y), text, font=F(size), fill=col, anchor="mm", direction="rtl", stroke_width=7, stroke_fill=NAVY)


def liner(d, x, y, s=1.0, t=0.0, hospital=False, tilt=0.0):
    """Olympic-class liner, bow to the right. x = center, y = waterline."""
    bob = math.sin(t * 1.8 + x * 0.01) * 5 * s
    y = y + bob
    hull = (238, 238, 236) if hospital else (22, 22, 26)
    L = 420 * s
    def P(px, py):  # slight tilt around center
        return (x + px, y + py + px * tilt)
    d.polygon([P(-L, -95 * s), P(L + 40 * s, -110 * s), P(L - 30 * s, 0), P(-L + 30 * s, 0)], fill=hull)
    if hospital:
        d.polygon([P(-L + 10 * s, -50 * s), P(L + 10 * s, -60 * s), P(L, -40 * s), P(-L + 15 * s, -32 * s)], fill=(40, 150, 70))
        for cx in (-200, 0, 200):
            cxs = cx * s
            d.rectangle((P(cxs - 10 * s, -90 * s)[0], P(cxs, -90 * s)[1], P(cxs + 10 * s, -60 * s)[0], P(cxs, -60 * s)[1]), fill=RED)
            d.rectangle((P(cxs - 25 * s, -80 * s)[0], P(cxs, -80 * s)[1], P(cxs + 25 * s, -70 * s)[0], P(cxs, -70 * s)[1]), fill=RED)
    else:
        d.polygon([P(-L + 10 * s, -95 * s), P(L + 35 * s, -110 * s), P(L + 30 * s, -95 * s), P(-L + 10 * s, -82 * s)], fill=(250, 250, 248))
        for i in range(16):  # portholes
            px = -L + 60 * s + i * 50 * s
            cx, cy = P(px, -55 * s)
            d.ellipse((cx - 6 * s, cy - 6 * s, cx + 6 * s, cy + 6 * s), fill=(255, 220, 140))
    sup = (250, 250, 248)
    a, b = P(-L + 70 * s, -150 * s), P(L - 60 * s, -95 * s)
    d.rectangle((a[0], a[1], b[0], b[1] - 4 * s), fill=sup)
    for i in range(4):  # funnels
        fx = -260 * s + i * 160 * s
        fx0, fy0 = P(fx - 26 * s, -280 * s)
        fx1, fy1 = P(fx + 26 * s, -150 * s)
        col = (215, 170, 90) if not hospital else (215, 170, 90)
        d.polygon([(fx0 - 6 * s, fy0), (fx1 - 6 * s, fy0), (fx1, fy1), (fx0, fy1)], fill=col)
        d.polygon([(fx0 - 6 * s, fy0), (fx1 - 6 * s, fy0), (fx1 - 4 * s, fy0 + 30 * s), (fx0 - 4 * s, fy0 + 30 * s)], fill=(20, 20, 22))
        for k in range(3):  # smoke puffs
            ph = (t * 0.6 + k / 3 + i * 0.13) % 1
            r = (14 + 30 * ph) * s
            sx, sy = fx0 - 40 * s * ph, fy0 - 20 * s - 110 * s * ph
            d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(110, 110, 120))


def cruiser(d, x, y, s=1.0):
    """Grey warship, bow (ram) to the right."""
    d.polygon([(x - 300 * s, y - 70 * s), (x + 260 * s, y - 70 * s), (x + 330 * s, y + 5 * s), (x - 270 * s, y)], fill=(95, 100, 108))
    d.rectangle((x - 180 * s, y - 120 * s, x + 120 * s, y - 70 * s), fill=(120, 125, 132))
    for fx in (-90, 10):
        d.rectangle((x + fx * s, y - 200 * s, x + (fx + 36) * s, y - 120 * s), fill=(70, 72, 78))
    d.line((x + 150 * s, y - 70 * s, x + 150 * s, y - 260 * s), fill=(60, 60, 64), width=int(8 * s))
    flag(d, x + 150 * s, y - 260 * s, "uk", 0.5 * s)


def violet(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    person(d, x, y, s, t, body=UNI, hair="dark", arms=arms, face=face)
    hx, hy = x, y - 205 * s  # white stewardess cap + apron
    d.rounded_rectangle((hx - 30 * s, hy - 52 * s, hx + 30 * s, hy - 30 * s), radius=int(8 * s), fill=WHITE)
    d.rounded_rectangle((x - 24 * s, y - 140 * s, x + 24 * s, y - 70 * s), radius=int(8 * s), fill=(240, 240, 240))
    d.chord((hx - 40 * s, hy - 20 * s, hx - 20 * s, hy + 40 * s), 90, 270, fill=(60, 45, 35))
    d.chord((hx + 20 * s, hy - 20 * s, hx + 40 * s, hy + 40 * s), 270, 90, fill=(60, 45, 35))


def baby(d, x, y, s=1.0):
    d.ellipse((x - 44 * s, y - 26 * s, x + 44 * s, y + 26 * s), fill=(250, 170, 190))
    d.ellipse((x + 12 * s, y - 20 * s, x + 44 * s, y + 12 * s), fill=SKIN)


def boat(d, x, y, s=1.0):
    d.polygon([(x - 170 * s, y - 50 * s), (x + 170 * s, y - 50 * s), (x + 130 * s, y + 10 * s), (x - 130 * s, y + 10 * s)], fill=(230, 225, 210))
    d.line((x - 165 * s, y - 50 * s, x + 165 * s, y - 50 * s), fill=(140, 90, 50), width=int(10 * s))


def mine(d, x, y, s=1.0):
    for i in range(8):
        a = i * math.pi / 4
        d.line((x, y, x + math.cos(a) * 70 * s, y + math.sin(a) * 70 * s), fill=(40, 40, 44), width=int(10 * s))
    d.ellipse((x - 50 * s, y - 50 * s, x + 50 * s, y + 50 * s), fill=(50, 50, 56))


def stars(d, t):
    for i in range(40):
        x = (i * 263) % W; y = 120 + (i * 151) % 700
        r = 2 + (i % 3) + math.sin(t * 3 + i) * 0.8
        d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 230, 210))


def make_cover(t=0.0):
    im = sea_bg(t, night=True); d = ImageDraw.Draw(im)
    stars(d, t)
    liner(d, 540, 1200, 0.95, t)
    violet(d, 880, 1380, 1.0, t, face="wow")
    return cover(lift(cinematic(im, light=(560, 1100))), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 2:  # Olympic + HMS Hawke
        im = sea_bg(t, night=False); d = ImageDraw.Draw(im)
        hit = 0.5
        liner(d, 620, 1080, 0.95, t)
        cx = -420 + 560 * ease(min(1, p / hit))
        cruiser(d, cx, 1180, 0.85)
        tag(d, "1911 · אולימפיק", 330)
        violet(d, 860, 1290, 1.05, t, arms="up" if p > hit else "down", face="wow" if p > hit else "smile")
        if p > hit:
            big(d, "בום!", 380, 700, 150, RED)
            im = lift(cinematic(im, light=(420, 1000)), 1.25)
            return punch(im, 1.0 + 0.12 * ease(min(1, (p - hit) * 4)), 420, 950, shake=14 * max(0, 1 - (p - hit) * 6), t=t)
        return lift(cinematic(im, light=(540, 1000)), 1.25)
    if k == 3:  # Titanic, lifeboat 16 with a baby
        im = sea_bg(t, night=True); d = ImageDraw.Draw(im)
        stars(d, t)
        liner(d, 760 + 40 * p, 1000, 0.6, t, tilt=0.06 * p)
        tag(d, "1912 · טיטאניק", 330)
        bx = 420 - 120 * ease(p)
        boat(d, bx, 1200, 1.2)
        violet(d, bx, 1150, 1.3, t, arms="hold", face="smile" if p > 0.5 else "wow")
        baby(d, bx, 985, 1.1)
        d.rectangle((0, 1190, W, 1290), fill=(18, 38, 70))
        boat(d, bx, 1200, 1.2)
        if p > 0.55:
            big(d, "ניצלה!", 540, 620, 130, GOLD)
        return lift(cinematic(im, light=(bx + 60, 1050)), 1.3)
    if k == 4:  # Britannic + mine
        im = sea_bg(t, night=False); d = ImageDraw.Draw(im)
        hit = 0.35
        tag(d, "1916 · בריטניק", 330)
        liner(d, 560, 1080, 0.95, t, hospital=True)
        if p < hit:
            mine(d, 560 + 300 * (1 - p / hit), 1160, 0.9)
            return lift(cinematic(im, light=(560, 1000)), 1.2)
        q = (p - hit) / (1 - hit)
        r = ease(min(1, q * 2.5))  # spray of water drops
        for j in range(26):
            a = math.pi + (j / 25) * math.pi
            rr = (80 + 240 * r) * (0.6 + 0.4 * ((j * 7) % 5) / 4)
            px, py = 560 + math.cos(a) * rr * 0.9, 1110 + math.sin(a) * rr * 1.1
            sz = 26 - 10 * r
            d.ellipse((px - sz, py - sz, px + sz, py + sz), fill=(190, 225, 250))
        if q < 0.25:
            fr = 120 * (1 - q * 4)
            d.ellipse((560 - fr, 1100 - fr, 560 + fr, 1100 + fr), fill=(255, 230, 150))
        if q > 0.35:  # Violet pops up safe
            u = ease(min(1, (q - 0.35) * 3))
            boat(d, 300, 1260, 1.0)
            violet(d, 300, 1240 - 20 * u, 1.15, t, arms="up", face="smile")
            big(d, "שוב שרדה!", 540, 620, 130, GOLD)
        im = lift(cinematic(im, light=(540, 1000)), 1.2)
        return punch(im, 1.0 + 0.14 * ease(min(1, q * 3)), 540, 950, shake=16 * max(0, 1 - q * 5), t=t)
    # k == 5: three ships, three checks, nickname
    im = vgrad((14, 20, 44), (34, 40, 70)); d = ImageDraw.Draw(im)
    big(d, "מיס בלתי טביעה", 540, 420, 100, GOLD)
    names = [(820, "אולימפיק", False), (540, "טיטאניק", False), (260, "בריטניק", True)]
    for i, (x, nm, hosp) in enumerate(names):
        s = ease(min(1, max(0, p * 3 - i * 0.5)))
        if s <= 0: continue
        liner(d, x, 820, 0.3 * s, t, hospital=hosp)
        d.text((x, 880), nm, font=F(50), fill=WHITE, anchor="mm", direction="rtl")
        d.ellipse((x - 45, 930, x + 45, 1020), fill=GREEN)
        d.line((x - 22, 975, x - 5, 995, x + 25, 950), fill=WHITE, width=12)
    violet(d, 540, 1330, 1.0, t, arms="up", face="smile")
    if p > 0.5:
        big(d, "כן או לא?", 540, 600, 96, WHITE)
    im = lift(cinematic(im, light=(540, 900)), 1.3)
    return punch(im, 1.0 + 0.05 * ease(p), 540, 800, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 1), (2, 1), (2, 5), (3, 2), (3, 6), (4, 1), (4, 4), (4, 7), (5, 1), (5, 5)]
        o = Image.new("RGB", (270 * len(shots), 480))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 8.0, 3.0 + lt)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=74)
            o.paste(im.resize((270, 480)), (i * 270, 0))
        o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f027.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "027.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
