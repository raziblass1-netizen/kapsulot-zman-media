"""Video 053 (football, Doctor Roni, original soniox voice, Israeli angle) – אבי כהן הבקיע לשני הצדדים במשחק האליפות של ליברפול.
Facts (liverpoolfc.com Bootroom 'Reds clinch twelfth title'; liverpoolfc.com 'Kop 10: Liverpool one-league-goal wonders';
11v11 'Liverpool v Aston Villa, 03 May 1980'; Wikipedia 'Avi Cohen'): Cohen joined Liverpool from Maccabi Tel Aviv in July
1979 (first Israeli to play in England). 3 May 1980, Anfield, 51,451: Liverpool needed the win to seal the 1979-80 title.
Johnson 1-0 early; Cohen own goal 1-1 in the first half; five minutes after the break Cohen came from left-back and fired
home Dalglish's pass, 2-1; Johnson 3-1; Blake own goal 4-1 -> 12th title (Paisley's fourth). Kop 10: he "scored only once
for Liverpool, but twice in the same game"."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v050", os.path.join(ROOT, "videos", "050", "make_video.py"))
v050 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v050)
stadium, shadow, ball, tag, big, goal, shirt = v050.stadium, v050.shadow, v050.ball, v050.tag, v050.big, v050.goal, v050.shirt

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גול לשני הצדדים?!",
    2: "הישראלי הראשון באנגליה",
    3: "ניצחון = אליפות",
    4: "גול עצמי. 1:1",
    5: "לרשת הנכונה! 2:1",
    6: "גול אחד בכל שער",
    7: "1 מתחבאים · 2 מבקיעים",
}
COVER = ("2", "שערים – שחקן אחד", "ישראלי בליברפול", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
LIV, LIVN = (205, 25, 40), (255, 255, 255)     # red shirt, white number (no logos)
AVL, AVLN = (125, 28, 60), (150, 200, 245)     # claret shirt, sky-blue number
MTA, MTAN = (250, 210, 40), (30, 70, 170)      # yellow shirt, blue number
KEEP = (40, 150, 70)


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None, ncol=(255, 215, 60), name=None):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")
    if name:
        f = F(int(30 * s)); w = d.textlength(name, font=f)
        yy = y - 280 * s
        d.rounded_rectangle((x - w / 2 - 14, yy - 24 * s, x + w / 2 + 14, yy + 24 * s), radius=14, fill=(15, 15, 25), outline=GOLD, width=3)
        d.text((x, yy), name, font=f, fill=GOLD, anchor="mm")


def board(d, liv, avl, top=None, y=260):
    """Hebrew order: home (Liverpool) on the right."""
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((780, y + 55), "ליברפול", font=F(44), fill=(255, 150, 150), anchor="mm")
    d.text((300, y + 55), "אסטון וילה", font=F(44), fill=(170, 210, 250), anchor="mm")
    d.text((540, y + 130), f"{avl} : {liv}", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(34), fill=WHITE, anchor="mm")


def mark(d, x, y, ok, s=1.0):
    r = 46 * s
    d.ellipse((x - r, y - r, x + r, y + r), fill=(40, 170, 80) if ok else RED, outline=WHITE, width=5)
    if ok: d.line((x - 22 * s, y, x - 6 * s, y + 18 * s, x + 24 * s, y - 18 * s), fill=WHITE, width=int(10 * s))
    else:
        d.line((x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s), fill=WHITE, width=int(10 * s))
        d.line((x - 20 * s, y + 20 * s, x + 20 * s, y - 20 * s), fill=WHITE, width=int(10 * s))


def keeper(d, x, y, s, t, dive=0.0):
    shadow(d, x, y, s)
    person(d, x + dive * 40, y, s, t, body=KEEP, hair="dark", arms="up", face="wow" if dive else "smile")


def two_goals(d, t, p, shots=2):
    """Cohen in the middle; one ball flies into the left goal (X), a second into the right goal (V)."""
    goal(d, 40, 820, 330, 1060)
    goal(d, 560, 820, 850, 1060)
    plr(d, 445, 1250, 1.3, t, LIV, arms="up" if p > 0.7 else "down", face="wow", num="3", ncol=LIVN, name="אבי כהן")
    q1 = ease(min(1, p * 2.2))
    ball(d, 440 - q1 * 255, 1150 - q1 * 210 - math.sin(q1 * math.pi) * 90, 26)
    if q1 >= 1: mark(d, 185, 760, False)
    if shots > 1 and p > 0.45:
        q2 = ease(min(1, (p - 0.45) * 2.6))
        ball(d, 450 + q2 * 255, 1150 - q2 * 210 - math.sin(q2 * math.pi) * 90, 26)
        if q2 >= 1: mark(d, 705, 760, True)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    two_goals(d, t, 1.0)
    return cover(cinematic(im, light=(445, 1000), warm=(255, 230, 170)), *COVER, top=420)


def confetti(d, t, n=60):
    for i in range(n):
        x = (i * 137 + t * 90 * (1 + i % 3)) % 1080
        y = (i * 211 + t * 260) % 1300 + 200
        c = [LIV, GOLD, WHITE][i % 3]
        d.rectangle((x, y, x + 14, y + 22), fill=c)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: one player, two goals
        im = stadium(); d = ImageDraw.Draw(im)
        two_goals(d, t, min(1, p * 1.25))
        im = cinematic(im, light=(445, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "ישראלי הבקיע", 96, fill=GOLD, tcol=NAVY)
        if p > 0.35: tag(d, 540, 460, "לשני הצדדים!", 90, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 445, 1000, shake=6 if 0.35 < p < 0.5 else 0, t=t)
    if k == 2:  # 1979: Maccabi Tel Aviv shirt -> Liverpool shirt
        im = stadium(); d = ImageDraw.Draw(im)
        q = ease(min(1, p * 1.6))
        shirt(d, 250, 900, 1.6, MTA)
        d.text((250, 900), "מכבי ת״א", font=F(40), fill=MTAN, anchor="mm")
        ax = 360 + q * 120
        d.line((360, 900, ax, 900), fill=GOLD, width=16)
        if q > 0.9: d.polygon([(ax + 40, 900), (ax, 870), (ax, 930)], fill=GOLD)
        if q > 0.4:
            shirt(d, 640, 900, 1.6 * min(1, (q - 0.4) * 2.5 + 0.2), LIV)
            d.text((640, 900), "ליברפול", font=F(40), fill=LIVN, anchor="mm")
        plr(d, 330, 1330, 1.25, t, LIV if p > 0.5 else MTA, arms="up" if p > 0.5 else "down", num="3",
            ncol=LIVN if p > 0.5 else MTAN, name="אבי כהן")
        im = cinematic(im, light=(460, 950), warm=(255, 235, 200), strength=0.8); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "1979", 100, fill=GOLD, tcol=NAVY)
        if p > 0.6: tag(d, 540, 450, "הישראלי הראשון באנגליה", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 460, 900, t=t)
    if k == 3:  # Anfield packed, title on the line, Johnson 1-0
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 70, 860, 400, 1100)
        keeper(d, 240, 1100, 1.0, t, dive=ease(max(0, p - 0.55) * 3))
        plr(d, 620, 1260, 1.3, t, LIV, arms="up" if p > 0.7 else "down", num="8", ncol=LIVN)
        if p > 0.5:
            q = ease(min(1, (p - 0.5) * 3)); ball(d, 600 - q * 380, 1220 - q * 230, 26)
        else: ball(d, 560, 1240, 26)
        im = cinematic(im, light=(420, 980)); d = ImageDraw.Draw(im)
        tag(d, 540, 200, "3.5.1980 · אנפילד", 58)
        board(d, 1 if p > 0.7 else 0, 0, top="ניצחון = אליפות", y=300)
        if p > 0.7: tag(d, 540, 590, "1:0 ליברפול", 76, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.06 * ease(p), 420, 980, shake=6 if 0.7 < p < 0.8 else 0, t=t)
    if k == 4:  # own goal 1-1
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 70, 860, 400, 1100)
        keeper(d, 330, 1100, 1.0, t, dive=0)
        plr(d, 520, 1230, 1.25, t, LIV, arms="up" if p > 0.5 else "down", face="wow" if p > 0.45 else "smile", num="3", ncol=LIVN, name="אבי כהן")
        plr(d, 760, 1180, 1.0, t, AVL, num="9", ncol=AVLN)
        q = ease(min(1, p * 1.8))
        bx, by = 720 - q * 560, 1100 - q * 120 + (40 if q > 0.4 else 0)
        ball(d, bx, by, 26)
        im = cinematic(im, light=(380, 980)); d = ImageDraw.Draw(im)
        if p > 0.5:
            tag(d, 540, 300, "גול עצמי!", 120, fill=RED, tcol=WHITE)
            board(d, 1, 1, y=460)
        else:
            tag(d, 540, 300, "ואז...", 100)
        return punch(im, 1 + 0.15 * ease(max(0, p - 0.5) * 3), 380, 980, shake=10 if 0.5 < p < 0.65 else 0, t=t)
    if k == 5:  # Dalglish pass, Cohen scores at the right end 2-1
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 70, 860, 400, 1100)
        keeper(d, 240, 1100, 1.0, t, dive=ease(max(0, p - 0.5) * 3))
        plr(d, 800, 1150, 0.95, t, LIV, arms="point", num="7", ncol=LIVN, name="דלגליש")
        plr(d, 560, 1270, 1.3, t, LIV, arms="up" if p > 0.72 else "down", face="wow", num="3", ncol=LIVN, name="אבי כהן")
        if p < 0.4:
            q = ease(p / 0.4); ball(d, 780 - q * 180, 1140 + q * 100, 26)
        else:
            q = ease(min(1, (p - 0.4) * 3)); ball(d, 600 - q * 400, 1240 - q * 250, 26)
        im = cinematic(im, light=(400, 980)); d = ImageDraw.Draw(im)
        tag(d, 540, 200, "אחרי ההפסקה", 56)
        if p > 0.65:
            tag(d, 540, 350, "גוווול!", 120, fill=GOLD, tcol=NAVY)
            board(d, 2, 1, y=500)
        return punch(im, 1 + 0.14 * ease(max(0, p - 0.65) * 3), 400, 980, shake=10 if 0.65 < p < 0.8 else 0, t=t)
    if k == 6:  # 4-1, champions; the only goal
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 230, 1250, 1.2, t, LIV, arms="up", num="8", ncol=LIVN)
        plr(d, 470, 1290, 1.4, t, LIV, arms="up", num="3", ncol=LIVN, name="אבי כהן")
        plr(d, 690, 1230, 1.1, t, LIV, arms="up", num="7", ncol=LIVN)
        d.chord((400, 640, 540, 800), 0, 180, fill=GOLD)          # trophy cup
        d.rectangle((400, 700, 540, 722), fill=GOLD)
        d.arc((372, 690, 420, 760), 90, 270, fill=GOLD, width=10); d.arc((520, 690, 568, 760), 270, 90, fill=GOLD, width=10)
        d.rectangle((460, 800, 480, 850), fill=GOLD); d.rectangle((430, 850, 510, 875), fill=GOLD)
        confetti(d, t)
        im = cinematic(im, light=(470, 950)); d = ImageDraw.Draw(im)
        if p < 0.4:
            tag(d, 540, 290, "אלופה!", 120, fill=GOLD, tcol=NAVY)
            board(d, 4, 1, y=440)
        else:
            tag(d, 540, 280, "הגול היחיד שלו בליברפול", 58)
            big(d, 540, 500, "1+1", 190)
            mark(d, 340, 650, False, 0.9); mark(d, 740, 650, True, 0.9)
        return punch(im, 1 + 0.06 * ease(p), 470, 950, t=t)
    if k == 7:  # tomorrow + 2-answer question
        im = stadium(); d = ImageDraw.Draw(im)
        two_goals(d, t, 1.0)
        im = cinematic(im, light=(445, 1000)); d = ImageDraw.Draw(im)
        if p < 0.35:
            tag(d, 540, 290, "מחר:", 80, fill=GOLD, tcol=NAVY)
            tag(d, 540, 440, "השוער שהבקיע 100+ גולים", 60)
        else:
            tag(d, 540, 290, "אחרי גול עצמי?", 86, fill=RED, tcol=WHITE)
            tag(d, 540, 450, "1 מתחבאים · 2 מבקיעים", 62)
        return punch(im, 1 + 0.05 * ease(p), 445, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.5), (1, 1.8), (2, 2), (2, 8), (3, 3), (3, 8), (4, 2), (4, 6), (5, 3), (5, 7), (6, 2), (6, 6), (7, 2), (7, 6)]
        durs = {1: 2.4, 2: 10.9, 3: 9.9, 4: 9.4, 5: 9.0, 6: 8.2, 7: 9.3}
        st = [0]; [st.append(st[-1] + durs[k]) for k in range(1, 7)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], st[k - 1] + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, st[k - 1] + lt, 0.5, st, 28, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.paste(make_cover().resize((216, 384)), (7 * 216, 384)); o.save("/tmp/claude-0/f053.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "053.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
