"""Video 023 (long, default soniox voice, 019 style) – נחשון וקסמן, אוקטובר 1994. Respectful tone, no violence shown.
Facts (Wikipedia, Ynetnews, Times of Israel, Aish/Esther Wachsman, Israel Hayom, inn.co.il, ynet):
Golani soldier, 19, hitchhiking home to Jerusalem at Bnei Atarot junction on 9 Oct 1994; picked up by Hamas men
disguised as religious Jews; 11 Oct video: bound, a masked militant shows his ID; demand: release of Sheikh Yassin and
prisoners, with an ultimatum; Hamas tried to make it look like he was in Gaza; Shin Bet caught the driver (Jihad Yarmur)
-> held in Bir Nabala near Jerusalem; Thursday night, 24h before the ultimatum, 100,000 at the Western Wall, religious
and secular; mother Esther asked women to light an extra Shabbat candle; Friday 14 Oct Rabin sent Sayeret Matkal;
rescue failed, Nachshon and Capt. Nir Poraz killed; family founded Beit Nachshon at Shalva for people with disabilities."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v021", os.path.join(ROOT, "videos", "021", "make_video.py"))
v021 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v021)
tag, big, sky_night, israel_flag, car, BLUE = v021.tag, v021.big, v021.sky_night, v021.israel_flag, v021.car, v021.BLUE

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "100,000 איש בכותל – בשביל חייל אחד",
    2: "אוקטובר 1994, צומת בני עטרות",
    3: "טרמפ רגיל? מלכודת",
    4: "קלטת, דרישה, אולטימטום",
    5: "לא בעזה – דקות מירושלים",
    6: "כולם מתפללים יחד",
    7: "נר אחד נוסף בשביל נחשון",
    8: "ניסיון החילוץ נכשל",
    9: "הנר הנוסף לא כבה",
}
COVER = ("100,000", "איש בכותל בלילה אחד", "בשביל חייל אחד", "סיפורים שלא סיפרו לכם")
F = lambda n: ImageFont.truetype(FB, n)
OLIVE = (95, 110, 70)


def wall(t, crowd=0.0):
    """Western Wall at night: big stones, warm lights, a crowd that grows with `crowd` (0..1)."""
    im = sky_night(t, 11); d = ImageDraw.Draw(im)
    top = 560
    d.rectangle((0, top, W, 1300), fill=(150, 132, 100))
    for r in range(9):
        y0 = top + r * 82; off = (r % 2) * 70
        for c in range(-1, 8):
            x0 = c * 160 + off
            sh = 140 + ((r * 7 + c * 13) % 5) * 6
            d.rectangle((x0 + 4, y0 + 4, x0 + 156, y0 + 78), fill=(sh, sh - 16, sh - 46))
    for i in range(14):  # plants in the cracks
        x = (i * 173) % W; y = top + 40 + (i * 97) % 600
        d.ellipse((x - 14, y - 8, x + 14, y + 8), fill=(70, 100, 60))
    d.rectangle((0, 1300, W, H), fill=(60, 55, 50))
    n = int(40 + 260 * crowd)
    rnd = np.random.RandomState(5)
    for i in range(n):
        x = rnd.randint(-20, W + 20); y = 1180 + rnd.randint(0, 420) * (0.3 + 0.7 * crowd)
        s = 0.6 + (y - 1180) / 700
        sway = math.sin(t * 2.2 + i) * 4 * s
        col = [(20, 20, 24), (230, 230, 230), (70, 90, 140), (120, 60, 60), (40, 40, 45)][i % 5]
        d.ellipse((x + sway - 22 * s, y - 40 * s, x + sway + 22 * s, y + 4 * s), fill=col)          # body/back
        d.ellipse((x + sway - 15 * s, y - 70 * s, x + sway + 15 * s, y - 40 * s), fill=SKIN)       # head
        if i % 5 == 0: d.ellipse((x + sway - 20 * s, y - 80 * s, x + sway + 20 * s, y - 62 * s), fill=(15, 15, 18))  # black hat
    return im


def candle(d, x, y, s=1.0, t=0.0, lit=True, col=(245, 240, 225)):
    d.rounded_rectangle((x - 16 * s, y - 120 * s, x + 16 * s, y), radius=int(6 * s), fill=col)
    d.rectangle((x - 30 * s, y - 6 * s, x + 30 * s, y + 10 * s), fill=(200, 170, 80))
    if lit:
        fl = 1 + 0.12 * math.sin(t * 13 + x) + 0.06 * math.sin(t * 29)
        d.ellipse((x - 40 * s, y - 210 * s, x + 40 * s, y - 120 * s), fill=(90, 70, 30))
        d.ellipse((x - 12 * s, y - (170 + 20 * fl) * s, x + 12 * s, y - 122 * s), fill=(255, 190, 70))
        d.ellipse((x - 6 * s, y - (150 + 10 * fl) * s, x + 6 * s, y - 126 * s), fill=(255, 245, 200))


def nachshon(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    """Golani soldier: olive uniform, brown beret."""
    person(d, x, y, s, t, body=OLIVE, hair="dark", arms=arms, face=face)
    hx, hy = x, y - 205 * s
    d.ellipse((hx - 40 * s, hy - 50 * s, hx + 30 * s, hy - 18 * s), fill=(120, 80, 40))
    d.rectangle((x - 30 * s, y - 165 * s, x + 30 * s, y - 150 * s), fill=(80, 95, 60))


def make_cover(t=0.0):
    im = wall(t, 1.0); d = ImageDraw.Draw(im)
    candle(d, 540, 1500, 1.5, t)
    return cover(cinematic(im, light=(540, 1200), warm=(255, 210, 140)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # the Wall fills with people
        im = wall(t, ease(min(1, p * 1.3))); d = ImageDraw.Draw(im)
        big(d, 540, 330, "100,000", 170)
        if p > 0.4: tag(d, 540, 500, "בשביל חייל אחד", 64, fill=RED, tcol=WHITE)
        return punch(cinematic(im, light=(540, 1150)), 1 + 0.06 * ease(p), 540, 1200, t=t)
    if k == 2:  # junction, soldier hitchhiking
        im = vgrad((40, 50, 90), (230, 150, 90)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1200, W, H), fill=(55, 55, 60))
        for i in range(6): d.rectangle((i * 220 + (t * 160) % 220 - 220, 1380, i * 220 + (t * 160) % 220 - 120, 1395), fill=(230, 220, 120))
        d.line((820, 1200, 820, 820), fill=(160, 160, 165), width=12)
        d.rectangle((640, 760, 1000, 860), fill=(30, 110, 70)); d.text((820, 810), "צומת בני עטרות", font=F(44), fill=WHITE, anchor="mm", direction="rtl")
        big(d, 540, 320, "1994", 190)
        nachshon(d, 420, 1330, 1.6, t, arms="point")
        if p > 0.45: tag(d, 540, 480, "לוחם גולני, בן 19", 60)
        return cinematic(im, light=(460, 1100), warm=(255, 190, 130))
    if k == 3:  # a car stops – a trap
        im = vgrad((25, 30, 60), (120, 80, 70)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1200, W, H), fill=(50, 50, 55))
        cx = 1300 - ease(min(1, p * 1.8)) * 700
        car(d, cx, 1330, 1.1)
        if p < 0.55: nachshon(d, 300, 1330, 1.5, t, arms="point")
        if p > 0.55: tag(d, 540, 420, "מלכודת", 90, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(600, 1150), warm=(255, 180, 130))
        return punch(im, 1 + 0.1 * ease(max(0, p - 0.55) * 3), 600, 1150, t=t)
    if k == 4:  # the whole country watches the tape on TV
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rounded_rectangle((240, 620, 840, 1080), radius=30, fill=(40, 40, 45))
        d.rectangle((280, 660, 800, 1040), fill=(70, 80, 95) if int(t * 10) % 7 else (95, 105, 120))
        rnd = np.random.RandomState(int(t * 12))
        for i in range(60):  # tape noise
            y = rnd.randint(660, 1040); d.line((280, y, 800, y), fill=(110, 120, 135), width=1)
        d.ellipse((480, 760, 600, 880), fill=(50, 55, 65)); d.rounded_rectangle((450, 870, 630, 1040), radius=30, fill=(50, 55, 65))
        d.rectangle((420, 1080, 660, 1110), fill=(30, 30, 35))
        for i, x in enumerate((180, 400, 640, 880)):
            person(d, x, 1600, 1.2, t, body=[(120, 60, 60), (60, 90, 140), (150, 120, 80), (90, 90, 100)][i], hair="dark", face="sad")
        tag(d, 540, 330, "אולטימטום", 80, fill=RED, tcol=WHITE)
        if p > 0.4: tag(d, 540, 480, "שחררו את השייח יאסין", 52, fill=WHITE)
        return cinematic(im, light=(540, 850), warm=(190, 205, 255))
    if k == 5:  # Gaza? no – Bir Nabala, minutes from Jerusalem
        im = vgrad((210, 195, 160), (180, 160, 120)); d = ImageDraw.Draw(im)
        d.polygon([(560, 500), (760, 520), (800, 900), (720, 1300), (610, 1320), (520, 1000)], fill=(225, 210, 175), outline=(140, 120, 90))
        d.polygon([(130, 1150), (230, 1120), (300, 1260), (170, 1300)], fill=(225, 210, 175), outline=(140, 120, 90))
        d.text((215, 1340), "עזה", font=F(56), fill=INK, anchor="mm", direction="rtl")
        if p > 0.3:
            d.line((150, 1140, 290, 1290), fill=RED, width=16); d.line((290, 1140, 150, 1290), fill=RED, width=16)
        jx, jy = 690, 900
        d.ellipse((jx - 16, jy - 16, jx + 16, jy + 16), fill=GOLD); d.text((jx + 30, jy + 40), "ירושלים", font=F(50), fill=INK, anchor="lm", direction="rtl")
        if p > 0.5:
            bx, by = 650, 840
            pulse = 1 + 0.15 * math.sin(t * 6)
            d.ellipse((bx - 40 * pulse, by - 40 * pulse, bx + 40 * pulse, by + 40 * pulse), outline=RED, width=10)
            d.ellipse((bx - 14, by - 14, bx + 14, by + 14), fill=RED)
            tag(d, 540, 470, "ביר נבאללה", 72, fill=RED, tcol=WHITE)
        big(d, 540, 300, "?", 200, col=RED) if p < 0.5 else None
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.5) * 2), 660, 860, t=t)
    if k == 6:  # the prayer at the Wall
        im = wall(t, 1.0); d = ImageDraw.Draw(im)
        tag(d, 540, 330, "חמישי בלילה", 66)
        if p > 0.4: tag(d, 540, 470, "כולם יחד", 70, fill=WHITE)
        return cinematic(im, light=(540, 1200), warm=(255, 205, 140))
    if k == 7:  # Esther asks for one extra Shabbat candle; candles light up
        im = night_room_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1300, W, 1380), fill=(240, 236, 225))
        n = 2 + int(ease(p) * 9)
        for i in range(n):
            x = 540 + ((i + 1) // 2) * 95 * (1 if i % 2 else -1)
            candle(d, x, 1300, 1.0 if i > 1 else 1.2, t)
        tag(d, 540, 330, "נר אחד נוסף", 80, fill=GOLD, tcol=NAVY)
        if p > 0.5: tag(d, 540, 480, "בשביל נחשון", 66, fill=WHITE)
        return cinematic(im, light=(540, 1150), warm=(255, 200, 120))
    if k == 8:  # Friday evening, the house, the rescue fails (no violence shown)
        im = sky_night(t, 12); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(35, 35, 42))
        d.rectangle((300, 880, 780, 1250), fill=(70, 66, 62)); d.rectangle((300, 860, 780, 890), fill=(90, 85, 80))
        lit = p < 0.55
        for wx in (360, 640):
            d.rectangle((wx, 960, wx + 80, 1050), fill=(240, 200, 110) if lit else (30, 30, 38))
        d.rectangle((510, 1120, 570, 1250), fill=(40, 32, 28))
        big(d, 540, 320, "14.10.1994", 120)
        if p > 0.55:
            tag(d, 540, 480, "החילוץ נכשל", 74, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 1050), warm=(200, 210, 255), strength=1.0 if lit else 1.3)
    if k == 9:  # the extra candle stays lit
        im = vgrad((20, 18, 26), (50, 40, 36)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1300, W, H), fill=(60, 50, 44))
        candle(d, 540, 1300, 2.0, t)
        tag(d, 540, 330, "נחשון וקסמן", 80, fill=GOLD, tcol=NAVY)
        if p > 0.35: tag(d, 540, 480, "בית נחשון, שלווה", 58, fill=WHITE)
        return cinematic(im, light=(540, 1000), warm=(255, 200, 120))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 0.4), (1, 3.5), (2, 6), (3, 2), (3, 8), (4, 8), (5, 2), (5, 10), (6, 6), (7, 2), (7, 8), (8, 3), (8, 10), (9, 2), (9, 9)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 12, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        make_cover().resize((216, 384)).save("/tmp/c023.jpg"); o.paste(Image.open("/tmp/c023.jpg"), (7 * 216, 384))
        o.save("/tmp/f023.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "023.mp4"), ROOT, SUB_SIZE=60, TEMPO=1.15)
        print(f"{total:.1f}s")
