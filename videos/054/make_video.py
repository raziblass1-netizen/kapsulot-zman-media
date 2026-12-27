"""Video 054 (football, Doctor Roni, original soniox voice) – רוחריו סני, השוער שהבקיע 131 גולים (promised in 053).
Facts (Wikipedia 'Rogério Ceni' + 'List of goals scored by Rogério Ceni'; ESPN 29.10.2014; The National/Reuters 28.3.2011):
São Paulo 1993–2015 (22 years at one club). Began hitting dead balls as a young keeper in a crossbar challenge with Zetti (ESPN).
First goal 15.2.1997, União São João 0–2 São Paulo, direct free kick. 131 goals per the club count (129 per IFFHS):
69 penalties, 61 direct + 1 indirect free kicks. 100th goal 27.3.2011, São Paulo 2–1 Corinthians (Paulista derby),
free kick into the top corner. 2005 Club World Cup final: São Paulo 1–0 Liverpool (Ceni man of the match, Golden Ball).
20.4.2014 Guinness: most goals by a goalkeeper, most games for one club, most times captain. Brazil: 17 caps, 0 goals.
Teaser for next video: the new red-card record, 53 sent off in a Brazilian under-20 match (Nov 2026; verify, no violence detail)."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v053", os.path.join(ROOT, "videos", "053", "make_video.py"))
v053 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v053)
stadium, shadow, ball, tag, big, goal, shirt, mark, confetti = (v053.stadium, v053.shadow, v053.ball, v053.tag, v053.big,
                                                                v053.goal, v053.shirt, v053.mark, v053.confetti)

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "שוער. 131 גולים.",
    2: "22 שנה במועדון אחד",
    3: "1997: גול ראשון",
    4: "69 פנדלים · 62 חופשיות",
    5: "הגול ה-100 – בדרבי",
    6: "ליברפול, גינס... ונבחרת?",
    7: "1 גאון · 2 משוגע",
}
COVER = ("131", "גולים – של שוער!", "רוחריו סני", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
KIT = (250, 140, 30)                       # Ceni: orange keeper kit (illustration, no logos)
SPW, SPR, SPB = (250, 250, 250), (210, 30, 40), (20, 20, 25)   # São Paulo white with red/black band
COR, CORN = (25, 25, 30), (250, 250, 250)  # Corinthians black shirt, white number
LIV = (205, 25, 40)
BRA, BRAN = (250, 215, 30), (30, 120, 60)
OPP = (40, 120, 200)


def name_tag(d, x, y, name, s=1.0):
    f = F(int(30 * s)); w = d.textlength(name, font=f); yy = y - 280 * s
    d.rounded_rectangle((x - w / 2 - 14, yy - 24 * s, x + w / 2 + 14, yy + 24 * s), radius=14, fill=(15, 15, 25), outline=GOLD, width=3)
    d.text((x, yy), name, font=f, fill=GOLD, anchor="mm")


def ceni(d, x, y, s, t, arms="down", face="smile", name=True):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=KIT, hair="dark", arms=arms, face=face)
    d.text((x, y - 120 * s), "01", font=F(int(34 * s)), fill=(20, 20, 30), anchor="mm")
    for gx in (x - 52 * s, x + 52 * s):   # big white gloves
        gy = y - (235 if arms == "up" else 75) * s
        d.ellipse((gx - 16 * s, gy - 16 * s, gx + 16 * s, gy + 16 * s), fill=(245, 245, 245), outline=(60, 60, 70), width=2)
    if name: name_tag(d, x, y, "רוחריו סני", s)


def plr(d, x, y, s, t, col, num=None, ncol=WHITE, arms="down", face="smile"):
    shadow(d, x, y, s); person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def keeper(d, x, y, s, t, dive=0.0, col=(60, 170, 90)):
    shadow(d, x, y, s); person(d, x + dive * 50, y, s, t, body=col, hair="dark", arms="up", face="wow" if dive else "smile")


def flight(d, p, x0, y0, x1, y1, arc=160, r=24):
    q = ease(min(1, p)); ball(d, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - math.sin(q * math.pi) * arc, r)
    return q


def sp_shirt(d, x, y, q):
    shirt(d, x, y, q, SPW)
    d.rectangle((x - 50 * q, y - 20 * q, x + 50 * q, y - 2 * q), fill=SPR)
    d.rectangle((x - 50 * q, y - 2 * q, x + 50 * q, y + 12 * q), fill=SPB)
    d.rectangle((x - 50 * q, y + 12 * q, x + 50 * q, y + 28 * q), fill=SPR)


def kick_scene(t, p, label=None):
    """Ceni runs from his goal (right) and fires into the far goal (top-left)."""
    im = stadium(); d = ImageDraw.Draw(im)
    goal(d, 60, 760, 380, 990)
    keeper(d, 220, 990, 0.9, t, dive=ease(max(0, p - 0.5) * 3))
    ceni(d, 560 - ease(min(1, p * 2)) * 60, 1260, 1.3, t, arms="up" if p > 0.8 else "down", face="wow" if p > 0.8 else "smile")
    q = flight(d, max(0, p - 0.3) * 2, 480, 1230, 150, 800, arc=180)
    if q >= 1: mark(d, 220, 700, True, 0.9)
    return im


def make_cover(t=0.0):
    im = kick_scene(t, 1.0)
    return cover(cinematic(im, light=(400, 1000), warm=(255, 230, 170)), *COVER, top=420)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook
        im = cinematic(kick_scene(t, min(1, p * 1.3)), light=(400, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "שוער אחד", 90, fill=GOLD, tcol=NAVY)
        if p > 0.4: big(d, 540, 470, "131", 200); tag(d, 540, 620, "גולים!", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 400, 1000, shake=6 if 0.4 < p < 0.55 else 0, t=t)
    if k == 2:  # São Paulo, 22 years
        im = stadium(); d = ImageDraw.Draw(im)
        q = ease(min(1, p * 2))
        sp_shirt(d, 300, 880, 1.7 * (0.3 + 0.7 * q))
        ceni(d, 600, 1300, 1.3, t, arms="up" if p > 0.6 else "down")
        im = cinematic(im, light=(450, 950), warm=(255, 235, 200), strength=0.85); d = ImageDraw.Draw(im)
        tag(d, 540, 250, "סאו פאולו · ברזיל", 70)
        yrs = 1993 + int(22 * ease(min(1, p * 1.4)))
        big(d, 540, 460, str(yrs), 150)
        if p > 0.7: tag(d, 540, 620, "22 שנה – מועדון אחד", 60, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.05 * ease(p), 450, 950, t=t)
    if k == 3:  # crossbar challenge -> first free kick 1997
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 60, 760, 380, 990)
        if p < 0.45:
            pp = p / 0.45
            ceni(d, 540, 1260, 1.25, t)
            q = flight(d, pp * 1.3, 500, 1230, 220, 760, arc=200)
            if q >= 1: d.line((60, 760, 380, 760), fill=GOLD, width=14)   # crossbar ping
            im = cinematic(im, light=(400, 1000)); d = ImageDraw.Draw(im)
            tag(d, 540, 280, "תחרות: מי פוגע בקורה", 64)
        else:
            pp = (p - 0.45) / 0.55
            keeper(d, 220, 990, 0.9, t, dive=ease(max(0, pp - 0.5) * 3))
            for i in range(3): plr(d, 330 + i * 70, 1080, 0.85, t, OPP, arms="up")   # the wall
            ceni(d, 680, 1290, 1.25, t, arms="up" if pp > 0.8 else "down", face="wow" if pp > 0.8 else "smile")
            q = flight(d, max(0, pp - 0.15) * 1.6, 620, 1260, 130, 800, arc=330)
            if q >= 1: mark(d, 220, 700, True, 0.9)
            im = cinematic(im, light=(420, 1000)); d = ImageDraw.Draw(im)
            tag(d, 540, 280, "1997", 100, fill=GOLD, tcol=NAVY)
            if pp > 0.8: tag(d, 540, 440, "גול ראשון!", 90, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 400, 1000, shake=6 if 0.88 < p < 0.95 else 0, t=t)
    if k == 4:  # 69 penalties + 62 free kicks
        im = stadium(); d = ImageDraw.Draw(im)
        ceni(d, 560, 1300, 1.25, t, arms="up", face="wow" if p > 0.5 else "smile")
        n1 = int(69 * ease(min(1, p * 2))); n2 = int(62 * ease(max(0, min(1, (p - 0.35) * 2.2))))
        for i in range(min(n1, 30)): ball(d, 650 + (i % 6) * 46, 1000 - (i // 6) * 46, 20)
        for i in range(min(n2, 30)): ball(d, 90 + (i % 6) * 46, 1000 - (i // 6) * 46, 20)
        im = cinematic(im, light=(540, 1000)); d = ImageDraw.Draw(im)
        tag(d, 800, 380, f"{n1}", 110, fill=GOLD, tcol=NAVY); d.text((800, 500), "פנדלים", font=F(52), fill=WHITE, anchor="mm")
        if p > 0.35: tag(d, 280, 380, f"{n2}", 110, fill=GOLD, tcol=NAVY); d.text((280, 500), "חופשיות", font=F(52), fill=WHITE, anchor="mm")
        if p > 0.8: tag(d, 540, 230, "של שוער, אחי!", 70, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 540, 1000, t=t)
    if k == 5:  # 100th goal: derby vs Corinthians, top corner
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 60, 760, 380, 990)
        keeper(d, 250, 990, 0.9, t, dive=-ease(max(0, p - 0.6) * 3) * 0.6, col=(150, 150, 160))
        for i in range(4): plr(d, 300 + i * 66, 1090, 0.85, t, COR, num=str(4 + i), ncol=CORN, arms="up" if p > 0.4 else "down")
        ceni(d, 700, 1300, 1.25, t, arms="up" if p > 0.82 else "down", face="wow" if p > 0.82 else "smile")
        q = flight(d, max(0, p - 0.35) * 2.2, 640, 1270, 95, 790, arc=360)
        if q >= 1: d.ellipse((60, 740, 140, 820), outline=GOLD, width=8)   # the top corner
        im = cinematic(im, light=(380, 990)); d = ImageDraw.Draw(im)
        tag(d, 540, 230, "2011 · דרבי נגד קורינתיאנס", 54)
        if p > 0.82: big(d, 540, 430, "100", 190); tag(d, 540, 590, "לחיבור!", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.82) * 4), 380, 990, shake=10 if 0.82 < p < 0.92 else 0, t=t)
    if k == 6:  # 2005 beat Liverpool, Guinness, Brazil 0
        im = stadium(); d = ImageDraw.Draw(im)
        if p < 0.6:
            ceni(d, 520, 1290, 1.35, t, arms="up")
            plr(d, 260, 1220, 1.0, t, SPW, num="10", ncol=SPR, arms="up"); plr(d, 760, 1210, 0.95, t, SPW, num="9", ncol=SPR, arms="up")
            d.chord((450, 640, 590, 800), 0, 180, fill=GOLD); d.rectangle((450, 700, 590, 722), fill=GOLD)
            d.rectangle((510, 800, 530, 850), fill=GOLD); d.rectangle((480, 850, 560, 875), fill=GOLD)
            confetti(d, t)
            im = cinematic(im, light=(520, 950)); d = ImageDraw.Draw(im)
            if p < 0.33:
                tag(d, 540, 250, "2005 · אליפות העולם למועדונים", 50)
                tag(d, 540, 400, "1:0 על ליברפול", 76, fill=GOLD, tcol=NAVY)
            else:
                tag(d, 540, 280, "3 שיאי גינס", 96, fill=GOLD, tcol=NAVY)
        else:
            pp = (p - 0.6) / 0.4
            shirt(d, 330, 900, 1.6, BRA); d.text((330, 900), "ברזיל", font=F(40), fill=BRAN, anchor="mm")
            ceni(d, 620, 1300, 1.3, t, face="wow")
            im = cinematic(im, light=(450, 950)); d = ImageDraw.Draw(im)
            tag(d, 540, 250, "ובנבחרת ברזיל?", 76)
            if pp > 0.3: big(d, 540, 470, "0", 220); tag(d, 540, 630, "גולים", 70, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 480, 950, shake=6 if 0.68 < p < 0.75 else 0, t=t)
    if k == 7:  # tomorrow + 2-answer question
        im = kick_scene(t, 1.0)
        im = cinematic(im, light=(400, 1000)); d = ImageDraw.Draw(im)
        if p < 0.4:
            tag(d, 540, 280, "מחר:", 80, fill=GOLD, tcol=NAVY)
            d.rounded_rectangle((470, 380, 610, 560), radius=14, fill=RED, outline=WHITE, width=5)
            tag(d, 540, 640, "53 אדומים במשחק אחד", 58)
        else:
            tag(d, 540, 280, "שוער שבועט פנדלים?", 76, fill=RED, tcol=WHITE)
            tag(d, 540, 440, "1 גאון · 2 משוגע", 70, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.05 * ease(p), 400, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        durs = {1: 3.0, 2: 8.3, 3: 8.6, 4: 8.1, 5: 9.5, 6: 10.1, 7: 8.1}
        shots = [(1, 0.5), (1, 2.4), (2, 2), (2, 7), (3, 2), (3, 8), (4, 2), (4, 7.5), (5, 3), (5, 9), (6, 2), (6, 4.5), (6, 9), (7, 2), (7, 6)]
        st = [0]; [st.append(st[-1] + durs[k]) for k in range(1, 7)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], st[k - 1] + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, st[k - 1] + lt, 0.5, st, 28, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.paste(make_cover().resize((216, 384)), (7 * 216, 384)); o.save("/tmp/claude-0/f054.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "054.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
