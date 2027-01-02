"""Video 062 (football short, Doctor Roni, original soniox voice) – בוגוטה 1968: השופט הוציא את פלה, והקהל הוציא את השופט.
Promised in the promo of 061. Facts (checked 2027-01-02): El Espectador 'El día que "El Chato" Velásquez expulsó a "Pelé"'
(17.7.1968, El Campín, Santos vs Colombia's Olympic team preparing for Mexico 1968, 'más de 50.000', ~35th minute, Pelé
protested a penalty and swore at him, linesman Omar Delgado took over, Chilean referee Mario Canessa from the stands ran the
line in suit and tie with a handkerchief, Pelé came back, Santos won 4-2); BBC Mundo via 24horas.cl 29.12.2022 (60,000,
federation directors decided to take Velásquez off and bring Pelé back, a linesman replaced him, 4-2, no cards before 1970);
El Tiempo 29.12.2022 (Guillermo 'Chato' Velásquez, Pelé swore at him, Ómar Delgado, Canessa with a handkerchief, 4-2);
Soccerway/AFP (fans demanded Pelé's return, executives ordered it). Violence around the referee is left out on purpose.
Narration says 'more than fifty thousand'; does not claim how many goals Pelé scored after returning (sources differ).
Promo: Mwepu Ilunga, Zaire vs Brazil, 1974 World Cup – kicked the ball away before a Brazilian free kick (Wikipedia, ESPN)."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v054", os.path.join(ROOT, "videos", "054", "make_video.py"))
v054 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v054)
stadium, shadow, ball, tag, big, goal, mark, confetti, name_tag = (v054.stadium, v054.shadow, v054.ball, v054.tag, v054.big,
                                                                  v054.goal, v054.mark, v054.confetti, v054.name_tag)

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "השופט הוציא את פלה!",
    2: "50 אלף איש בבוגוטה",
    3: "פלה צועק – פלה בחוץ!",
    4: "הקהל: תחזירו את פלה!",
    5: "מי צדק? 1 או 2",
}
COVER = ("1968", "השופט הוציא את פלה", "והקהל הוציא את השופט!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
SAN, SANN = (248, 248, 250), (20, 20, 25)    # Santos: white shirt, black number (no logos)
COL, COLN = (245, 200, 40), (30, 60, 160)    # Colombia-like yellow shirt, blue number
REF = (28, 28, 32)                            # referee black
SUIT = (55, 60, 75)


def plr(d, x, y, s, t, col, num=None, ncol=WHITE, arms="down", face="smile"):
    shadow(d, x, y, s); person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def pele(d, x, y, s, t, arms="down", face="smile"):
    plr(d, x, y, s, t, SAN, "10", SANN, arms, face)
    name_tag(d, x, y, "פלה", s)


def referee(d, x, y, s, t, arms="down", face="smile", name=True):
    shadow(d, x, y, s); person(d, x, y, s, t, body=REF, hair="dark", arms=arms, face=face)
    d.rectangle((x - 30 * s, y - 135 * s, x + 30 * s, y - 128 * s), fill=WHITE)  # white collar stripe
    if name: name_tag(d, x, y, "צ'אטו ולסקז", s)


def shout(d, x, y, txt, size=52, col=RED):
    f = F(size); w = d.textlength(txt, font=f)
    d.rounded_rectangle((x - w / 2 - 20, y - 38, x + w / 2 + 20, y + 38), radius=28, fill=WHITE, outline=INK, width=4)
    d.polygon([(x - 10, y + 36), (x + 14, y + 36), (x - 22, y + 64)], fill=WHITE)
    d.text((x, y), txt, font=f, fill=col, anchor="mm")


def crowd_calls(d, t, p, n=8, txt="פלה! פלה!"):
    for i in range(n):
        if p < i / n * 0.8: continue
        x = 150 + (i * 211) % 780; y = 560 + (i * 97) % 240 + 10 * math.sin(t * 5 + i)
        shout(d, x, y, txt, 40 + (i % 3) * 8)


def pitch_scene(t, pele_x=380, pele_face="smile", pele_arms="down", ref_x=200, ref_arms="down", ref_face="smile", ref_on=True):
    im = stadium(); d = ImageDraw.Draw(im)
    plr(d, 590, 1040, 0.75, t, COL, "5", COLN)
    plr(d, 120, 1020, 0.7, t + 1, COL, "9", COLN)
    if ref_on: referee(d, ref_x, 1180, 1.15, t, arms=ref_arms, face=ref_face)
    pele(d, pele_x, 1200, 1.2, t, arms=pele_arms, face=pele_face)
    return im, d


def make_cover(t=0.0):
    im, d = pitch_scene(t, pele_x=480, pele_face="sad", ref_x=200, ref_arms="point", ref_face="wow")
    return cover(cinematic(im, light=(380, 1000), warm=(255, 230, 170)), *COVER, top=420)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: ref points Pelé off, then the crowd calls, ref walks off
        if p < 0.5:
            im, d = pitch_scene(t, pele_x=420 + 80 * p, pele_face="sad", ref_arms="point", ref_face="wow")
        else:
            q = ease((p - 0.5) * 2)
            im, d = pitch_scene(t, pele_x=460, pele_face="wow", pele_arms="up", ref_x=200 - 260 * q, ref_face="sad")
            crowd_calls(d, t, (p - 0.5) * 2.2, 6)
        im = cinematic(im, light=(380, 1000), warm=(255, 230, 170), strength=0.7); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "השופט הוציא את פלה", 88, fill=RED, tcol=WHITE)
        if p > 0.45: tag(d, 540, 440, "והקהל הוציא את השופט!", 76, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.1 * ease(p), 400, 1000, shake=7 if 0.45 < p < 0.58 else 0, t=t)
    if k == 2:  # Bogotá 1968, Santos vs Colombia Olympic team, 50,000+
        im = stadium(); d = ImageDraw.Draw(im)
        for i, x in enumerate((130, 300)): plr(d, x, 1150 - i * 30, 0.9, t + i, COL, str(5 + i * 4), COLN)
        pele(d, 500, 1200, 1.25, t, arms="down", face="smile")
        ball(d, 500 + 1.25 * 60, 1195, 26)
        im = cinematic(im, light=(460, 1050), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        tag(d, 540, 250, "בוגוטה · קולומביה · 1968", 70)
        tag(d, 540, 400, "סנטוס נגד קולומביה", 66, fill=GOLD, tcol=NAVY)
        if p > 0.45:
            n = int(50000 * ease(min(1, (p - 0.45) * 3)))
            big(d, 540, 600, f"{n:,}+", int(130 + 10 * math.sin(t * 3)))
            if p > 0.75: tag(d, 540, 770, "באו בשביל פלה", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 540, 1100, t=t)
    if k == 3:  # Pelé shouts, ref points to the exit, Pelé walks off
        if p < 0.4:
            im, d = pitch_scene(t, pele_x=380, pele_face="wow", pele_arms="up", ref_x=200, ref_face="smile")
            shout(d, 420, 880, "פנדל!!!", 60)
        else:
            q = ease((p - 0.55) * 2.5) if p > 0.55 else 0
            im, d = pitch_scene(t, pele_x=380 + 260 * q, pele_face="sad", ref_x=200, ref_arms="point", ref_face="wow")
        im = cinematic(im, light=(380, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        if p < 0.4: tag(d, 540, 270, "פלה צועק על השופט", 80, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 270, "פלה בחוץ!", 110, fill=RED, tcol=WHITE)
            tag(d, 540, 430, "(אז עוד לא היה כרטיס אדום)", 46, fill=NAVY, tcol=WHITE)
        zoom = 1 + 0.18 * ease(max(0, p - 0.38) * 4)
        return punch(im, zoom, 300, 1000, shake=10 if 0.4 < p < 0.52 else 0, t=t)
    if k == 4:  # crowd demands Pelé; the referee leaves; linesman takes over; Chilean ref in a suit with a handkerchief
        if p < 0.55:
            q = ease(max(0, p - 0.25) * 3.3)
            im, d = pitch_scene(t, pele_x=620, pele_face="sad", ref_x=260 - 330 * q, ref_face="sad")
            crowd_calls(d, t, p * 2.2, 8, "תחזירו את פלה!" if int(t * 2) % 2 else "פלה! פלה!")
            im = cinematic(im, light=(380, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
            tag(d, 540, 270, "50 אלף צועקים", 84, fill=GOLD, tcol=NAVY)
            if p > 0.3: tag(d, 540, 430, "השופט יוצא מהמשחק!", 74, fill=RED, tcol=WHITE)
            return punch(im, 1 + 0.15 * ease(max(0, p - 0.28) * 4), 300, 1000, shake=9 if 0.3 < p < 0.4 else 0, t=t)
        im = stadium(); d = ImageDraw.Draw(im)
        r = (p - 0.55) / 0.45
        d.line((60, 1235, 1020, 1235), fill=WHITE, width=6)  # touchline
        x = 120 + 380 * ease(min(1, r * 1.4))
        shadow(d, x, 1210, 1.2); person(d, x, 1210, 1.2, t, body=SUIT, hair="dark", arms="up", face="wow", tie=RED)
        hx = x + 45 * 1.2; hy = 1210 - 236 * 1.2  # white handkerchief waving in the raised hand
        wv = 14 * math.sin(t * 12)
        d.polygon([(hx, hy), (hx + 70, hy - 20 + wv), (hx + 76, hy + 40 + wv), (hx + 4, hy + 46)], fill=WHITE, outline=INK)
        name_tag(d, x, 1210, "שופט מצ'ילה", 1.2)
        referee(d, 800, 1040, 0.75, t, arms="up", name=False)  # linesman now refereeing
        im = cinematic(im, light=(460, 1000), warm=(255, 230, 170), strength=0.6); d = ImageDraw.Draw(im)
        tag(d, 540, 270, "שופט הקו נכנס במקומו", 72, fill=GOLD, tcol=NAVY)
        if r > 0.35: tag(d, 540, 430, "ובקו: חליפה וממחטה!", 76, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(r), 450, 1000, t=t)
    if k == 5:  # Pelé back, Santos 4-2, question, promo
        im = stadium(); d = ImageDraw.Draw(im)
        pele(d, 420, 1220, 1.4, t, arms="up", face="smile")
        ball(d, 420 + 1.4 * 75, 1220 - 1.4 * 250 + 8 * math.sin(t * 4), 30)
        confetti(d, t, 30)
        im = cinematic(im, light=(420, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        if p < 0.3:
            tag(d, 540, 250, "פלה חוזר למגרש!", 90, fill=GOLD, tcol=NAVY)
            big(d, 540, 450, "4:2", 170)
            tag(d, 540, 620, "לסנטוס", 60, fill=NAVY, tcol=WHITE)
        elif p < 0.65:
            tag(d, 540, 250, "מי צדק?", 100, fill=RED, tcol=WHITE)
            tag(d, 540, 420, "1 השופט  ·  2 הקהל", 76, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 250, "1 השופט  ·  2 הקהל", 70, fill=GOLD, tcol=NAVY)
            tag(d, 540, 420, "מחר: השחקן שבעט את הכדור", 56, fill=RED, tcol=WHITE)
            tag(d, 540, 540, "לפני בעיטה חופשית של ברזיל", 52, fill=NAVY, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 540, 1050, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.5), (1, 2.5), (2, 2), (2, 8), (3, 1.5), (3, 5), (4, 3), (4, 7), (4, 12), (5, 2), (5, 7), (5, 11)]
        durs = {1: 3.2, 2: 10.5, 3: 6.8, 4: 14.6, 5: 12.9}
        starts = [0, 3.2, 13.9, 21.0, 35.9]
        o = Image.new("RGB", (216 * 7, 384 * 2))
        sp = sys.argv[2] if len(sys.argv) > 2 else D
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            im = doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 49, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f062_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (6 * 216, 0)); o.save(f"{sp}/f062.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "062.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
