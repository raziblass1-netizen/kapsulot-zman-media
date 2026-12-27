"""Video 052 (football short, Doctor Roni, original soniox voice) – זיקו נגח גול במונדיאל 1978, והשופט כבר שרק לסיום.
Facts (Wikipedia '1978 FIFA World Cup Group 3'; Irish Times / Guardian 'World Cup moments: Clive Thomas calls time on Zico
and Brazil', 8.6.2018; La Capital Mar del Plata): Brazil 1–1 Sweden, group stage, Mar del Plata, 3 June 1978 (Sjöberg 37',
Reinaldo 45'). In stoppage time Nelinho took a corner; with the ball in the air Welsh referee Clive Thomas blew for full
time and turned away; Zico headed the ball into the net – goal not given. Thomas: "Zico was too late... possibly only
four-tenths of a second too late, but too late nevertheless." He never refereed another World Cup match."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v050", os.path.join(ROOT, "videos", "050", "make_video.py"))
v050 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v050)
stadium, shadow, ball, tag, big, goal = v050.stadium, v050.shadow, v050.ball, v050.tag, v050.big, v050.goal

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גול – והשופט כבר הלך",
    2: "ברזיל נגד שוודיה, 1:1",
    3: "הכדור באוויר... שריקה!",
    4: "הגול לא נחשב!",
    5: "מי צדק? 1 או 2",
}
COVER = ("0.4", "שנייה – והגול נמחק", "שרק כשהכדור באוויר", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
BRA, BRAN = (250, 212, 30), (20, 140, 60)    # yellow shirt, green number (no logos)
SWE, SWEN = (30, 75, 170), (255, 215, 60)
REF = (25, 25, 30)


def plr(d, x, y, s, t, col, arms="down", face="smile", num=None, ncol=(255, 215, 60)):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def referee(d, x, y, s, t, blow=0.0, face="smile"):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=REF, hair="none", arms="point" if blow else "down", face=face)
    if blow:
        hx, hy = x - 30 * s, y - 200 * s
        d.ellipse((hx - 12 * s, hy - 9 * s, hx + 12 * s, hy + 9 * s), fill=(230, 230, 235), outline=(60, 60, 60), width=2)
        for i in range(3):
            r = (40 + 30 * i) * s * (0.6 + 0.4 * blow)
            d.arc((hx - r, hy - r, hx + r, hy + r), 150, 230, fill=WHITE, width=int(6 * s))


def board(d, top, y=260):
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((780, y + 55), "ברזיל", font=F(44), fill=(255, 225, 90), anchor="mm")
    d.text((300, y + 55), "שוודיה", font=F(44), fill=(170, 200, 255), anchor="mm")
    d.text((540, y + 130), "1 : 1", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(36), fill=WHITE, anchor="mm")


def header_shot(d, p, t, celebrate=False):
    """Zico (10) heads the ball into the left goal; the referee walks away at right."""
    goal(d, 70, 840, 450, 1100)
    plr(d, 260, 1150, 1.05, t, SWE, arms="up", face="wow", num="1", ncol=SWEN)
    zx = 560
    plr(d, zx, 1230, 1.35, t, BRA, arms="up" if celebrate else "down", face="smile", num="10", ncol=BRAN)
    q = ease(min(1, p))
    bx, by = zx - 20 - q * 330, 900 + q * 90
    ball(d, bx, by, 28)
    referee(d, 770 + 50 * p, 1150, 0.95, t, face="smile")


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    header_shot(d, 0.8, t)
    return cover(cinematic(im, light=(420, 1000), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook
        im = stadium(); d = ImageDraw.Draw(im)
        header_shot(d, min(1, p * 1.5), t, celebrate=p > 0.6)
        im = cinematic(im, light=(420, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 320, "גול של זיקו", 100, fill=GOLD, tcol=NAVY)
        if p > 0.45: tag(d, 540, 490, "והשופט כבר הלך!", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 420, 1000, shake=6 if 0.45 < p < 0.6 else 0, t=t)
    if k == 2:  # Brazil v Sweden 1978, 1:1, time running out
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 250, 1240, 1.35, t, SWE, arms="down", face="smile", num="7", ncol=SWEN)
        plr(d, 620, 1240, 1.35, t, BRA, arms="up", face="wow", num="10", ncol=BRAN)
        ball(d, 440, 1220, 28)
        im = cinematic(im, light=(460, 950), warm=(255, 235, 200), strength=0.75); d = ImageDraw.Draw(im)
        tag(d, 540, 260, "מונדיאל 1978", 64)
        board(d, None, y=380)
        if p > 0.55:
            tag(d, 540, 700, "שניות אחרונות", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 460, 900, t=t)
    if k == 3:  # last corner, ball in the air, whistle
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 70, 840, 450, 1100)
        d.line((800, 1180, 800, 1040), fill=WHITE, width=6); d.polygon([(800, 1040), (860, 1060), (800, 1080)], fill=RED)
        plr(d, 740, 1220, 1.1, t, BRA, arms="down", num="6", ncol=BRAN)
        q = ease(min(1, p * 1.3))
        bx, by = 720 - q * 270, 1180 - math.sin(q * math.pi * 0.8) * 420
        ball(d, bx, by, 28)
        blow = p > 0.55
        referee(d, 560, 1210, 1.15, t, blow=ease(min(1, (p - 0.55) * 4)) if blow else 0.0, face="wow" if blow else "smile")
        im = cinematic(im, light=(560, 950)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "קרן אחרונה", 76)
        if blow: tag(d, 540, 470, "שריקת סיום!", 90, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.55) * 3), 600, 950, shake=8 if 0.55 < p < 0.7 else 0, t=t)
    if k == 4:  # Zico scores, Brazil celebrates – NOT GIVEN (twist punch)
        im = stadium(); d = ImageDraw.Draw(im)
        header_shot(d, min(1, p * 2.2), t, celebrate=p > 0.3)
        plr(d, 660, 1250, 1.05, t, BRA, arms="up", face="smile", num="9", ncol=BRAN)
        im = cinematic(im, light=(420, 1000)); d = ImageDraw.Draw(im)
        no = p > 0.55
        if not no: tag(d, 540, 320, "גוווול!", 110, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 320, "לא נחשב!", 120, fill=RED, tcol=WHITE)
            board(d, "סיום", y=470)
        return punch(im, 1 + 0.16 * ease(max(0, p - 0.55) * 3), 420, 980, shake=10 if 0.55 < p < 0.7 else 0, t=t)
    if k == 5:  # referee's claim + question
        im = stadium(); d = ImageDraw.Draw(im)
        referee(d, 300, 1240, 1.45, t, face="smile")
        plr(d, 640, 1240, 1.35, t, BRA, arms="point", face="wow", num="10", ncol=BRAN)
        im = cinematic(im, light=(460, 950)); d = ImageDraw.Draw(im)
        if p < 0.45:
            tag(d, 540, 290, "השופט: \"זיקו איחר\"", 60)
            big(d, 540, 540, "0.4 שנ׳", 190)
        else:
            tag(d, 540, 330, "מי צדק?", 100, fill=GOLD, tcol=NAVY)
            tag(d, 540, 510, "1 השופט · 2 זיקו", 64)
        return punch(im, 1 + 0.06 * ease(p), 460, 950, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.4), (1, 2.2), (2, 2), (2, 7), (3, 2), (3, 5), (4, 2), (4, 6), (5, 2), (5, 7)]
        durs = {1: 3.0, 2: 8.7, 3: 6.5, 4: 8.7, 5: 9.5}
        starts = [0, 3.0, 11.7, 18.2, 26.9]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 28, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"/tmp/claude-0/f052_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (4 * 216, 384)); o.save("/tmp/claude-0/f052.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "052.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
