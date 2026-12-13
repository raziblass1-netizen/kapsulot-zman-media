"""Video 026 (long, default voice, 019 look) – איתמר בן-אב"י: הילד שלא דיבר עד גיל ארבע.
Facts: born Ben-Zion Ben-Yehuda, 31 Jul 1882, Jerusalem (Wikipedia). Eliezer Ben-Yehuda made his wife Devora promise
to raise him as the first all-Hebrew-speaking child; visitors who didn't know Hebrew -> the child was sent to bed; he
was kept from playing with other children who spoke other languages; his friend was a dog named Ma'her ("fast").
He began to speak only at about four. His mother sang a Russian lullaby, Ben-Yehuda came home early and shouted, and
in the shock "speech came to my mouth" (Itamar's own words, Jewish Virtual Library). First native speaker of modern
Hebrew. Herzl, Der Judenstaat (1896), section "Language": "Who amongst us has a sufficient acquaintance with Hebrew to
ask for a railway ticket in that language?"
"""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, _big, sky_night, israel_flag, BLUE = v019.tag, v019.big, v019.sky_night, v019.israel_flag, v019.BLUE

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "אבא שלו עשה עליו ניסוי מטורף",
    2: "ירושלים 1882: הבן של אליעזר בן-יהודה ישמע רק עברית",
    3: "אף אחד לא דיבר עברית בבית – רק בספרים ובתפילות",
    4: "אורח בלי עברית? הילד הולך לישון",
    5: "החבר היחיד שלו: כלב בשם \"מהר\"",
    6: "שנה, שנתיים, שלוש... אף מילה",
    7: "אמא שרה שיר ערש ברוסית – ואבא צועק",
    8: "הילד נבהל – ומתחיל לדבר. בעברית!",
    9: "הרצל: מי יקנה כרטיס לרכבת בעברית? היום – מיליונים",
}
COVER = ("גיל 4", "ועוד לא אמר מילה", "בגלל ניסוי של אבא שלו", "סיפורים יהודיים שלא סיפרו לכם")
F = lambda n: ImageFont.truetype(FB, n)
DRESS = (150, 60, 70)


def big(d, x, y, txt, size=180, col=GOLD):
    d.text((x, y), txt, font=F(size), fill=col, anchor="mm", stroke_width=10, stroke_fill=(10, 14, 30), direction="rtl")


def ltr_bubble(d, x, y, text, size=56, col=WHITE):
    f = F(size); w = d.textlength(text, font=f) + 60; h = size + 44
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=int(h / 2), fill=col, outline=INK, width=4)
    d.polygon([(x - 15, y + h / 2 - 2), (x + 15, y + h / 2 - 2), (x - 20, y + h / 2 + 30)], fill=col)
    d.text((x, y), text, font=f, fill=INK, anchor="mm")


def father(d, x, y, s=1.0, t=0.0, arms="down", face="smile", shake=0.0):
    person(d, x, y, s, t, body=(40, 44, 58), hair="dark", arms=arms, face=face, shake=shake)
    hx, hy = x + shake, y - 205 * s
    d.chord((hx - 34 * s, hy - 2 * s, hx + 34 * s, hy + 60 * s), 0, 180, fill=(55, 40, 32))  # beard
    if face == "angry":
        d.line((hx - 24 * s, hy - 16 * s, hx - 6 * s, hy - 8 * s), fill=INK, width=max(2, int(5 * s)))
        d.line((hx + 24 * s, hy - 16 * s, hx + 6 * s, hy - 8 * s), fill=INK, width=max(2, int(5 * s)))
    for sx in (-1, 1):  # glasses
        d.ellipse((hx + sx * 13 * s - 11 * s, hy - 10 * s, hx + sx * 13 * s + 11 * s, hy + 12 * s), outline=(200, 190, 150), width=max(2, int(3 * s)))


def mother(d, x, y, s=1.0, t=0.0, face="smile", arms="down"):
    d.polygon([(x - 36 * s, y - 120 * s), (x + 36 * s, y - 120 * s), (x + 62 * s, y), (x - 62 * s, y)], fill=DRESS)
    person(d, x, y - 5 * s, s, t, body=DRESS, hair="dark", face=face, arms=arms)
    hx, hy = x, y - 210 * s
    d.ellipse((hx - 46 * s, hy - 40 * s, hx - 10 * s, hy + 40 * s), fill=(60, 45, 35))
    d.ellipse((hx + 10 * s, hy - 40 * s, hx + 46 * s, hy + 40 * s), fill=(60, 45, 35))
    d.ellipse((hx - 36 * s, hy - 36 * s, hx + 36 * s, hy + 36 * s), fill=SKIN)
    for sx in (-1, 1):
        d.ellipse((hx + sx * 13 * s - 5 * s, hy - 4 * s, hx + sx * 13 * s + 5 * s, hy + 6 * s), fill=INK)
    if face == "sing":
        d.ellipse((hx - 8 * s, hy + 12 * s, hx + 8 * s, hy + 26 * s), fill=INK)
    else:
        d.arc((hx - 15 * s, hy + 6 * s, hx + 15 * s, hy + 26 * s), 20, 160, fill=INK, width=max(2, int(3 * s)))


def child(d, x, y, s=0.62, t=0.0, face="smile", arms="down"):
    person(d, x, y, s, t, body=(225, 215, 180), hair="dark", face=face, arms=arms)


def zip_mouth(d, x, y, s=0.62):
    hx, hy = x, y - 205 * s
    d.rectangle((hx - 16 * s, hy + 12 * s, hx + 16 * s, hy + 22 * s), fill=(250, 250, 250), outline=INK, width=2)
    for i in range(5):
        d.line((hx - 14 * s + i * 7 * s, hy + 12 * s, hx - 14 * s + i * 7 * s, hy + 22 * s), fill=INK, width=2)


def dog(d, x, y, s=1.0, t=0.0, run=True):
    c = (170, 120, 70)
    ph = t * 14 if run else 0
    for i, lx in enumerate((-55, -30, 30, 55)):
        sw = math.sin(ph + i * 1.6) * 22 * s
        d.line((x + lx * s, y - 50 * s, x + lx * s + sw, y), fill=c, width=int(14 * s))
    d.ellipse((x - 85 * s, y - 110 * s, x + 85 * s, y - 40 * s), fill=c)
    d.line((x - 80 * s, y - 85 * s, x - 125 * s, y - 130 * s + math.sin(t * 20) * 15 * s), fill=c, width=int(12 * s))  # tail
    d.ellipse((x + 55 * s, y - 165 * s, x + 135 * s, y - 90 * s), fill=c)
    d.ellipse((x + 110 * s, y - 130 * s, x + 150 * s, y - 100 * s), fill=(150, 100, 60))
    d.ellipse((x + 140 * s, y - 125 * s, x + 154 * s, y - 111 * s), fill=INK)
    d.ellipse((x + 98 * s, y - 145 * s, x + 110 * s, y - 133 * s), fill=INK)
    d.polygon([(x + 62 * s, y - 150 * s), (x + 85 * s, y - 160 * s), (x + 70 * s, y - 100 * s)], fill=(120, 80, 45))


def room(t):
    im = night_room_bg(); d = ImageDraw.Draw(im)
    d.rectangle((560, 420, 980, 900), fill=(85, 60, 40))  # bookshelf
    for r in range(4):
        d.rectangle((560, 520 + r * 115, 980, 532 + r * 115), fill=(60, 40, 28))
        for b in range(9):
            col = [(150, 40, 40), (40, 70, 130), (60, 110, 60), (170, 140, 60)][(b + r) % 4]
            d.rectangle((575 + b * 44, 430 + r * 115 + (b % 3) * 8, 610 + b * 44, 520 + r * 115), fill=col)
    return im


def cradle(d, x, y, t):
    rock = math.sin(t * 2.5) * 10
    d.chord((x - 140 + rock, y - 120, x + 140 + rock, y + 60), 0, 180, fill=(120, 85, 55))
    d.ellipse((x - 30 + rock, y - 80, x + 30 + rock, y - 20), fill=SKIN)
    d.ellipse((x - 14 + rock, y - 58, x - 6 + rock, y - 50), fill=INK); d.ellipse((x + 6 + rock, y - 58, x + 14 + rock, y - 50), fill=INK)


def jerusalem(t):
    im = vgrad((40, 30, 70), (230, 140, 90)); d = ImageDraw.Draw(im)
    d.ellipse((780, 300, 940, 460), fill=(255, 220, 150))
    d.rectangle((0, 900, W, 1250), fill=(196, 170, 120))
    for x in range(0, W, 70): d.rectangle((x, 870, x + 40, 900), fill=(196, 170, 120))
    for i in range(8): d.line((0, 950 + i * 40, W, 950 + i * 40), fill=(175, 150, 100), width=3)
    d.rectangle((420, 700, 660, 900), fill=(205, 180, 130))
    d.chord((440, 560, 640, 840), 180, 360, fill=(230, 185, 60))
    d.rectangle((0, 1250, W, H), fill=(120, 100, 70))
    return im


def letters_burst(d, cx, cy, q, t):
    L = "אבגדהוזחטיכלמנסעפצקרשת"
    for i, ch in enumerate(L):
        a = i * 2 * math.pi / len(L) + t * 0.4
        r = 60 + 420 * q
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8
        if 260 < y < 1260: d.text((x, y), ch, font=F(int(60 + 40 * q)), fill=GOLD, anchor="mm", stroke_width=5, stroke_fill=(10, 14, 30))


def make_cover(t=0.0):
    im = room(t); d = ImageDraw.Draw(im)
    father(d, 330, 1300, 1.7, t, arms="point")
    child(d, 760, 1300, 1.1, t, face="sad"); zip_mouth(d, 760, 1300, 1.1)
    return cover(cinematic(im, light=(560, 1050), warm=(255, 200, 140)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: father points at silent child, "experiment"
        im = room(t); d = ImageDraw.Draw(im)
        father(d, 300, 1240, 1.5, t, arms="point")
        child(d, 760, 1240, 1.0, t, face="wow" if lt < 0.6 else "sad"); zip_mouth(d, 760, 1240, 1.0)
        big(d, 540, 330, "?!", 200)
        if lt > 0.9: tag(d, 760, 640, "ניסוי", 90, fill=RED, tcol=WHITE)
        return cinematic(im, light=(560, 1000), warm=(255, 200, 140))
    if k == 2:  # Jerusalem 1882, only Hebrew
        im = jerusalem(t); d = ImageDraw.Draw(im)
        y = 1240
        father(d, 420, y, 1.5, t, arms="hold")
        d.ellipse((360, y - 225, 500, y - 160), fill=(240, 235, 220)); d.ellipse((455, y - 215, 500, y - 170), fill=SKIN)
        tag(d, 540, 330, "ירושלים 1882", 86)
        if p > 0.2: tag(d, 540, 500, "אליעזר בן-יהודה", 62, fill=WHITE)
        if p > 0.55:
            q = ease((p - 0.55) * 5)
            bubble(d, 700, 700, "רק עברית!", 0.6 + 0.4 * q, size=80)
        return cinematic(im, light=(540, 900), warm=(255, 210, 150), strength=0.7)
    if k == 3:  # nobody spoke Hebrew; only books & prayer
        im = vgrad((30, 28, 40), (60, 50, 50)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1250, W, H), fill=(70, 55, 40))
        words = ["Привет", "Bonjour", "Hallo", "Merhaba"]
        for i in range(4):
            x = 170 + i * 250; person(d, x, 1240, 0.95, t, body=[(90, 70, 110), (60, 90, 120), (110, 80, 60), (70, 100, 80)][i], hair="dark")
            if p < 0.55 and lt > i * 0.3: ltr_bubble(d, x, 930 - (i % 2) * 120, words[i], 50)
        if p >= 0.55:
            q = ease((p - 0.55) * 4)
            for i in range(5):
                bx = 150 + i * 190; by = 760 - q * 60 - (i % 2) * 40
                d.rectangle((bx - 70, by - 100, bx + 70, by + 100), fill=[(120, 40, 40), (40, 60, 120), (90, 60, 30)][i % 3], outline=GOLD, width=5)
                d.text((bx, by), "תורה" if i == 2 else "ספר", font=F(44), fill=GOLD, anchor="mm", direction="rtl")
            tag(d, 540, 330, "עברית = רק בספרים", 72)
        else:
            tag(d, 540, 330, "אף אחד לא מדבר עברית", 66, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 210, 160))
    if k == 4:  # guests -> bed; no playing with other kids
        im = room(t); d = ImageDraw.Draw(im)
        if p < 0.5:
            q = ease(p / 0.5)
            person(d, 230, 1240, 1.4, t, body=(80, 90, 120), hair="dark", face="smile")
            ltr_bubble(d, 260, 820, "Bonjour!", 60)
            child(d, 620 + q * 380, 1240, 1.0, t, face="sad")
            d.rounded_rectangle((900, 1140, 1080, 1240), radius=20, fill=(180, 180, 200))
            tag(d, 540, 330, "אורח בלי עברית?", 72)
            tag(d, 700, 560, "לישון!", 70, fill=RED, tcol=WHITE)
            return cinematic(im, light=(540, 1000), warm=(255, 200, 140))
        im = vgrad((120, 180, 230), (200, 230, 245)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(140, 120, 90))
        for i in range(3):
            x = 520 + i * 180; jump = abs(math.sin(t * 5 + i)) * 40
            person(d, x, 1240 - jump, 0.8, t, body=[(200, 80, 60), (60, 140, 200), (230, 180, 60)][i], hair="dark", arms="up")
        bx = 700 + math.sin(t * 3) * 200; by = 820 - abs(math.sin(t * 5)) * 150
        d.ellipse((bx - 30, by - 30, bx + 30, by + 30), fill=(240, 60, 60))
        d.rectangle((60, 600, 420, 1180), fill=(70, 55, 45)); d.rectangle((90, 640, 390, 1000), fill=(40, 50, 80))
        child(d, 240, 1170, 0.8, t, face="sad")
        q = ease((p - 0.5) * 5)
        if q > 0.1:
            d.line((470, 620, 470 + 560 * q, 620 + 600 * q), fill=RED, width=24); d.line((1030, 620, 1030 - 560 * q, 620 + 600 * q), fill=RED, width=24)
        tag(d, 540, 330, "לשחק עם ילדים? אסור", 70, fill=RED, tcol=WHITE)
        return cinematic(im, light=(540, 900), warm=(255, 230, 190), strength=0.6)
    if k == 5:  # the dog Ma'her
        im = jerusalem(t); d = ImageDraw.Draw(im)
        x = -200 + ease(min(1, p * 1.3)) * 760
        child(d, x + 250, 1240 - abs(math.sin(t * 9)) * 15, 1.0, t, arms="up")
        dog(d, x, 1240, 1.3, t)
        tag(d, 540, 330, "החבר היחיד: כלב", 70)
        if p > 0.35:
            big(d, 540, 560, "\"מהר\"", 170)
        return cinematic(im, light=(540, 1000), warm=(255, 210, 150), strength=0.7)
    if k == 6:  # 1,2,3 years... nothing
        im = room(t); d = ImageDraw.Draw(im)
        age = 1 + min(2, int(p / 0.25))
        s = 0.8 + 0.12 * age
        child(d, 540, 1240, s, t, face="sad"); zip_mouth(d, 540, 1240, s)
        father(d, 240, 1240, 1.3, t); mother(d, 860, 1240, 1.3, t)
        if p < 0.78:
            big(d, 540, 400, f"גיל {age}", 170)
            tag(d, 540, 600, "אף מילה", 70, fill=RED, tcol=WHITE)
        else:
            tag(d, 540, 400, "אבל אז...", 96, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(540, 1050), warm=(255, 200, 140))
        return punch(im, 1 + 0.08 * p, 540, 950, t=t)
    if k == 7:  # Russian lullaby, father bursts in shouting
        im = room(t); d = ImageDraw.Draw(im)
        cradle(d, 620, 1240, t)
        mother(d, 860, 1240, 1.4, t, face="sing")
        for i in range(4):
            ny = 900 - ((t * 120 + i * 90) % 360); nx = 760 + math.sin(t * 2 + i) * 60
            d.text((nx, ny), "♪", font=F(70), fill=GOLD, anchor="mm")
        ltr_bubble(d, 820, 640, "Баю-бай...", 54)
        if p > 0.5:
            q = ease((p - 0.5) * 5); sh = math.sin(t * 40) * 8
            father(d, -100 + q * 340, 1240, 1.5, t, arms="up", face="angry", shake=sh)
            tag(d, 540, 330, "!!!", 110, fill=RED, tcol=WHITE)
            im = cinematic(im, light=(540, 1000), warm=(255, 190, 130))
            return punch(im, 1.0 + 0.1 * q, 500, 950, shake=12 * max(0, 1 - abs(p - 0.6) * 6), t=t)
        tag(d, 540, 330, "שיר ערש... ברוסית", 72)
        return cinematic(im, light=(700, 1000), warm=(255, 200, 140))
    if k == 8:  # he speaks! Hebrew letters burst
        im = vgrad((14, 18, 40), (40, 40, 80)); d = ImageDraw.Draw(im)
        q = ease(min(1, p * 2))
        letters_burst(d, 540, 820, q, t)
        child(d, 540, 1250, 1.5, t, face="wow", arms="up")
        if p < 0.45: tag(d, 540, 330, "פתאום מדבר!", 90, fill=RED, tcol=WHITE)
        else:
            tag(d, 540, 330, "איתמר בן-אב\"י", 84)
            if p > 0.6: tag(d, 540, 490, "הדובר הראשון אחרי 2,000 שנה", 54, fill=WHITE)
        im = cinematic(im, light=(540, 900), warm=(255, 220, 160))
        return punch(im, 1 + 0.12 * ease(min(1, p * 4)), 540, 900, shake=10 * max(0, 1 - p * 8), t=t)
    if k == 9:  # Herzl & the train ticket -> today millions
        im = sky_night(t, 26); d = ImageDraw.Draw(im)
        d.rectangle((0, 1150, W, H), fill=(50, 50, 60))
        d.line((0, 1150, W, 1150), fill=(150, 150, 160), width=8)
        if p < 0.5:
            tx = 1100 - ease(p / 0.5) * 700
            d.rounded_rectangle((tx, 900, tx + 520, 1130), radius=30, fill=(120, 40, 40))
            for i in range(4): d.rectangle((tx + 40 + i * 115, 940, tx + 120 + i * 115, 1010), fill=(250, 220, 140))
            d.rectangle((tx + 380, 820, tx + 440, 900), fill=(60, 60, 60))
            father(d, 230, 1240, 1.4, t, arms="hold")
            d.rectangle((180, 990, 280, 1040), fill=(240, 230, 200), outline=INK, width=3)
            tag(d, 540, 330, "הרצל, 1896", 80)
            bubble(d, 430, 640, "כרטיס לרכבת בעברית?", 1.0, size=56)
            return cinematic(im, light=(400, 950), warm=(255, 210, 150))
        q = ease((p - 0.5) * 3)
        n = int(q * 40)
        for i in range(n):
            x = 60 + (i % 10) * 107; y = 1250 - (i // 10) * 95
            person(d, x, y, 0.45, t, body=[(200, 80, 60), (60, 140, 200), (230, 180, 60), (90, 160, 90)][i % 4], hair="dark", arms="up" if i % 3 == 0 else "down")
        if q > 0.3:
            bubble(d, 300, 640, "שלום!", 0.9, size=70); bubble(d, 780, 760, "מה נשמע?", 0.9, size=64)
        big(d, 540, 420, "היום: מיליונים", 130)
        israel_flag(d, 860, 230, 0.7, t)
        return cinematic(im, light=(540, 950), warm=(255, 215, 160))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 0.4), (1, 2.5), (2, 2), (2, 8), (3, 2), (3, 5), (4, 2), (4, 5), (5, 1), (5, 3.5), (6, 2), (6, 7.5), (7, 2), (7, 6), (8, 5), (9, 3), (9, 10)]
        o = Image.new("RGB", (216 * 9, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            dd = {1: 3, 2: 10.5, 3: 6.2, 4: 6, 5: 4.2, 6: 8.3, 7: 8, 8: 10.5, 9: 12}[k]
            im = scene(k, lt, dd, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 9) * 216, (i // 9) * 384))
        o.save("/tmp/f026.jpg")
        make_cover().resize((432, 768)).save("/tmp/c026.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "026.mp4"), ROOT, SUB_SIZE=58)
        print(f"{total:.1f}s")
