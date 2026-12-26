"""Video 049 (football short, Doctor Roni, original soniox voice) – ברבדוס נגד גרנדה 1994: גול עצמי בכוונה.
Facts (Wikipedia 'Barbados 4–2 Grenada', Planet Football): 27.1.1994, Barbados National Stadium, 1994 Caribbean Cup
qualifying; Barbados needed to win by 2; organisers' rule: a golden goal in extra time counted as two goals;
Grenada scored at 83' (2–1); at 87' Barbados defender Terry Sealey scored a deliberate own goal (2–2); for the last
minutes Grenada tried to score in either net and Barbados defended both; Trevor Thorne's golden goal in extra time
-> 4–2, Barbados qualified. Grenada coach James Clarkson: "I feel cheated." FIFA: no rule broken."""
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
    1: "גול עצמי בכוונה!",
    2: "גול זהב = שני שערים",
    3: "בועטים לשער של עצמם",
    4: "שומרים על שני השערים",
    5: "מי צדק? 1 או 2",
}
COVER = ("2:2", "ברבדוס בעטה לשער של עצמה", "בכוונה – כדי לנצח", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
BAR = (40, 80, 205)    # Barbados-ish blue (no logos)
GRE = (215, 40, 45)    # Grenada-ish red


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=(255, 215, 60), anchor="mm")


def goal(d, x0, y0, x1, y1):
    d.rectangle((x0, y0, x1, y1), fill=(30, 90, 45))
    for gx in range(int(x0), int(x1), 22): d.line((gx, y0, gx, y1), fill=(200, 205, 210), width=2)
    for gy in range(int(y0), int(y1), 22): d.line((x0, gy, x1, gy), fill=(200, 205, 210), width=2)
    d.rectangle((x0, y0, x1, y1), outline=(250, 250, 250), width=10)


def board(d, a, b, minute=None, y=250):
    d.rounded_rectangle((170, y, 910, y + 190), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((300, y + 50), "ברבדוס", font=F(42), fill=(170, 200, 255), anchor="mm")
    d.text((780, y + 50), "גרנדה", font=F(42), fill=(255, 170, 170), anchor="mm")
    d.text((540, y + 120), f"{a} : {b}", font=F(100), fill=GOLD, anchor="mm")
    if minute: d.text((540, y + 40), minute, font=F(40), fill=WHITE, anchor="mm")


def own_goal_shot(d, p, t, keeper_face="wow"):
    """Barbados player at right kicks into his own goal at left; his keeper (same shirt) dives the wrong way."""
    goal(d, 90, 860, 470, 1120)
    kx = 300 + 60 * ease(p)
    plr(d, kx, 1180, 1.15, t, BAR, arms="up", face=keeper_face)
    plr(d, 700, 1260, 1.35, t, BAR, arms="point", face="smile", num="4")
    q = ease(min(1, p * 1.6))
    bx, by = 640 - q * 420, 1200 - q * 190 - math.sin(q * math.pi) * 120
    ball(d, bx, by, 30)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    own_goal_shot(d, 0.75, t)
    return cover(cinematic(im, light=(400, 1000), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: own goal on purpose
        im = stadium(); d = ImageDraw.Draw(im)
        own_goal_shot(d, min(1, p * 1.4), t)
        tag(d, 540, 320, "גול עצמי", 110, fill=RED, tcol=WHITE)
        if p > 0.45: tag(d, 540, 500, "בכוונה!", 90, fill=GOLD, tcol=NAVY)
        im = cinematic(im, light=(380, 1000))
        return punch(im, 1 + 0.08 * ease(p), 380, 1000, shake=6 if 0.45 < p < 0.6 else 0, t=t)
    if k == 2:  # the rule: need +2, golden goal = 2
        im = stadium(); d = ImageDraw.Draw(im)
        tag(d, 540, 270, "גביע הקריביים 1994", 54)
        plr(d, 280, 1250, 1.4, t, BAR, arms="up", face="wow", num="4")
        plr(d, 640, 1250, 1.4, t, GRE, arms="down", face="smile", num="9")
        if p < 0.5:
            tag(d, 540, 420, "ברבדוס חייבת", 66)
            big(d, 540, 640, "+2", 230)
        else:
            q = ease((p - 0.5) * 3)
            r = int(40 + 30 * q)
            d.ellipse((330 - r, 640 - r, 330 + r, 640 + r), fill=GOLD, outline=(120, 80, 10), width=5)
            d.regular_polygon((330, 640, r * 0.38), 5, fill=(120, 80, 10))
            big(d, 640, 640, "= 2", 200)
            tag(d, 540, 420, "גול זהב בהארכה", 66, fill=RED, tcol=WHITE)
        return cinematic(im, light=(460, 900), warm=(255, 235, 200), strength=0.7)
    if k == 3:  # 87': 2:1 is not enough -> own goal -> 2:2 (twist punch)
        im = stadium(); d = ImageDraw.Draw(im)
        hit = p > 0.5
        own_goal_shot(d, max(0, (p - 0.15) * 1.6), t)
        im = cinematic(im, light=(380, 1000)); d = ImageDraw.Draw(im)
        board(d, 2, 2 if hit else 1, "דקה 87", y=280)
        if hit: tag(d, 540, 560, "לשער של עצמם!", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.16 * ease(max(0, p - 0.5) * 3), 380, 980, shake=9 if 0.5 < p < 0.65 else 0, t=t)
    if k == 4:  # madness: Grenada attacks BOTH goals, Barbados defends both
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 40, 830, 250, 1080); goal(d, 760, 830, 970, 1080)
        sway = math.sin(t * 5) * 40
        ball(d, 505 + sway * 3, 1150, 30)
        plr(d, 170, 1230, 1.0, t, BAR, arms="up", face="wow")
        plr(d, 860, 1230, 1.0, t, BAR, arms="up", face="wow")
        plr(d, 380 + sway, 1250, 1.1, t, GRE, arms="point")
        plr(d, 640 - sway, 1250, 1.1, t, GRE, arms="point")
        d.line((330, 1060, 230, 980), fill=GOLD, width=12); d.line((700, 1060, 780, 980), fill=GOLD, width=12)
        im = cinematic(im, light=(540, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "תוקפים את שני השערים", 60, fill=RED, tcol=WHITE)
        if p > 0.55: board(d, 2, 2, "3 דקות של טירוף", y=430)
        return punch(im, 1 + 0.05 * math.sin(t * 3) ** 2, 540, 1000, t=t)
    if k == 5:  # golden goal 4:2, question
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 300, 1250, 1.4, t, BAR, arms="up", face="smile", num="4")
        plr(d, 640, 1250, 1.3, t, GRE, arms="down", face="wow", num="9")
        im = cinematic(im, light=(460, 900)); d = ImageDraw.Draw(im)
        board(d, 4, 2, "הארכה – גול זהב", y=280)
        if p > 0.35:
            tag(d, 540, 600, "מי צדק?", 90, fill=GOLD, tcol=NAVY)
            tag(d, 540, 760, "1 ברבדוס · 2 גרנדה", 56)
        return punch(im, 1 + 0.06 * ease(p), 460, 900, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2), (2, 2), (2, 6), (3, 1.5), (3, 4), (4, 2), (4, 5), (5, 2), (5, 7)]
        durs = {1: 2.6, 2: 7.2, 3: 5.0, 4: 5.5, 5: 8.5}
        starts = [0, 2.5, 9.5, 14.3, 19.6]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 28, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            if i == 4: im.save("/tmp/claude-0/f049_big.jpg")
        o.paste(make_cover().resize((216, 384)), (4 * 216, 384)); o.save("/tmp/claude-0/f049.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "049.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
