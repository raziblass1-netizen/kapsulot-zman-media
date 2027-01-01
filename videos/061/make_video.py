"""Video 061 (football short, Doctor Roni, original soniox voice) – הגול ה-1000 של פלה, והבלם ששרקו לו בוז כי הציל גול.
Promised in the promo of 060. Facts: HISTORY.com 'Pelé scores 1,000th goal' (19.11.1969, Maracanã, penalty vs Vasco da Gama);
Africanews 30.12.2022 (78th minute, goalkeeper Edgardo Andrada "had read his shot well", pitch invasion, shirt with 1000,
dedicated "to the poor children of Brazil"); Brasil de Fato 29.12.2022 'O milésimo gol de Pelé, uma saga' (Vasco defender Renê
gave the penalty; "Mesmo saltando no canto certo, o argentino Andrada não segurou"; "O jogo parou por 20 minutos"; dedication to
the "criancinhas"; Salvador 16.11.1969 vs Bahia: Pelé beat the keeper, defender Nildo cleared off the line, Pelé's memoir:
"o estádio inteiro vaiou"); Jovem Pan (Thiago Uberreich, 2025): Bahia 1–1 Santos in Salvador, defender Nildo "Birro-Doido"
cleared it after keeper Jurandir was beaten. Narration says "about twenty minutes" (sources differ). The keeper is not named.
Promo: Bogotá 1968 – referee Guillermo "Chato" Velásquez sent Pelé off, the crowd protested, and the referee was the one
replaced while Pelé came back (El Tiempo, BBC Mundo, El Espectador – verify in the next video)."""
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
    1: "בוז – לבלם שהציל גול?!",
    2: "פלה תקוע על 999",
    3: "מהקו! וכל האצטדיון: בוז!",
    4: "פנדל במרקנה – גול 1000!",
    5: "שורקים לבלם? כן או לא",
}
COVER = ("999", "גול 1000 של פלה נעצר", "והקהל שרק בוז לבלם!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
SAN, SANN = (248, 248, 250), (20, 20, 25)   # Santos: white shirt, black number (no logos)
BAH = (30, 80, 190)                           # Bahia-like blue shirt
VAS = (25, 25, 30)                            # Vasco-like black shirt
GK1, GK2 = (60, 170, 90), (130, 130, 140)


def plr(d, x, y, s, t, col, num=None, ncol=WHITE, arms="down", face="smile"):
    shadow(d, x, y, s); person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def pele(d, x, y, s, t, arms="down", face="smile"):
    plr(d, x, y, s, t, SAN, "10", SANN, arms, face)
    name_tag(d, x, y, "פלה", s)


def keeper(d, x, y, s, t, dive=0.0, col=GK1):
    shadow(d, x + dive * 60, y, s)
    person(d, x + dive * 60, y - abs(dive) * 30, s, t, body=col, hair="dark", arms="up", face="wow" if dive else "smile")


def boos(d, t, p, n=9):
    """Speech bubbles "בוווו!" popping over the stands + thumbs-down hands."""
    for i in range(n):
        if p < i / n * 0.8: continue
        x = 110 + (i * 197) % 860; y = 560 + (i * 83) % 260 + 10 * math.sin(t * 5 + i)
        f = F(44 + (i % 3) * 8); txt = "בוווו!"
        w = d.textlength(txt, font=f)
        d.rounded_rectangle((x - w / 2 - 18, y - 34, x + w / 2 + 18, y + 34), radius=26, fill=WHITE, outline=INK, width=4)
        d.polygon([(x - 10, y + 32), (x + 14, y + 32), (x - 20, y + 60)], fill=WHITE)
        d.text((x, y), txt, font=f, fill=RED, anchor="mm")


def flashes(d, t, n=10):
    for i in range(n):
        if (int(t * 12) + i * 3) % 5: continue
        x = 80 + (i * 173) % 920; y = 650 + (i * 131) % 350
        for r, c in ((46, (255, 255, 230)), (22, WHITE)): d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def photographer(d, x, y, s, t):
    plr(d, x, y, s, t, (70, 60, 55), arms="up", face="wow")
    d.rectangle((x - 30 * s, y - 250 * s, x + 30 * s, y - 210 * s), fill=(25, 25, 30))
    d.ellipse((x - 14 * s, y - 244 * s, x + 14 * s, y - 216 * s), fill=(90, 120, 160))


def salvador(t, p):
    """Pelé (bottom right) shoots, the keeper is beaten, a blue defender clears it off the line."""
    im = stadium(); d = ImageDraw.Draw(im)
    goal(d, 90, 820, 640, 1100)
    keeper(d, 470, 1130, 0.95, t, dive=ease(max(0, p - 0.15) * 3))
    q = ease(min(1, p * 1.8))
    bx = 650 - q * 420; by = 1240 - q * 190
    dq = ease(max(0, (p - 0.3) * 3))
    plr(d, 120 + dq * 100, 1150, 1.0, t, BAH, "4", WHITE, arms="up" if dq > 0.5 else "down", face="wow")
    if p > 0.56:  # cleared: ball flies back up and away
        r = ease(min(1, (p - 0.56) * 2.5)); bx, by = 230 + r * 300, 1050 - r * 600 + r * r * 250
    ball(d, bx, by, 26)
    pele(d, 760, 1290, 1.25, t, arms="up" if 0.3 < p < 0.56 else "down", face="wow" if p > 0.56 else "smile")
    return im


def maracana(t, p):
    """Penalty: Pelé at the spot, keeper dives the right way – ball just past him."""
    im = stadium(); d = ImageDraw.Draw(im)
    goal(d, 120, 820, 760, 1110)
    dv = ease(max(0, (p - 0.25) * 3))
    keeper(d, 440, 1140, 0.95, t, dive=-dv * 2.6, col=GK2)
    q = ease(max(0, min(1, (p - 0.2) * 2.6)))
    ball(d, 560 - q * 360, 1270 - q * 310, 26)
    d.ellipse((540, 1280, 580, 1294), fill=WHITE)  # penalty spot
    pele(d, 700, 1330, 1.25, t, arms="up" if q >= 1 else "down", face="wow" if q >= 1 else "smile")
    if q >= 1: mark(d, 240, 760, True)
    return im


def make_cover(t=0.0):
    im = salvador(t, 0.5); d = ImageDraw.Draw(im); boos(d, t, 1.0, 5)
    return cover(cinematic(im, light=(420, 1000), warm=(255, 230, 170)), *COVER, top=420)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: cleared off the line -> boos
        im = salvador(t, 0.45 + 0.4 * p); d = ImageDraw.Draw(im); boos(d, t, max(0, p - 0.3) * 1.6)
        im = cinematic(im, light=(420, 1000), warm=(255, 230, 170), strength=0.7); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "שרקו לו בוז", 100, fill=RED, tcol=WHITE)
        if p > 0.35: tag(d, 540, 450, "כי הוא הציל גול!", 84, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.1 * ease(p), 400, 1000, shake=7 if 0.35 < p < 0.5 else 0, t=t)
    if k == 2:  # 1969, stuck on 999
        im = stadium(); d = ImageDraw.Draw(im)
        pele(d, 540, 1300, 1.5, t, arms="down", face="smile")
        ball(d, 640, 1290, 30)
        im = cinematic(im, light=(540, 1050), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        tag(d, 540, 250, "1969 · ברזיל", 80)
        n = int(990 + 9 * ease(min(1, p * 2)))
        big(d, 540, 470, str(n), int(170 + 20 * math.sin(t * 3)))
        tag(d, 540, 640, "גולים", 64, fill=GOLD, tcol=NAVY)
        if p > 0.6: tag(d, 540, 790, "כולם מחכים לגול האלף", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 540, 1100, t=t)
    if k == 3:  # Salvador: beat the keeper, cleared off the line, the whole stadium boos
        q = min(1, p * 1.5)
        im = salvador(t, q); d = ImageDraw.Draw(im)
        if p > 0.5: boos(d, t, (p - 0.5) * 2.2)
        im = cinematic(im, light=(420, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        if p < 0.45: tag(d, 540, 270, "סלבדור · 3 ימים לפני", 72, fill=GOLD, tcol=NAVY)
        else: tag(d, 540, 270, "כל האצטדיון: בוז!", 92, fill=RED, tcol=WHITE)
        zoom = 1 + 0.18 * ease(max(0, p - 0.35) * 4)
        return punch(im, zoom, 260, 1000, shake=10 if 0.37 < p < 0.5 else 0, t=t)
    if k == 4:  # Maracanã penalty -> 1000 -> pitch invasion, ~20 minutes
        if p < 0.55:
            im = maracana(t, p / 0.55); d = ImageDraw.Draw(im)
            im = cinematic(im, light=(440, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
            tag(d, 540, 270, "מרקנה · פנדל", 88, fill=GOLD, tcol=NAVY)
            if p > 0.35: big(d, 540, 470, "1000", int(150 + 80 * ease((p - 0.35) * 6)))
            return punch(im, 1 + 0.2 * ease(max(0, p - 0.33) * 5), 300, 950, shake=12 if 0.35 < p < 0.45 else 0, t=t)
        im = stadium(); d = ImageDraw.Draw(im)
        r = ease((p - 0.55) * 3)
        for i in range(8):  # fans and photographers run in from both sides
            side = -1 if i % 2 else 1
            x = 540 + side * (560 - r * (200 + 40 * (i // 2))); y = 1200 + (i % 4) * 40
            (photographer if i % 3 == 0 else (lambda d, x, y, s, t: plr(d, x, y, s, t, [(200, 60, 50), (40, 120, 60), (230, 180, 40)][i % 3], arms="up", face="wow")))(d, x, y, 0.95, t + i)
        pele(d, 540, 1120 - 40 * r, 1.2, t, arms="up", face="wow")
        flashes(d, t); confetti(d, t, 40)
        im = cinematic(im, light=(540, 1000), warm=(255, 230, 170), strength=0.6); d = ImageDraw.Draw(im)
        big(d, 540, 300, "1000", 170)
        tag(d, 540, 490, "המשחק נעצר ~20 דקות", 66, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 540, 1000, t=t)
    if k == 5:  # ending: dedication, question, promo
        im = stadium(); d = ImageDraw.Draw(im)
        pele(d, 540, 1300, 1.45, t, arms="up", face="smile")
        ball(d, 540 + 1.45 * 75, 1300 - 1.45 * 250 + 8 * math.sin(t * 4), 30)
        confetti(d, t, 30)
        im = cinematic(im, light=(540, 1000), warm=(255, 230, 170), strength=0.65); d = ImageDraw.Draw(im)
        if p < 0.3:
            tag(d, 540, 270, "לילדים של ברזיל", 90, fill=GOLD, tcol=NAVY)
        elif p < 0.62:
            tag(d, 540, 250, "הייתם שורקים לבלם?", 72, fill=RED, tcol=WHITE)
            tag(d, 540, 420, "כן  או  לא 👇".replace(" 👇", ""), 80, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 250, "כן  או  לא", 80, fill=GOLD, tcol=NAVY)
            tag(d, 540, 420, "מחר: השופט שהוציא את פלה", 58, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 540, 1050, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.3), (1, 2.5), (2, 1), (2, 6), (3, 2), (3, 7), (4, 2), (4, 5), (4, 10), (5, 2), (5, 9)]
        durs = {1: 3.3, 2: 7.9, 3: 10.5, 4: 12.4, 5: 10.2}
        starts = [0, 3.2, 11.0, 21.3, 33.5]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = sys.argv[2] if len(sys.argv) > 2 else D
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            im = doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 43, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f061_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save(f"{sp}/f061.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "061.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
