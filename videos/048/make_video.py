"""Video 048 (football, Doctor Roni, original soniox voice) – קרלוס קייזר, הכדורגלן שלא שיחק.
Facts (Wikipedia, FourFourTwo, Atlas Obscura, Verdict, Vice, Mirror): Carlos Henrique Raposo 'Kaiser', Brazil 1980s;
on the books of Botafogo, Flamengo, Fluminense, Vasco da Gama, Bangu, America; never played a regular game; faked
injuries (no MRI then); walked around with a 'mobile phone' faking calls/offers – at Botafogo a trainer found it was a
toy; at Bangu, sent to warm up with the team losing, by his own account he jumped into the stands to fight fans and was
sent off (red card while warming up); 2018 documentary 'Kaiser! The Greatest Footballer Never to Play Football'."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v021", os.path.join(ROOT, "videos", "021", "make_video.py"))
v021 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v021)
tag, big = v021.tag, v021.big

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "20 שנה בכדורגל – 0 משחקים",
    2: "ריו, שנות השמונים",
    3: "\"פציעה!\" – ושבועות על הספסל",
    4: "הטלפון? צעצוע",
    5: "בנגו: הפעם חייבים לשחק",
    6: "כרטיס אדום – בלי לגעת בכדור",
    7: "מחר: השער הכי מהיר במונדיאל",
}
COVER = ("0", "משחקים ב-20 שנה", "והוא עדיין כדורגלן", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
SHIRT = (250, 220, 40)   # yellow-green Brazilian vibe, no real logos
SHORTS = (30, 90, 200)


def _stadium_base(night=True):
    """Deep stadium: sky, floodlights with glow, tiered stands with crowd, perspective pitch with stripes."""
    im = vgrad((8, 14, 40), (30, 40, 90)) if night else vgrad((90, 150, 220), (190, 220, 245))
    d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(3)
    # stands (3 tiers, darker towards top)
    for k, (y0, y1, c) in enumerate(((380, 560, (40, 44, 60)), (560, 760, (55, 58, 78)), (760, 930, (70, 72, 92)))):
        d.polygon([(-50, y1), (W + 50, y1), (W + 50, y0), (-50, y0)], fill=c)
        for i in range(260):  # crowd dots
            x = rnd.randint(0, W); y = rnd.randint(y0 + 8, y1 - 8)
            col = [(240, 220, 60), (40, 110, 210), (230, 230, 235), (200, 60, 60), (30, 150, 80)][rnd.randint(0, 5)]
            col = tuple(int(v * (0.55 + 0.15 * k)) for v in col)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=col)
        d.rectangle((-50, y1 - 6, W + 50, y1), fill=(25, 25, 35))
    d.rectangle((0, 930, W, 960), fill=(30, 110, 200))  # advertising boards (blank)
    for i in range(8): d.rectangle((i * 140 + 10, 936, i * 140 + 120, 954), fill=(240, 240, 245))
    # pitch in perspective
    top, bot = 960, H
    for i in range(14):
        y0 = top + (bot - top) * (i / 14) ** 1.6; y1 = top + (bot - top) * ((i + 1) / 14) ** 1.6
        d.rectangle((0, y0, W, y1), fill=(40, 140, 60) if i % 2 else (52, 160, 72))
    lc = (235, 245, 235)
    d.line((0, 1060, W, 1060), fill=lc, width=4)
    d.polygon([(250, 1060), (830, 1060), (980, 1300), (100, 1300)], outline=lc)
    d.line((100, 1300, 980, 1300), fill=lc, width=5); d.line((250, 1060, 100, 1300), fill=lc, width=5); d.line((830, 1060, 980, 1300), fill=lc, width=5)
    # goal at the far end
    d.rectangle((420, 990, 660, 1062), outline=(250, 250, 250), width=7)
    for gx in range(430, 660, 18): d.line((gx, 994, gx, 1060), fill=(200, 200, 210), width=1)
    # floodlights
    for x in (110, 970):
        d.line((x, 400, x, 120), fill=(70, 70, 85), width=14)
        d.rectangle((x - 70, 80, x + 70, 140), fill=(230, 235, 245))
    im = im.convert("RGB")
    glow = Image.new("RGB", (W // 4, H // 4), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    for x in (110, 970): gd.ellipse((x / 4 - 60, 110 / 4 - 50, x / 4 + 60, 110 / 4 + 50), fill=(180, 190, 160))
    glow = glow.filter(ImageFilter.GaussianBlur(18)).resize((W, H))
    arr = np.clip(np.asarray(im, np.int16) + np.asarray(glow, np.int16) // 2, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


_BASE = {}
def stadium(night=True):
    if night not in _BASE: _BASE[night] = _stadium_base(night)
    return _BASE[night].copy()


def shadow(d, x, y, s=1.0):
    d.ellipse((x - 55 * s, y - 12 * s, x + 55 * s, y + 12 * s), fill=(20, 70, 30))


def kaiser(d, x, y, s=1.0, t=0.0, arms="down", face="smile", phone=False, limp=0.0):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=SHIRT, hair="dark", arms=arms, face=face, mustache=False)
    d.rectangle((x - 36 * s, y - 72 * s, x + 36 * s, y - 52 * s), fill=SHORTS)
    d.text((x, y - 120 * s), "10", font=F(int(38 * s)), fill=(30, 90, 200), anchor="mm")
    if phone:  # big 80s 'brick' phone at the ear
        hx, hy = x + 42 * s, y - 210 * s
        d.rounded_rectangle((hx - 14 * s, hy - 40 * s, hx + 14 * s, hy + 30 * s), radius=int(6 * s), fill=(40, 40, 45))
        d.line((hx + 8 * s, hy - 40 * s, hx + 8 * s, hy - 80 * s), fill=(40, 40, 45), width=max(2, int(6 * s)))


def player(d, x, y, s, t, col, face="smile", arms="down"):
    shadow(d, x, y, s); person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)


def ball(d, x, y, r=26):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 250), outline=(30, 30, 35), width=3)
    d.regular_polygon((x, y, r * 0.38), 5, fill=(30, 30, 35))


def card(d, x, y, s=1.0, col=(220, 30, 40), rot=0):
    d.rounded_rectangle((x - 55 * s, y - 80 * s, x + 55 * s, y + 80 * s), radius=int(10 * s), fill=col, outline=(255, 255, 255), width=4)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    kaiser(d, 540, 1450, 2.0, t, arms="up")
    return cover(cinematic(im, light=(540, 1100), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: the star who never played – counter stuck at 0
        im = stadium(); d = ImageDraw.Draw(im)
        kaiser(d, 380, 1330, 1.6, t, arms="up")
        big(d, 540, 300, "0", 260)
        tag(d, 540, 500, "משחקים ב-20 שנה", 60, fill=RED, tcol=WHITE)
        return punch(cinematic(im, light=(420, 1100)), 1 + 0.06 * ease(p), 420, 1100, t=t)
    if k == 2:  # Rio's big clubs sign him (shirts appear one by one)
        im = stadium(False); d = ImageDraw.Draw(im)
        cols = [((200, 30, 40), (20, 20, 20)), ((20, 20, 20), (240, 240, 240)), ((120, 20, 50), (40, 120, 60)), ((240, 240, 240), (20, 20, 20))]
        n = 1 + int(3 * ease(min(1, p * 1.3)))
        for i in range(n):
            x = 170 + i * 245; y = 680 + (i % 2) * 60
            a, b = cols[i]
            q = 1.6
            d.polygon([(x - 60 * q, y - 70 * q), (x + 60 * q, y - 70 * q), (x + 80 * q, y - 30 * q), (x + 50 * q, y - 20 * q), (x + 50 * q, y + 80 * q), (x - 50 * q, y + 80 * q), (x - 50 * q, y - 20 * q), (x - 80 * q, y - 30 * q)], fill=a, outline=(255, 255, 255))
            d.rectangle((x - 50 * q, y + 5 * q, x + 50 * q, y + 25 * q), fill=b)
        kaiser(d, 330, 1330, 1.5, t, arms="point")
        tag(d, 540, 300, "ריו, שנות ה-80", 66)
        return cinematic(im, light=(400, 900), warm=(255, 235, 200), strength=0.6)
    if k == 3:  # first training: grabs his leg – "injury!" – then sits on the bench
        im = stadium(False); d = ImageDraw.Draw(im)
        if p < 0.5:
            kaiser(d, 360, 1330, 1.5, t, arms="down", face="wow")
            d.ellipse((330, 1240, 390, 1290), outline=RED, width=8)
            if p > 0.2: bubble(d, 420, 820, "פציעה!", 1.0, col=WHITE)
        else:
            d.rounded_rectangle((120, 1180, 620, 1250), radius=20, fill=(60, 60, 70))   # bench
            kaiser(d, 300, 1260, 1.3, t, face="smile")
            days = int(1 + 40 * ease((p - 0.5) * 2))
            big(d, 540, 560, f"{days}", 180)
            tag(d, 540, 720, "ימים על הספסל", 56)
        tag(d, 540, 300, "בלי סורקים", 66, fill=RED, tcol=WHITE)
        return cinematic(im, light=(380, 1100), warm=(255, 235, 200), strength=0.6)
    if k == 4:  # the brick phone – a toy
        im = stadium(False); d = ImageDraw.Draw(im)
        kaiser(d, 340, 1330, 1.7, t, arms="down", phone=True)
        if p < 0.55:
            bubble(d, 470, 760, "הלו? אירופה?", 0.9, col=WHITE)
        else:
            tag(d, 540, 560, "צעצוע!", 110, fill=RED, tcol=WHITE)
        tag(d, 540, 300, "הצעות מאירופה", 62)
        im = cinematic(im, light=(380, 1000), warm=(255, 235, 200), strength=0.6)
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.55) * 3), 420, 900, shake=6 if 0.55 < p < 0.7 else 0, t=t)
    if k == 5:  # Bangu losing – sent to warm up
        im = stadium(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((320, 260, 760, 420), radius=24, fill=(15, 15, 22), outline=(255, 210, 60), width=6)
        d.text((540, 340), "0 : 2", font=F(110), fill=(255, 210, 60), anchor="mm")
        player(d, 640, 1290, 1.2, t, (60, 60, 70), arms="point")          # coach
        kaiser(d, 330 + math.sin(t * 7) * 10, 1330, 1.5, t, arms="up", face="wow")
        if p > 0.4: tag(d, 540, 520, "חייב לשחק", 70, fill=RED, tcol=WHITE)
        return cinematic(im, light=(420, 1100))
    if k == 6:  # red card – before touching the ball
        im = stadium(); d = ImageDraw.Draw(im)
        kaiser(d, 300 + p * 40, 1150 - ease(min(1, p * 2)) * 150, 1.3, t, arms="up", face="wow")   # heading to the stands
        player(d, 620, 1330, 1.3, t, (20, 20, 25), arms="up")             # referee
        if p > 0.45: card(d, 700, 1010, 1.1)
        ball(d, 160, 1500)
        if p > 0.45: tag(d, 540, 320, "כרטיס אדום", 84, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(560, 1050))
        return punch(im, 1 + 0.14 * ease(max(0, p - 0.45) * 3), 640, 1050, shake=8 if 0.45 < p < 0.6 else 0, t=t)
    if k == 7:  # 20 years, 0 goals, a documentary – tomorrow teaser
        im = stadium(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((180, 560, 900, 980), radius=26, fill=(15, 15, 22), outline=(255, 255, 255), width=6)
        d.polygon([(500, 690), (500, 850), (640, 770)], fill=(255, 255, 255))
        kaiser(d, 330, 1330, 1.4, t, arms="up")
        tag(d, 540, 320, "0 שערים, סרט תיעודי", 58)
        if p > 0.55: tag(d, 540, 470, "מחר: השער הכי מהיר במונדיאל", 46, fill=GOLD, tcol=NAVY)
        return cinematic(im, light=(540, 900))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 1), (2, 6), (3, 3), (3, 9), (4, 3), (4, 8), (5, 6), (6, 2), (6, 8), (7, 8)]
        starts = [0, 4, 17, 30, 39, 47, 57]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 10, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=60)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 67, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
        o.paste(make_cover().resize((216, 384)), (4 * 216, 384)); o.save("/tmp/f048.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "048.mp4"), ROOT, SUB_SIZE=60, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
