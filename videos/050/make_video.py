"""Video 050 (football, Doctor Roni, original soniox voice) – ישראל כמעט עלתה למונדיאל 1958 בלי לשחק, ומזה נולד הגול הראשון של פלה.
Facts (Wikipedia '1958 FIFA World Cup qualification (AFC/CAF–UEFA play-off)', FAW 'Jimmy Murphy and the Cymru 1958 FIFA
World Cup story', UEFA 'Snap shot: Wales qualify for 1958 World Cup'): in the AFC/CAF zone Israel's opponents (Turkey,
Indonesia, Egypt via Sudan, Sudan) all withdrew -> Israel zone winner without playing. FIFA: no team except holders/hosts
may qualify without playing -> play-off vs a group runner-up chosen by lot (Dec 1957). Belgium drawn first, declined;
redraw -> Wales (2nd behind Czechoslovakia). 15.1.1958 Ramat Gan 0–2 (Allchurch, Bowen); 5.2.1958 Ninian Park, Cardiff
2–0 (Allchurch, Jones). Wales at Sweden 1958 reached the quarter-final, lost 1–0 to Brazil – goal by Pelé (17), the first
of his World Cup goals. Wales did not qualify again until 2022. Narration keeps the withdrawals neutral (no reasons)."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v048", os.path.join(ROOT, "videos", "048", "make_video.py"))
v048 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v048)
stadium, shadow, ball, tag, big = v048.stadium, v048.shadow, v048.ball, v048.tag, v048.big

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "בלי לשחק בכלל?",
    2: "מוקדמות 1957",
    3: "כולן פרשו",
    4: "בלגיה: לא תודה",
    5: "ויילס: 0:2 ועוד 0:2",
    6: "הגול של פלה",
    7: "כן או לא?",
}
COVER = ("0", "משחקים – וישראל ראשונה", "בדרך למונדיאל", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
ISR = (245, 248, 255)   # white shirt, blue number (team colours, no logos)
ISRN = (30, 80, 200)
WAL = (210, 30, 45)
BRA = (250, 215, 30)
GREY = (90, 92, 105)


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None, ncol=(255, 215, 60)):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def board(d, a, b, na, nb, sa, sb, top=None, y=260):
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((300, y + 55), na, font=F(44), fill=(190, 210, 255), anchor="mm")
    d.text((780, y + 55), nb, font=F(44), fill=(255, 170, 170), anchor="mm")
    d.text((540, y + 130), f"{b} : {a}", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(36), fill=WHITE, anchor="mm")


def shirt(d, x, y, q, col, cross=0.0):
    d.polygon([(x - 60 * q, y - 70 * q), (x + 60 * q, y - 70 * q), (x + 80 * q, y - 30 * q), (x + 50 * q, y - 20 * q),
               (x + 50 * q, y + 80 * q), (x - 50 * q, y + 80 * q), (x - 50 * q, y - 20 * q), (x - 80 * q, y - 30 * q)],
              fill=col, outline=(255, 255, 255))
    if cross > 0:
        c = cross
        d.line((x - 70 * q, y - 70 * q, x - 70 * q + 140 * q * c, y - 70 * q + 150 * q * c), fill=RED, width=14)
        if c > 0.5:
            c2 = (c - 0.5) * 2
            d.line((x + 70 * q, y - 70 * q, x + 70 * q - 140 * q * c2, y - 70 * q + 150 * q * c2), fill=RED, width=14)


def goal(d, x0, y0, x1, y1):
    d.rectangle((x0, y0, x1, y1), fill=(30, 90, 45))
    for gx in range(int(x0), int(x1), 22): d.line((gx, y0, gx, y1), fill=(200, 205, 210), width=2)
    for gy in range(int(y0), int(y1), 22): d.line((x0, gy, x1, gy), fill=(200, 205, 210), width=2)
    d.rectangle((x0, y0, x1, y1), outline=(250, 250, 250), width=10)


def alone(d, t, s=1.5, x=330):
    """Israeli player alone on the pitch, waiting for an opponent who never comes."""
    plr(d, x, 1320, s, t, ISR, arms="up", num="10", ncol=ISRN)
    ball(d, x + 150, 1300, 30)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    alone(d, t, 1.8, 420)
    return cover(cinematic(im, light=(420, 1100), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: alone on the pitch, 0 games
        im = stadium(); d = ImageDraw.Draw(im)
        alone(d, t)
        big(d, 540, 300, "0", 260)
        tag(d, 540, 500, "משחקים", 70, fill=RED, tcol=WHITE)
        if p > 0.45: tag(d, 540, 640, "ישראל – למונדיאל?", 62, fill=GOLD, tcol=NAVY)
        return punch(cinematic(im, light=(380, 1100)), 1 + 0.08 * ease(p), 380, 1100, t=t)
    if k == 2:  # 1957: first opponent walks off
        im = stadium(); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "מוקדמות 1957", 66)
        plr(d, 280, 1320, 1.4, t, ISR, arms="down", num="10", ncol=ISRN)
        q = ease(max(0, (p - 0.35) * 1.8))
        plr(d, 620 + 300 * q, 1290 - 60 * q, 1.3 - 0.4 * q, t, GREY, arms="down", num="?")
        ball(d, 450, 1310, 28)
        if p > 0.55: tag(d, 540, 460, "פורשת!", 100, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(420, 1050), warm=(255, 235, 200), strength=0.8)
        return punch(im, 1 + 0.05 * ease(p), 420, 1050, t=t)
    if k == 3:  # 4 opponents crossed out, Israel first place
        im = stadium(False); d = ImageDraw.Draw(im)
        for i in range(4):
            x = 170 + i * 245; y = 640 + (i % 2) * 50
            c = ease(min(1, max(0, (p - i * 0.15) * 4)))
            shirt(d, x, y, 1.3, (110 + i * 25, 115, 130 - i * 10), cross=c)
        plr(d, 330, 1320, 1.4, t, ISR, arms="up", face="wow", num="10", ncol=ISRN)
        tag(d, 540, 290, "4 יריבות · 0 משחקים", 60, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(400, 1000), warm=(255, 235, 200), strength=0.7); d = ImageDraw.Draw(im)
        if p > 0.7: tag(d, 540, 900, "מקום ראשון!", 84, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.1 * ease(max(0, p - 0.7) * 3), 540, 900, shake=6 if 0.7 < p < 0.8 else 0, t=t)
    if k == 4:  # FIFA lottery: Belgium drawn – "no thanks"
        im = stadium(); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "פיפ\"א: חייבים לשחק", 60, fill=RED, tcol=WHITE)
        # glass lottery bowl with balls
        cx, cy = 400, 900
        d.ellipse((cx - 210, cy - 190, cx + 210, cy + 190), fill=(60, 80, 110), outline=(220, 235, 255), width=8)
        rnd = np.random.RandomState(5)
        for i in range(9):
            a = t * 2.5 + i * 0.7
            bx = cx + math.cos(a + i) * (60 + rnd.randint(0, 90)); by = cy + 40 + math.sin(a * 1.3 + i) * (50 + rnd.randint(0, 60))
            d.ellipse((bx - 32, by - 32, bx + 32, by + 32), fill=(240, 240, 245), outline=(40, 40, 50), width=3)
        d.rectangle((cx - 40, cy + 185, cx + 40, cy + 300), fill=(70, 70, 85))
        if p > 0.3:
            q = ease(min(1, (p - 0.3) * 3))
            by = cy - 200 - 220 * q
            d.ellipse((cx - 70, by - 70, cx + 70, by + 70), fill=GOLD, outline=(120, 80, 10), width=6)
            d.text((cx, by), "בלגיה", font=F(40), fill=NAVY, anchor="mm")
        if p > 0.62: bubble(d, 640, 1050, "לא תודה!", 1.0, col=WHITE)
        im = cinematic(im, light=(400, 900))
        return punch(im, 1 + 0.06 * ease(p), 400, 800, shake=5 if 0.62 < p < 0.72 else 0, t=t)
    if k == 5:  # Wales drawn; 0:2 in Ramat Gan, 0:2 in Cardiff
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 270, 1320, 1.35, t, ISR, arms="down", face="wow", num="10", ncol=ISRN)
        plr(d, 620, 1300, 1.4, t, WAL, arms="up", face="smile", num="9", ncol=WHITE)
        im = cinematic(im, light=(460, 1000)); d = ImageDraw.Draw(im)
        if p < 0.25:
            tag(d, 540, 340, "יוצאת: ויילס", 90, fill=WAL, tcol=WHITE)
        elif p < 0.62:
            board(d, 0, 2, "ישראל", "ויילס", 0, 2, top="רמת גן, 1958")
        else:
            board(d, 0, 2, "ישראל", "ויילס", 0, 2, top="קרדיף")
            tag(d, 540, 560, "ויילס במונדיאל", 70, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.05 * ease(p), 460, 1000, shake=5 if 0.25 < p < 0.32 or 0.62 < p < 0.69 else 0, t=t)
    if k == 6:  # Sweden 1958, quarter-final: 17-year-old in yellow scores vs Wales
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 90, 860, 470, 1120)
        hit = p > 0.5
        plr(d, 300 + (70 if hit else 0) * ease(min(1, (p - 0.5) * 4)) if hit else 300, 1180, 1.1, t, WAL, arms="up", face="wow" if hit else "smile")
        plr(d, 640, 1230, 1.3, t, BRA, arms="up" if hit else "point", face="smile", num="10", ncol=(30, 110, 60))
        q = ease(min(1, max(0, (p - 0.2) * 3.3)))
        ball(d, 590 - q * 400, 1180 - q * 220 - math.sin(q * math.pi) * 120, 30)
        im = cinematic(im, light=(380, 1000), warm=(255, 230, 170)); d = ImageDraw.Draw(im)
        tag(d, 540, 290, "רבע גמר, שוודיה 1958", 56)
        if hit:
            tag(d, 540, 450, "בן 17 – גול ראשון", 70, fill=RED, tcol=WHITE)
            if p > 0.75: big(d, 540, 650, "פלה", 170)
        return punch(im, 1 + 0.15 * ease(max(0, p - 0.5) * 3), 380, 980, shake=9 if 0.5 < p < 0.65 else 0, t=t)
    if k == 7:  # question + tomorrow teaser
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 280, 1320, 1.4, t, ISR, arms="point", num="10", ncol=ISRN)
        plr(d, 620, 1300, 1.3, t, BRA, arms="up", num="10", ncol=(30, 110, 60))
        im = cinematic(im, light=(460, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 290, "מגיע לישראל קרדיט?", 70, fill=GOLD, tcol=NAVY)
        tag(d, 540, 450, "כן או לא?", 66, fill=RED, tcol=WHITE)
        if p > 0.6: tag(d, 540, 620, "מחר: השער הכי מהיר במונדיאל", 46)
        return punch(im, 1 + 0.05 * ease(p), 460, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2), (2, 7), (3, 4), (3, 8.5), (4, 8), (5, 2), (5, 8), (6, 6), (6, 9), (7, 8)]
        starts = [0, 3, 12, 21, 31, 40, 49]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, 3.0 if k == 1 else 10, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=62)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 58, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            if k == 6 and lt == 9: im.save("/tmp/claude-0/f050_big.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save("/tmp/claude-0/f050.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "050.mp4"), ROOT, SUB_SIZE=62, TEMPO=1.18, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
