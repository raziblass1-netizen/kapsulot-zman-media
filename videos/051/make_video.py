"""Video 051 (football, Doctor Roni, original soniox voice) – הגול הכי מהיר במונדיאל: האקאן שוקור, 10.8 שניות, 2002.
Facts (Wikipedia 'Hakan Şükür'; Guinness World Records 'World Cup rewind: Hakan Şükür scores the tournament's fastest
ever goal'; Irish Times 29.6.2002 'Sukur nets fastest-ever World Cup goal'; Olympics.com 'Fastest goals in FIFA World Cup
history'; Striker Report 'Fastest goals of FIFA World Cup 2026', 22.7.2026): third-place play-off, 29 June 2002, Daegu,
Turkey 3–2 South Korea (co-host). Şükür scored after 10.8 s (often rounded to 11 s) after an error by Korea captain Hong
Myung-bo; Korea kicked off. Şükür had not scored in the previous six matches; it was his only goal of the tournament
("scored once for Turkey in seven matches"). Previous record: Václav Mašek, 1962 (15–16 s, stood 40 years). 2026 World
Cup fastest goal: Matías Galarza (Paraguay) 65 s – the 2002 record still stands. No politics in the narration."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v050", os.path.join(ROOT, "videos", "050", "make_video.py"))
v050 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v050)
stadium, shadow, ball, tag, big, board, goal = v050.stadium, v050.shadow, v050.ball, v050.tag, v050.big, v050.board, v050.goal

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גול אחרי 11 שניות",
    2: "6 משחקים, 0 גולים",
    3: "מקום שלישי, דייגו",
    4: "הקפטן מאבד את הכדור",
    5: "10.8 שניות!",
    6: "השיא עדיין מחזיק",
    7: "1 או 2?",
}
COVER = ("11", "שניות – וגול במונדיאל", "השיא שאף אחד לא שבר", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
TUR = (245, 245, 250)   # white shirt, red number (team colours, no logos)
TURN = (210, 25, 40)
KOR = (215, 35, 45)
KORN = (255, 255, 255)


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None, ncol=(255, 215, 60)):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def suk(d, x, y, s, t, arms="down", face="smile"):
    plr(d, x, y, s, t, TUR, arms=arms, face=face, num="9", ncol=TURN)


def red_crowd(d, seed=4):
    """The stands turn red – home crowd of the co-host."""
    rnd = np.random.RandomState(seed)
    for i in range(520):
        x = rnd.randint(0, W); y = rnd.randint(390, 920)
        c = (220, 40, 50) if rnd.rand() < 0.8 else (245, 240, 240)
        k = 0.55 + 0.4 * (y - 390) / 530
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=tuple(int(v * k) for v in c))


def clock(d, x, y, sec, r=110, col=GOLD):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(12, 12, 20), outline=col, width=8)
    a = -math.pi / 2 + 2 * math.pi * (sec / 60.0)
    d.pieslice((x - r + 14, y - r + 14, x + r - 14, y + r - 14), -90, -90 + 360 * sec / 60.0, fill=(120, 30, 40))
    d.line((x, y, x + math.cos(a) * (r - 22), y + math.sin(a) * (r - 22)), fill=WHITE, width=8)
    d.text((x, y + r + 50), f"00:{int(sec):02d}", font=F(60), fill=WHITE, anchor="mm")


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    red_crowd(d)
    goal(d, 80, 1040, 440, 1260)
    ball(d, 250, 1170, 32)
    suk(d, 640, 1380, 1.7, t, arms="up", face="wow")
    return cover(cinematic(im, light=(420, 1100), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: ball in the net, clock at 11
        im = stadium(); d = ImageDraw.Draw(im)
        red_crowd(d)
        goal(d, 80, 1040, 440, 1260)
        q = ease(min(1, p * 2.2))
        ball(d, 560 - 300 * q, 1250 - 80 * q - math.sin(q * math.pi) * 120, 30)
        suk(d, 640, 1360, 1.45, t, arms="up" if q > 0.9 else "point", face="wow")
        big(d, 400, 330, "11", 260)
        tag(d, 400, 540, "שניות", 70, fill=RED, tcol=WHITE)
        if p > 0.5: tag(d, 400, 680, "במונדיאל", 64, fill=GOLD, tcol=NAVY)
        return punch(cinematic(im, light=(300, 1100)), 1 + 0.08 * ease(p), 300, 1100, t=t)
    if k == 2:  # 2002: Turkey's big striker, 6 games, 0 goals
        im = stadium(); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "מונדיאל 2002", 66)
        suk(d, 330, 1330, 1.55, t, arms="down", face="sad" if p > 0.4 else "smile")
        n = min(6, int(p * 9))
        for i in range(6):
            x = 140 + i * 160; y = 520
            c = (60, 62, 75) if i >= n else (40, 120, 60)
            d.rounded_rectangle((x - 60, y - 50, x + 60, y + 50), radius=16, fill=c, outline=(200, 200, 210), width=3)
            if i < n: d.text((x, y), "0", font=F(64), fill=RED, anchor="mm")
        im = cinematic(im, light=(360, 1050), warm=(255, 235, 200), strength=0.8); d = ImageDraw.Draw(im)
        if p > 0.7:
            tag(d, 540, 700, "0 גולים", 96, fill=RED, tcol=WHITE)
            bubble(d, 650, 950, "?!", 0.9, col=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 360, 1050, shake=5 if 0.7 < p < 0.78 else 0, t=t)
    if k == 3:  # third-place match vs co-host South Korea, Daegu, red crowd
        im = stadium(); d = ImageDraw.Draw(im)
        red_crowd(d, 9)
        suk(d, 250, 1320, 1.3, t, arms="down")
        plr(d, 520, 1300, 1.3, t, KOR, arms="down", num="20", ncol=KORN)
        plr(d, 360, 1180, 1.0, t, TUR, num="10", ncol=TURN)
        plr(d, 650, 1170, 1.0, t, KOR, num="7", ncol=KORN)
        im = cinematic(im, light=(420, 1000), warm=(255, 220, 190)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "משחק על מקום 3", 66, fill=GOLD, tcol=NAVY)
        if p > 0.35: tag(d, 540, 430, "טורקיה  נגד  קוריאה הדרומית", 50)
        if p > 0.65: tag(d, 540, 560, "דייגו, 29.6.2002", 52, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 420, 1000, t=t)
    if k == 4:  # kick-off: Korea starts, captain loses the ball
        im = stadium(); d = ImageDraw.Draw(im)
        red_crowd(d, 11)
        lose = p > 0.6
        q = ease(min(1, max(0, (p - 0.6) * 3)))
        plr(d, 300, 1290, 1.35, t, KOR, arms="up" if lose else "down", face="wow" if lose else "smile", num="20", ncol=KORN)
        suk(d, 640 - 200 * q, 1320, 1.35, t, arms="point")
        bx = 380 + 120 * q if lose else 380 - 20 * math.sin(t * 6)
        ball(d, bx, 1300, 28)
        im = cinematic(im, light=(420, 1050)); d = ImageDraw.Draw(im)
        tag(d, 360, 280, "שריקת פתיחה", 64)
        clock(d, 760, 420, min(7, p * 8), r=95)
        if lose: tag(d, 360, 450, "הקפטן מאבד!", 70, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 400, 1100, shake=6 if 0.6 < p < 0.7 else 0, t=t)
    if k == 5:  # the goal – 10.8 seconds
        im = stadium(); d = ImageDraw.Draw(im)
        red_crowd(d, 13)
        goal(d, 80, 1000, 460, 1240)
        hit = p > 0.4
        q = ease(min(1, max(0, (p - 0.15) * 4)))
        plr(d, 270, 1230, 1.05, t, (40, 200, 230), arms="up", face="wow" if hit else "smile")  # keeper
        suk(d, 640, 1360, 1.4, t, arms="up" if hit else "point", face="wow" if hit else "smile")
        ball(d, 560 - q * 380, 1300 - q * 220 - math.sin(q * math.pi) * 100, 30)
        im = cinematic(im, light=(300, 1050), warm=(255, 230, 170)); d = ImageDraw.Draw(im)
        clock(d, 800, 330, 10.8 if hit else 9 + p * 4, r=85)
        if hit:
            big(d, 380, 330, "גול!", 190)
            if p > 0.6: tag(d, 380, 560, "10.8 שניות", 80, fill=RED, tcol=WHITE)
            if p > 0.8: tag(d, 380, 700, "שיא כל הזמנים", 60, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.15 * ease(max(0, p - 0.4) * 3), 300, 1100, shake=10 if 0.4 < p < 0.55 else 0, t=t)
    if k == 6:  # 3:2, his only goal, record still stands (2026: 65 s)
        im = stadium(); d = ImageDraw.Draw(im)
        suk(d, 300, 1330, 1.45, t, arms="up", face="smile")
        im = cinematic(im, light=(360, 1050)); d = ImageDraw.Draw(im)
        if p < 0.3:
            d.rounded_rectangle((150, 240, 930, 460), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
            d.text((540, 285), "סיום", font=F(36), fill=WHITE, anchor="mm")
            d.text((790, 330), "טורקיה", font=F(46), fill=(255, 190, 190), anchor="mm")
            d.text((290, 330), "קוריאה", font=F(46), fill=(255, 150, 150), anchor="mm")
            d.text((790, 410), "3", font=F(96), fill=GOLD, anchor="mm")
            d.text((290, 410), "2", font=F(96), fill=GOLD, anchor="mm")
            d.text((540, 410), ":", font=F(96), fill=GOLD, anchor="mm")
        elif p < 0.55:
            tag(d, 540, 320, "הגול היחיד שלו", 76, fill=RED, tcol=WHITE)
            tag(d, 540, 470, "בכל הטורניר", 60)
        else:
            tag(d, 540, 280, "מחזיק עד היום", 66, fill=GOLD, tcol=NAVY)
            d.rounded_rectangle((120, 380, 960, 720), radius=26, fill=(12, 12, 20), outline=GOLD, width=5)
            d.text((540, 460), "2002: 11 שניות", font=F(70), fill=GOLD, anchor="mm")
            q = ease(min(1, (p - 0.55) * 3))
            d.rectangle((180, 560, 180 + 120, 600), fill=GOLD)
            d.rectangle((180, 630, 180 + 660 * q, 670), fill=(200, 60, 70))
            if q > 0.9: tag(d, 540, 790, "2026: הכי מהיר = 65 שניות", 52, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 360, 1050, t=t)
    if k == 7:  # question + tomorrow teaser
        im = stadium(); d = ImageDraw.Draw(im)
        suk(d, 300, 1330, 1.4, t, arms="point")
        im = cinematic(im, light=(360, 1000)); d = ImageDraw.Draw(im)
        if p < 0.3:
            tag(d, 540, 300, "מחר: השוער שהבקיע", 58, fill=GOLD, tcol=NAVY)
            tag(d, 540, 430, "יותר מחלוצים", 58)
        else:
            tag(d, 540, 280, "מה יותר הזוי?", 72, fill=GOLD, tcol=NAVY)
            tag(d, 540, 430, "1 · גול אחרי 11 שניות", 54, fill=RED, tcol=WHITE)
            if p > 0.5: tag(d, 540, 560, "2 · 6 משחקים בלי גול", 54)
        return punch(im, 1 + 0.05 * ease(p), 360, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2.2), (2, 8), (3, 7), (4, 3), (4, 7.5), (5, 3), (5, 7.5), (6, 2), (6, 5), (6, 10)]
        starts = [0, 3, 13, 21, 29, 38, 49]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 2.6 if k == 1 else 10, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=62)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 58, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            if (k, lt) == (5, 7.5): im.save("/tmp/claude-0/f051_big.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save("/tmp/claude-0/f051.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "051.mp4"), ROOT, SUB_SIZE=62, TEMPO=1.25, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
