"""Video 007 – המרתון האולימפי של 1904 (סנט לואיס): cover -> animated story -> closing card."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "1904: 32 רצים, 40 קילומטר",
    3: "חום, אבק... יותר מחצי פורשים",
    4: "פרד לורץ עולה... למכונית!",
    5: "18 ק\"מ באוטו – ואז תקלה",
    6: "בת הנשיא מביאה לו את הזר",
    7: "\"זאת הייתה רק בדיחה!\"",
    8: "ביצים, משקה חריף... ורעל עכברים!",
    9: "תפוחים רקובים, שנ\"צ... ומקום רביעי!",
}
USA_SHIRT = (235, 235, 240); LORZ = (200, 60, 60); HICKS = (60, 90, 170); CUBA = (240, 240, 240)
COVER = ("1904", "המרתון האולימפי הכי מטורף", "המנצח הגיע... באוטו!", "שיאים מטורפים")
ROAD_Y = 1150


def road_bg(t, speed=300.0):
    im = vgrad((150, 200, 235), (240, 225, 190)); d = ImageDraw.Draw(im)
    d.ellipse((800, 140, 980, 320), fill=(255, 225, 120))
    for i in range(12):  # sun rays
        a = i * math.pi / 6 + t * 0.4
        d.line((890 + math.cos(a) * 115, 230 + math.sin(a) * 115, 890 + math.cos(a) * 160, 230 + math.sin(a) * 160), fill=(255, 210, 100), width=8)
    d.rectangle((0, 900, W, H), fill=(170, 160, 95))
    for i in range(6):  # fields / trees scrolling
        x = (i * 260 - t * speed * 0.3) % (W + 260) - 130
        d.rectangle((x - 10, 820, x + 10, 900), fill=(100, 75, 50)); d.ellipse((x - 70, 720, x + 70, 850), fill=(110, 150, 70))
    d.rectangle((0, 960, W, 1260), fill=(205, 180, 130))  # dirt road
    for i in range(8):
        x = (i * 180 - t * speed) % (W + 180) - 90
        d.ellipse((x - 30, 1100, x + 30, 1112), fill=(185, 160, 115))
    d.rectangle((0, 1260, W, H), fill=(150, 140, 85))
    return im


def runner(d, x, y, s=1.0, t=0.0, body=USA_SHIRT, num=None, face="smile", run=True, hair="dark", tired=0.0, flip=False):
    """Running cartoon man, x,y = feet center. tired 0..1 slows legs and bends him."""
    sp = 10 * (1 - 0.6 * tired); ph = math.sin(t * sp) if run else 0
    lean = 14 * s * (tired if not flip else -tired)
    for sg in (1, -1):  # legs
        kx = x + sg * ph * 32 * s; d.line((x, y - 75 * s, kx, y - 35 * s), fill=SKIN, width=int(16 * s))
        fx = x + sg * ph * 48 * s; d.line((kx, y - 35 * s, fx, y), fill=SKIN, width=int(16 * s))
        d.ellipse((fx - 16 * s, y - 8 * s, fx + 18 * s, y + 6 * s), fill=(60, 45, 35))
    d.rounded_rectangle((x - 30 * s, y - 100 * s, x + 30 * s, y - 70 * s), radius=int(8 * s), fill=(40, 40, 60))  # shorts
    bx = x + lean
    d.rounded_rectangle((bx - 34 * s, y - 175 * s, bx + 34 * s, y - 92 * s), radius=int(16 * s), fill=body)
    if num is not None:
        d.rectangle((bx - 22 * s, y - 158 * s, bx + 22 * s, y - 118 * s), fill=WHITE, outline=INK, width=max(1, int(2 * s)))
        d.text((bx, y - 138 * s), str(num), font=ImageFont.truetype(FB, int(28 * s)), fill=INK, anchor="mm")
    for sg in (1, -1):  # arms
        ax = bx - sg * ph * 40 * s
        d.line((bx + sg * 30 * s, y - 160 * s, ax + sg * 30 * s, y - 115 * s), fill=SKIN, width=int(13 * s))
    hx = bx + lean * 0.6; hy = y - 212 * s
    d.ellipse((hx - 32 * s, hy - 32 * s, hx + 32 * s, hy + 32 * s), fill=SKIN)
    if hair == "dark": d.chord((hx - 34 * s, hy - 38 * s, hx + 34 * s, hy + 8 * s), 180, 360, fill=(60, 45, 35))
    if face == "sleep":
        for sx in (-1, 1): d.line((hx + sx * 16 * s, hy, hx + sx * 6 * s, hy), fill=INK, width=max(2, int(4 * s)))
    else:
        for sx in (-1, 1): d.ellipse((hx + sx * 12 * s - 5 * s, hy - 5 * s, hx + sx * 12 * s + 5 * s, hy + 5 * s), fill=INK)
    if face == "smile": d.arc((hx - 13 * s, hy + 6 * s, hx + 13 * s, hy + 22 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    elif face == "wow": d.ellipse((hx - 7 * s, hy + 12 * s, hx + 7 * s, hy + 26 * s), fill=INK)
    elif face in ("sad", "tired"):
        d.arc((hx - 12 * s, hy + 16 * s, hx + 12 * s, hy + 30 * s), 200, 340, fill=INK, width=max(2, int(3 * s)))
    if face == "tired":
        d.ellipse((hx + 30 * s, hy - 20 * s, hx + 42 * s, hy - 2 * s), fill=(120, 190, 240))  # sweat drop


def car(d, x, y, s=1.0, t=0.0, driver=True, passenger=None, broken=False):
    """1904 automobile, x,y = ground under middle."""
    bob = 0 if broken else math.sin(t * 18) * 3 * s
    for wx in (x - 140 * s, x + 140 * s):  # spoked wheels
        r = 62 * s; d.ellipse((wx - r, y - 2 * r, wx + r, y), outline=(40, 40, 40), width=int(12 * s))
        a0 = 0 if broken else t * 12
        for k in range(6):
            a = a0 + k * math.pi / 3
            d.line((wx, y - r, wx + math.cos(a) * r * 0.85, y - r + math.sin(a) * r * 0.85), fill=(80, 70, 60), width=max(2, int(5 * s)))
    by = y - 110 * s + bob
    d.rounded_rectangle((x - 210 * s, by - 70 * s, x + 200 * s, by + 10 * s), radius=int(18 * s), fill=(150, 30, 35), outline=(80, 15, 20), width=int(5 * s))
    d.rectangle((x + 120 * s, by - 115 * s, x + 200 * s, by - 60 * s), fill=(60, 60, 65))  # engine hood
    d.ellipse((x + 190 * s, by - 60 * s, x + 225 * s, by - 25 * s), fill=(255, 235, 150), outline=INK)  # lamp
    d.rectangle((x - 200 * s, by - 150 * s, x - 70 * s, by - 70 * s), fill=(90, 50, 30))  # back seat
    if driver:
        px = x + 50 * s
        d.rounded_rectangle((px - 30 * s, by - 150 * s, px + 30 * s, by - 70 * s), radius=int(14 * s), fill=(60, 60, 70))
        d.ellipse((px - 28 * s, by - 205 * s, px + 28 * s, by - 150 * s), fill=SKIN)
        d.rectangle((px - 32 * s, by - 222 * s, px + 32 * s, by - 196 * s), fill=(40, 40, 50)); d.rectangle((px - 44 * s, by - 200 * s, px + 44 * s, by - 192 * s), fill=(40, 40, 50))
        d.ellipse((px + 50 * s, by - 150 * s, px + 90 * s, by - 110 * s), outline=INK, width=int(6 * s))  # steering wheel
    if passenger is not None:
        px = x - 135 * s
        d.rounded_rectangle((px - 32 * s, by - 160 * s, px + 32 * s, by - 80 * s), radius=int(14 * s), fill=passenger)
        d.rectangle((px - 18 * s, by - 148 * s, px + 18 * s, by - 116 * s), fill=WHITE); d.text((px, by - 132 * s), "31", font=ImageFont.truetype(FB, int(24 * s)), fill=INK, anchor="mm")
        d.ellipse((px - 30 * s, by - 220 * s, px + 30 * s, by - 160 * s), fill=SKIN)
        d.chord((px - 32 * s, by - 226 * s, px + 32 * s, by - 180 * s), 180, 360, fill=(60, 45, 35))
        for sx in (-1, 1): d.ellipse((px + sx * 11 * s - 5 * s, by - 195 * s, px + sx * 11 * s + 5 * s, by - 185 * s), fill=INK)
        d.arc((px - 13 * s, by - 186 * s, px + 13 * s, by - 170 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
        wv = math.sin(t * 8) * 20 * s
        d.line((px + 30 * s, by - 150 * s, px + 60 * s + wv, by - 230 * s), fill=SKIN, width=int(13 * s))  # waving
    if broken:
        for k in range(5):
            ph = (t * 0.9 + k * 0.23) % 1; cx = x + 160 * s + math.sin(t * 2 + k) * 20 * s; cy = by - 130 * s - ph * 260 * s; r = (25 + ph * 50) * s
            g = int(90 + 100 * ph); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(g, g, g))


def dust(d, x, y, t, n=6, s=1.0):
    for k in range(n):
        ph = (t * 1.3 + k / n) % 1
        cx = x - ph * 260 * s; cy = y - 30 * s - ph * 90 * s + math.sin(k * 2.1) * 20 * s; r = (30 + ph * 70) * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(215, 195, 150))


def stadium_bg(t, cheer=1.0):
    im = vgrad((150, 200, 235), (210, 230, 245)); d = ImageDraw.Draw(im)
    d.polygon([(0, 420), (W, 420), (W, 900), (0, 900)], fill=(120, 105, 90))
    rnd = np.random.RandomState(3)
    cols = [(220, 60, 60), (60, 90, 170), (240, 200, 80), (240, 240, 240), (70, 140, 90), (150, 80, 150)]
    for r in range(7):
        for c in range(22):
            x = 30 + c * 48 + (r % 2) * 22; y = 460 + r * 62
            jump = abs(math.sin(t * 9 + c * 0.7 + r)) * 12 * cheer
            d.ellipse((x - 14, y - 34 - jump, x + 14, y - 6 - jump), fill=SKIN)
            d.rectangle((x - 16, y - 8 - jump, x + 16, y + 22 - jump), fill=cols[rnd.randint(len(cols))])
    d.rectangle((0, 900, W, 940), fill=(240, 240, 240))
    d.rectangle((0, 940, W, 1260), fill=(190, 95, 70))  # track
    for i in range(4): d.line((0, 1000 + i * 70, W, 1000 + i * 70), fill=(240, 230, 220), width=4)
    d.rectangle((0, 1260, W, H), fill=(100, 160, 80))
    return im


def wreath(d, x, y, s=1.0):
    for k in range(16):
        a = k * math.pi * 2 / 16
        lx, ly = x + math.cos(a) * 60 * s, y + math.sin(a) * 40 * s
        d.ellipse((lx - 18 * s, ly - 10 * s, lx + 18 * s, ly + 10 * s), fill=(70, 140, 60), outline=(40, 90, 40))


def lady(d, x, y, s=1.0, t=0.0, hold_wreath=True):
    d.polygon([(x - 70 * s, y), (x + 70 * s, y), (x + 30 * s, y - 170 * s), (x - 30 * s, y - 170 * s)], fill=(235, 235, 245), outline=(150, 150, 170))
    d.rounded_rectangle((x - 30 * s, y - 230 * s, x + 30 * s, y - 160 * s), radius=int(12 * s), fill=(235, 235, 245))
    d.ellipse((x - 30 * s, y - 290 * s, x + 30 * s, y - 230 * s), fill=SKIN)
    d.chord((x - 34 * s, y - 300 * s, x + 34 * s, y - 250 * s), 180, 360, fill=(90, 60, 40))
    d.ellipse((x - 70 * s, y - 330 * s, x + 70 * s, y - 285 * s), fill=(60, 60, 90))  # big hat
    for sx in (-1, 1): d.ellipse((x + sx * 11 * s - 4 * s, y - 266 * s, x + sx * 11 * s + 4 * s, y - 258 * s), fill=INK)
    d.arc((x - 11 * s, y - 256 * s, x + 11 * s, y - 242 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))
    if hold_wreath:
        d.line((x - 25 * s, y - 210 * s, x - 90 * s, y - 230 * s), fill=SKIN, width=int(12 * s))
        wreath(d, x - 120 * s, y - 240 * s, 0.8 * s)


def item_card(d, x, y, kind, label, s=1.0):
    d.rounded_rectangle((x - 140 * s, y - 150 * s, x + 140 * s, y + 150 * s), radius=int(30 * s), fill=(250, 245, 230), outline=INK, width=int(5 * s))
    if kind == "egg":
        d.ellipse((x - 50 * s, y - 110 * s, x + 50 * s, y + 20 * s), fill=WHITE, outline=(180, 170, 150), width=int(4 * s))
    elif kind == "bottle":
        d.rectangle((x - 18 * s, y - 120 * s, x + 18 * s, y - 70 * s), fill=(120, 70, 30))
        d.rounded_rectangle((x - 50 * s, y - 80 * s, x + 50 * s, y + 30 * s), radius=int(20 * s), fill=(150, 85, 35))
    else:  # poison: green bottle with a little mouse
        d.rectangle((x - 18 * s, y - 120 * s, x + 18 * s, y - 70 * s), fill=(40, 110, 50))
        d.rounded_rectangle((x - 55 * s, y - 80 * s, x + 55 * s, y + 30 * s), radius=int(20 * s), fill=(60, 160, 70))
        d.ellipse((x - 30 * s, y - 50 * s, x + 20 * s, y), fill=(170, 170, 180))
        d.ellipse((x + 10 * s, y - 60 * s, x + 30 * s, y - 40 * s), fill=(170, 170, 180))
        d.line((x - 30 * s, y - 25 * s, x - 55 * s, y - 40 * s), fill=(170, 170, 180), width=max(2, int(4 * s)))
        d.line((x - 45 * s, y - 60 * s, x + 35 * s, y + 10 * s), fill=(200, 30, 30), width=int(8 * s))
        d.line((x + 35 * s, y - 60 * s, x - 45 * s, y + 10 * s), fill=(200, 30, 30), width=int(8 * s))
    d.text((x, y + 95 * s), label, font=ImageFont.truetype(FB, int(44 * s)), fill=INK, anchor="mm", direction="rtl")


def apple_tree(d, x, y, s=1.0):
    d.rectangle((x - 25 * s, y - 260 * s, x + 25 * s, y), fill=(110, 75, 45))
    for dx, dy, r in ((0, -340, 150), (-120, -280, 110), (120, -280, 110), (0, -460, 110)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(80, 140, 60))
    for dx, dy in ((-80, -330), (60, -400), (110, -260), (-140, -250), (20, -300)):
        d.ellipse((x + (dx - 16) * s, y + (dy - 16) * s, x + (dx + 16) * s, y + (dy + 16) * s), fill=(150, 160, 60))


def make_cover(t=0.0):
    im = road_bg(t); d = ImageDraw.Draw(im)
    dust(d, 520, ROAD_Y - 10, t, 7, 1.2)
    for i, xx in enumerate((130, 300)):
        runner(d, xx, ROAD_Y + 60, 0.75, t + i * 0.4, body=USA_SHIRT, num=20 + i, face="tired", tired=0.8)
    car(d, 720, ROAD_Y + 40, 1.0, t, passenger=LORZ)
    sh = Image.new("RGB", (W, H), (150, 200, 235)); sh.paste(im.crop((0, 0, W, H - 300)), (0, 300))
    return cover(cinematic(sh, light=(650, 1330), warm=(255, 200, 120)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 10:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        mx, my = 380, 1330 + math.sin(t * 2) * 10
        d.polygon([(mx - 70, my - 90), (mx - 20, my - 250), (mx + 20, my - 250), (mx - 30, my - 90)], fill=(60, 90, 170))
        d.polygon([(mx + 70, my - 90), (mx + 20, my - 250), (mx - 20, my - 250), (mx + 30, my - 90)], fill=(200, 60, 60))
        d.ellipse((mx - 100, my - 100, mx + 100, my + 100), fill=GOLD, outline=(150, 110, 30), width=8)
        d.text((mx, my), "?", font=ImageFont.truetype(FB, 130), fill=NAVY, anchor="mm")
        if p > 0.2: bubble(d, 540, 635, "מי צריך לקבל את המדליה?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = stadium_bg(t, cheer=0.4); d = ImageDraw.Draw(im)
        d.rounded_rectangle((190, 250, 890, 380), radius=24, fill=NAVY, outline=GOLD, width=6)
        d.text((540, 315), "סנט לואיס 1904", font=ImageFont.truetype(FB, 72), fill=GOLD, anchor="mm", direction="rtl")
        go = p > 0.35
        for i in range(6):
            x = 140 + i * 160 + (ease((p - 0.35) / 0.65) * 500 if go else 0)
            runner(d, x, 1190 - (i % 2) * 40, 0.85, t + i * 0.3, body=[USA_SHIRT, HICKS, LORZ, CUBA, (240, 200, 80), (70, 140, 90)][i], num=[20, 7, 31, 3, 12, 15][i], run=go)
        if not go: bubble(d, 540, 560, "היכון... רוץ!", 0.9, col=WHITE)
        return im
    if k == 3:
        im = road_bg(t); d = ImageDraw.Draw(im)
        for i in range(3):
            runner(d, 200 + i * 230, ROAD_Y + 60, 0.8, t + i, body=[USA_SHIRT, (240, 200, 80), (70, 140, 90)][i], num=[5, 12, 15][i], face="tired", tired=0.7)
        cx = -300 + ease(p) * 1700
        dust(d, cx - 160, ROAD_Y - 20, t, 8, 1.3)
        car(d, cx, ROAD_Y + 20, 0.8, t)
        d.rounded_rectangle((560, 440, 1000, 620), radius=26, fill=(200, 40, 40), outline=WHITE, width=6)
        d.text((780, 495), "פרשו:", font=ImageFont.truetype(FB, 56), fill=WHITE, anchor="mm", direction="rtl")
        d.text((780, 570), str(int(18 * ease(p))), font=ImageFont.truetype(FB, 80), fill=WHITE, anchor="mm")
        bubble(d, 270, 560, "אוף, חם!", 0.85, col=(255, 230, 200))
        return im
    if k == 4:
        im = road_bg(t, speed=80); d = ImageDraw.Draw(im)
        if p < 0.6:
            runner(d, 820, ROAD_Y + 60, 1.1, t, body=LORZ, num=31, face="tired", tired=0.9)
            cx = -300 + ease(p / 0.6) * 720
            car(d, cx, ROAD_Y + 30, 0.95, t)
            if p > 0.3: bubble(d, max(300, cx + 50), 640, "רוצה טרמפ?", 0.85, col=WHITE)
        else:
            car(d, 540, ROAD_Y + 30, 0.95, t, passenger=LORZ)
            bubble(d, 420, 600, "יש!", 1.0, col=(255, 240, 170))
        return im
    if k == 5:
        broken = p > 0.6
        im = road_bg(t, speed=0 if broken else 600); d = ImageDraw.Draw(im)
        d.rounded_rectangle((120, 420, 560, 600), radius=26, fill=NAVY, outline=GOLD, width=6)
        km = 18 * ease(min(1, p / 0.6))
        d.text((340, 510), f"{km:.0f} ק\"מ", font=ImageFont.truetype(FB, 86), fill=GOLD, anchor="mm", direction="rtl")
        if not broken:
            dust(d, 330, ROAD_Y - 20, t, 8, 1.3)
            car(d, 620, ROAD_Y + 30, 1.0, t, passenger=LORZ)
        else:
            q = ease((p - 0.6) / 0.4)
            car(d, 500, ROAD_Y + 30, 1.0, t, passenger=None, broken=True)
            runner(d, 780 + q * 200, ROAD_Y + 70, 0.95, t, body=LORZ, num=31, face="smile")
            bubble(d, 420, 640, "פשש!", 0.9, col=(230, 230, 230))
        return im
    if k == 6:
        im = stadium_bg(t, cheer=1.0); d = ImageDraw.Draw(im)
        d.rectangle((300, 1000, 308, 1250), fill=WHITE); d.line((304, 1050, 304, 1050), fill=WHITE)
        rx = 1150 - ease(min(1, p / 0.5)) * 750
        runner(d, rx, 1220, 1.1, t, body=LORZ, num=31, face="smile", run=p < 0.5)
        if p > 0.4:
            q = ease((p - 0.4) / 0.6)
            lady(d, 80 + q * 120, 1250, 1.0, t)
        if p > 0.2: bubble(d, 760, 330, "הידד!!!", 1.0, col=(255, 240, 170))
        return im
    if k == 7:
        im = stadium_bg(t, cheer=0.0); d = ImageDraw.Draw(im)
        runner(d, 420, 1220, 1.1, t, body=LORZ, num=31, face="wow", run=False)
        lady(d, 200, 1250, 1.0, t)
        bubble(d, 720, 330, "הוא נסע באוטו!!", 0.9, col=(255, 210, 200))
        if p > 0.35: bubble(d, 520, 760, "רק בדיחה!", 0.85, col=WHITE)
        if p > 0.6:
            f = ImageFont.truetype(FB, 140); st = Image.new("RGBA", (640, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((10, 10, 630, 230), radius=30, outline=(220, 30, 30), width=14)
            sd.text((320, 120), "נפסל", font=f, fill=(220, 30, 30), anchor="mm", direction="rtl")
            st = st.rotate(-12, expand=True); im.paste(st, (300, 930), st)
            return punch(im, 1.0 + 0.12 * ease((p - 0.6) * 5), 540, 900, shake=10 * max(0, 1 - (p - 0.6) * 6), t=t)
        return im
    if k == 8:
        im = road_bg(t, speed=40); d = ImageDraw.Draw(im)
        hx = 540
        person(d, hx - 130, ROAD_Y + 60, 0.95, t, body=(80, 80, 90), hair="dark", arms="hold")
        person(d, hx + 130, ROAD_Y + 60, 0.95, t, body=(80, 80, 90), hair="dark", arms="hold")
        runner(d, hx, ROAD_Y + 60, 1.0, t, body=HICKS, num=20, face="tired", tired=1.0)
        for i, (kind, lab) in enumerate((("egg", "ביצים"), ("bottle", "משקה חריף"), ("poison", "רעל עכברים"))):
            if p > 0.15 + i * 0.25:
                q = ease((p - 0.15 - i * 0.25) * 5)
                item_card(d, 200 + i * 340, 500, kind, lab, 0.15 + 0.7 * q)
        return im
    if k == 9:
        im = road_bg(t, speed=0 if p < 0.75 else 200); d = ImageDraw.Draw(im)
        apple_tree(d, 260, ROAD_Y - 120, 1.0)
        if p < 0.3:
            runner(d, 560, ROAD_Y + 60, 1.0, t, body=CUBA, num=3, face="smile", run=False)
            d.ellipse((620, ROAD_Y - 120, 660, ROAD_Y - 80), fill=(140, 110, 50))
            bubble(d, 600, 620, "יאמי!", 0.85, col=WHITE)
        elif p < 0.75:
            d.rounded_rectangle((420, ROAD_Y - 10, 780, ROAD_Y + 50), radius=28, fill=CUBA, outline=INK, width=3)
            d.ellipse((380, ROAD_Y - 30, 450, ROAD_Y + 40), fill=SKIN)
            f = ImageFont.truetype(FB, 70)
            for i in range(3): d.text((480 + i * 60, ROAD_Y - 120 - i * 60 - (t * 30 % 40)), "z", font=f, fill=NAVY)
        else:
            runner(d, 560 + ease((p - 0.75) * 4) * 200, ROAD_Y + 60, 1.0, t, body=CUBA, num=3, face="smile")
            d.ellipse((780, 380, 1000, 600), fill=GOLD, outline=(150, 110, 30), width=8)
            d.text((890, 470), "מקום", font=ImageFont.truetype(FB, 46), fill=NAVY, anchor="mm", direction="rtl")
            d.text((890, 540), "4", font=ImageFont.truetype(FB, 80), fill=NAVY, anchor="mm")
        flag_cuba(d, 120, 420)
        return im


def flag_cuba(d, x, y, s=1.0):
    w, h = 180 * s, 110 * s
    for i in range(5): d.rectangle((x, y + i * h / 5, x + w, y + (i + 1) * h / 5), fill=(30, 60, 160) if i % 2 == 0 else WHITE)
    d.polygon([(x, y), (x, y + h), (x + w * 0.45, y + h / 2)], fill=(210, 30, 40))
    d.text((x + w * 0.16, y + h / 2), "★", font=ImageFont.truetype(os.path.join(ROOT, "tools", "fonts", "LiberationSans-Bold.ttf"), int(36 * s)), fill=WHITE, anchor="mm")


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        tiles = []
        for k in range(1, 11):
            for lt in (1.0, 3.5):
                im = scene(k, lt, 6.0, lt + k)
                if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=66)
                tiles.append(im.resize((216, 384)))
        g = Image.new("RGB", (216 * 10, 384 * 2))
        for i, tl in enumerate(tiles): g.paste(tl, ((i // 2) * 216, (i % 2) * 384))
        g.save("/tmp/f007_grid.jpg", quality=85)
    else:
        total = render_video(D, 10, scene, SUBS, os.path.join(D, "..", "007.mp4"), ROOT, SUB_SIZE=66)
        print(f"{total:.1f}s")
