"""Video 056 (football short, Doctor Roni, original soniox voice) – סאם ברטרם, השוער שנשאר לבד בערפל.
Facts (Wikipedia 'Sam_Bartram' + his autobiography quoted there; Snopes 'Is This Soccer Goalkeeper Lost in the Fog?' 2019,
citing ESPN and a 27.12.1937 AP report; Gulf News 25.12.2025): 25 December 1937, Chelsea v Charlton Athletic at Stamford
Bridge, London. Thick fog; with the score 1–1 the referee abandoned the game in the 61st minute. Charlton goalkeeper Sam
Bartram did not hear/see it and stayed in his goal, thinking Charlton were attacking, for about a quarter of an hour, until
a policeman found him: "The game was stopped a quarter of an hour ago. The field's completely empty." In the dressing room
his team-mates, already dressed, were "convulsed with laughter". (Viral photo is Jack Kelsey 1954 – not used.)"""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v050", os.path.join(ROOT, "videos", "050", "make_video.py"))
v050 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v050)
stadium, shadow, ball, tag, big, goal = v050.stadium, v050.shadow, v050.ball, v050.tag, v050.big, v050.goal

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "לבד בשער – והמשחק נגמר",
    2: "צ'לסי נגד צ'רלטון, 1937",
    3: "כולם הלכו... חוץ ממנו",
    4: "\"המשחק נגמר מזמן!\"",
    5: "הייתם נשארים? כן או לא",
}
COVER = ("15 דקות", "לבד בשער, בתוך ערפל", "והמשחק כבר נגמר!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
CHE, CHEN = (30, 70, 190), (255, 255, 255)     # blue shirts (team colours, no logos)
CHA, CHAN = (205, 30, 45), (255, 255, 255)     # red shirts
GK = (40, 150, 90)                              # keeper's green jersey
REF = (25, 25, 30)
COP = (20, 30, 70)


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None, ncol=(255, 215, 60)):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def keeper(d, x, y, s, t, face="smile", arms="down"):
    plr(d, x, y, s, t, GK, arms=arms, face=face, num="1", ncol=(255, 230, 120))
    d.pieslice((x - 26 * s, y - 252 * s, x + 26 * s, y - 206 * s), 180, 360, fill=(30, 30, 35))  # flat cap


def policeman(d, x, y, s, t, arms="point"):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=COP, hair="none", arms=arms, face="wow")
    hx, hy = x, y - 232 * s  # tall London helmet
    d.ellipse((hx - 30 * s, hy - 52 * s, hx + 30 * s, hy + 12 * s), fill=COP)
    d.rectangle((hx - 34 * s, hy, hx + 34 * s, hy + 10 * s), fill=COP)
    d.ellipse((hx - 7 * s, hy - 28 * s, hx + 7 * s, hy - 14 * s), fill=(220, 200, 120))


def board(d, top, y=260):
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((780, y + 55), "צ'לסי", font=F(44), fill=(170, 200, 255), anchor="mm")
    d.text((300, y + 55), "צ'רלטון", font=F(44), fill=(255, 170, 170), anchor="mm")
    d.text((540, y + 130), "1 : 1", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(36), fill=WHITE, anchor="mm")


def fog(im, k=0.6, t=0.0, seed=3):
    """Drifting grey-white fog, thicker towards the top/back. k 0..1."""
    w, h = im.size
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    wave = 0.5 + 0.25 * np.sin(xx * 7 + t * 0.6 + seed) * np.cos(yy * 5 - t * 0.4) + 0.25 * np.sin(xx * 3 - t * 0.3 + yy * 9)
    dens = np.clip(k * (0.55 + 0.45 * (1 - yy)) * (0.7 + 0.5 * wave), 0, 0.92)
    a = np.asarray(im).astype(np.float32)
    col = np.array([205, 210, 215], np.float32)
    out = a * (1 - dens[..., None]) + col * dens[..., None]
    return Image.fromarray(out.astype(np.uint8))


def goal_scene(d, t, s=1.35, x=420, face="smile", arms="down"):
    goal(d, 150, 830, 700, 1110)
    keeper(d, x, 1250, s, t, face=face, arms=arms)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    goal_scene(d, t, 1.6, 420, face="smile")
    im = fog(im, 0.62, t)
    return cover(cinematic(im, light=(420, 1050), warm=(255, 235, 200)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: alone in goal, fog, the match is over
        im = stadium(); d = ImageDraw.Draw(im)
        goal_scene(d, t, 1.45, 420)
        im = cinematic(fog(im, 0.55 + 0.1 * p, t), light=(420, 1050)); d = ImageDraw.Draw(im)
        tag(d, 540, 320, "לבד בשער", 110, fill=GOLD, tcol=NAVY)
        if p > 0.45: tag(d, 540, 500, "והמשחק נגמר!", 86, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 420, 1000, shake=6 if 0.45 < p < 0.6 else 0, t=t)
    if k == 2:  # Christmas 1937, Chelsea v Charlton, fog rolls in
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 250, 1240, 1.3, t, CHA, arms="down", num="9", ncol=CHAN)
        plr(d, 620, 1240, 1.3, t, CHE, arms="up" if p > 0.3 else "down", num="7", ncol=CHEN)
        ball(d, 440 + 40 * math.sin(t * 2), 1220, 28)
        im = cinematic(fog(im, 0.1 + 0.7 * ease(p), t), light=(460, 950), warm=(255, 235, 200), strength=0.75)
        d = ImageDraw.Draw(im)
        tag(d, 540, 250, "חג המולד, 1937", 64)
        board(d, "לונדון", y=370)
        if p > 0.6: tag(d, 540, 690, "ערפל כבד!", 90, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 460, 900, t=t)
    if k == 3:  # minute 61, whistle, everybody leaves – except the keeper
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 70, 860, 430, 1090)
        keeper(d, 250, 1220, 1.05, t)
        q = ease(min(1, max(0, p - 0.2) * 1.6))
        blow = p < 0.35
        shadow(d, 640, 1230, 1.15)
        person(d, 640 + 500 * q, 1230, 1.15, t, body=REF, hair="none", arms="point" if blow else "down", face="smile")
        for i, (x0, col, n) in enumerate([(520, CHE, "7"), (720, CHA, "9"), (820, CHE, "4"), (600, CHA, "8")]):
            plr(d, x0 + 600 * q + 30 * i * q, 1260 + 20 * (i % 2), 0.95, t, col, num=n, ncol=WHITE)
        im = cinematic(fog(im, 0.7, t), light=(320, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "דקה 61 – עוצרים!", 72)
        if p > 0.6: tag(d, 540, 470, "חוץ מהשוער", 96, fill=RED, tcol=WHITE)
        zoom = 1 + 0.18 * ease(max(0, p - 0.6) * 2.5)
        return punch(im, zoom, 300, 1000, shake=6 if 0.6 < p < 0.7 else 0, t=t)
    if k == 4:  # 15 minutes alone, policeman arrives (twist punch)
        im = stadium(); d = ImageDraw.Draw(im)
        goal_scene(d, t, 1.3, 330, face="wow" if p > 0.6 else "smile", arms="down")
        if p > 0.45:
            q = ease(min(1, (p - 0.45) * 3))
            policeman(d, 960 - 360 * q, 1250, 1.3, t)
        im = cinematic(fog(im, 0.82, t), light=(420, 1000)); d = ImageDraw.Draw(im)
        mins = int(1 + 14 * ease(min(1, p * 1.8)))
        big(d, 540, 330, f"{mins} דק׳", 150)
        if p > 0.65: tag(d, 540, 540, "\"נגמר מזמן!\"", 100, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.16 * ease(max(0, p - 0.65) * 3), 450, 1000, shake=10 if 0.65 < p < 0.78 else 0, t=t)
    if k == 5:  # team-mates laughing + question
        im = stadium(); d = ImageDraw.Draw(im)
        keeper(d, 230, 1250, 1.3, t, face="wow")
        plr(d, 470, 1250, 1.2, t, CHA, arms="up", face="smile", num="9", ncol=CHAN)
        plr(d, 660, 1250, 1.2, t, CHA, arms="up", face="smile", num="8", ncol=CHAN)
        im = cinematic(fog(im, 0.35, t), light=(440, 1000)); d = ImageDraw.Draw(im)
        if p < 0.4:
            tag(d, 540, 320, "חה חה חה!", 110, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 320, "הייתם נשארים?", 92, fill=GOLD, tcol=NAVY)
            tag(d, 540, 500, "כן או לא?", 76)
            if p > 0.7: tag(d, 540, 660, "הבא: ישראל במונדיאל", 54, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 440, 950, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2.2), (2, 2), (2, 7), (3, 2), (3, 7), (4, 3), (4, 8), (5, 2), (5, 9)]
        durs = {1: 2.9, 2: 8.5, 3: 8.9, 4: 9.5, 5: 11.0}
        starts = [0, 2.6, 10.8, 19.4, 28.6]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = "/tmp/claude-0/-home-claude-kapsulot-zman-media/d4a8c58f-515f-5537-8d30-585cba87f887/scratchpad"
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 40, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f056_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (4 * 216, 384)); o.save(f"{sp}/f056.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "056.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
