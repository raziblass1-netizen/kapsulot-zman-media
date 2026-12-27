"""Video 055 (football, Doctor Roni, original soniox voice) – 53 כרטיסים אדומים במשחק אחד (promised in 054).
Facts (Al Jazeera/Reuters 5.11.2026 'Guinness World Record broken as 53 red cards shown in Brazil under-20 match';
BBC Sport via Graphic Online 5.11.2026; El Gráfico 4.11.2026 '...un partido en Brasil terminó con 51 expulsados';
Guinness 'Most red cards in a football match'; Wikipedia 'Club Atlético Claypole'):
Uberlândia vs Mamoré, Minas Gerais under-20 championship semi-final (first leg), Parque do Sabiá, Uberlândia, a Sunday in
early Nov 2026. Long stoppage time; Mamoré scored in the 9th minute of added time (54th minute of the 2nd half) for 3–1,
the scorer celebrated in front of the Uberlândia bench and a mass brawl followed (no violence details in the video).
Referee Fernando Patrick Drosghic Modesto ended the match. 43 players + 8 staff sent off, and per reports 2 board members
= 53; the official match report lists 51 (El Gráfico). Mamoré went to the final (Uberlândia conceded the second leg).
Guinness has not yet confirmed; its page still lists 36: Claypole vs Victoriano Arenas, Argentina Primera D (5th tier),
27.2.2011, referee Damián Rubino – all 18 of each squad (11 + 7 subs). Teaser: Israel's only World Cup, Mexico 1970."""
import os, sys, math, random, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v053", os.path.join(ROOT, "videos", "053", "make_video.py"))
v053 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v053)
stadium, shadow, ball, tag, big, goal, shirt, confetti = (v053.stadium, v053.shadow, v053.ball, v053.tag, v053.big,
                                                         v053.goal, v053.shirt, v053.confetti)

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "53 אדומים!",
    2: "ברזיל · עד גיל 20",
    3: "דקה 99: 3:1",
    4: "43 שחקנים · 8 צוות · 2 מנהלים",
    5: "השיא הקודם: 36",
    6: "בדוח הרשמי: 51",
    7: "1 גיבור · 2 מוגזם",
}
COVER = ("53", "כרטיסים אדומים", "במשחק אחד!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
HOME = (30, 140, 70)        # Uberlândia: green shirts (illustration, no logos)
AWAY = (245, 245, 245)      # Mamoré: white shirts, red numbers
AWAYN = (200, 30, 40)
REF = (25, 25, 30)
CARD = (220, 20, 30)


def plr(d, x, y, s, t, col, num=None, ncol=WHITE, arms="down", face="smile"):
    shadow(d, x, y, s); person(d, x, y, s, t, body=col, hair="dark", arms=arms, face=face)
    if num: d.text((x, y - 120 * s), num, font=F(int(34 * s)), fill=ncol, anchor="mm")


def card(d, x, y, s=1.0, ang=0.0):
    w, h = 34 * s, 50 * s
    c, sn = math.cos(ang), math.sin(ang)
    pts = [(x + dx * c - dy * sn, y + dx * sn + dy * c) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
    d.polygon(pts, fill=CARD, outline=WHITE)


def referee(d, x, y, s, t, up=True, face="wow", whistle=False):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=REF, hair="dark", arms="up" if up else "down", face=face)
    d.rectangle((x - 36 * s, y - 160 * s, x + 36 * s, y - 150 * s), fill=(250, 210, 40))   # yellow collar band
    if up: card(d, x + 48 * s, y - 262 * s, 1.1 * s, 0.15 + 0.05 * math.sin(t * 6))
    if whistle: d.ellipse((x - 6 * s, y - 210 * s, x + 14 * s, y - 196 * s), fill=(220, 220, 225))


def board(d, home, away, top=None, y=260):
    """Hebrew order: home (Uberlândia) on the right."""
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((780, y + 55), "אוברלנדיה", font=F(44), fill=(140, 230, 160), anchor="mm")
    d.text((300, y + 55), "מאמורה", font=F(44), fill=(255, 170, 170), anchor="mm")
    d.text((540, y + 130), f"{away} : {home}", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(34), fill=WHITE, anchor="mm")


def card_rain(d, t, n, x0=60, x1=700, y0=640, y1=1180, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1)
        card(d, x, y + 6 * math.sin(t * 3 + i), 0.55, r.uniform(-0.6, 0.6))


def crowd_pile(d, t, p, x=380, y=1180):
    """Both squads in one comic cartoon dust cloud (no violence shown)."""
    r = random.Random(5)
    for i in range(14):
        px = x + r.uniform(-260, 260); py = y + r.uniform(-30, 60)
        col = HOME if i % 2 else AWAY
        plr(d, px, py, 0.8, t + i, col, arms="up", face="wow")
    for i in range(9):
        a = i / 9 * math.tau + t * 2
        rr = 170 + 30 * math.sin(t * 5 + i)
        cx, cy = x + math.cos(a) * rr * 1.5, y - 160 + math.sin(a) * rr * 0.6
        d.ellipse((cx - 70, cy - 55, cx + 70, cy + 55), fill=(225, 215, 190))
    for i, sym in enumerate(("!", "?", "#", "!")):
        d.text((x - 200 + i * 130, y - 380 + 20 * math.sin(t * 6 + i)), sym, font=F(90), fill=GOLD, anchor="mm")


def ref_scene(t, n, up=True):
    im = stadium(); d = ImageDraw.Draw(im)
    card_rain(d, t, min(n, 40))
    referee(d, 380, 1300, 1.45, t, up=up)
    return im


def make_cover(t=0.0):
    im = ref_scene(t, 40)
    return cover(cinematic(im, light=(400, 1000), warm=(255, 220, 170)), *COVER, top=420)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: one referee, 53 reds
        n = int(53 * ease(min(1, p * 1.2)))
        im = cinematic(ref_scene(t, n), light=(400, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 260, "שופט אחד", 90, fill=GOLD, tcol=NAVY)
        big(d, 540, 450, str(n), 200)
        if p > 0.5: tag(d, 540, 610, "אדומים!", 80, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 400, 1000, shake=6 if 0.5 < p < 0.62 else 0, t=t)
    if k == 2:  # Brazil, U20 semi-final
        im = stadium(); d = ImageDraw.Draw(im)
        q = ease(min(1, p * 1.6))
        for i in range(4):
            plr(d, 90 + i * 85 - (1 - q) * 300, 1150 + i * 30, 0.95, t + i, AWAY, num=str(5 + i), ncol=AWAYN)
            plr(d, 660 + i * 85 + (1 - q) * 300, 1150 + (3 - i) * 30, 0.95, t + i, HOME, num=str(7 + i))
        ball(d, 500, 1250, 26)
        im = cinematic(im, light=(500, 950), warm=(255, 230, 190)); d = ImageDraw.Draw(im)
        tag(d, 540, 200, "ברזיל · נובמבר 2026", 62)
        if p > 0.25: tag(d, 540, 340, "נוער · עד גיל 20", 66, fill=GOLD, tcol=NAVY)
        if p > 0.5: board(d, 0, 0, y=460); tag(d, 540, 720, "חצי גמר · מינאס ז'ראיס", 52)
        return punch(im, 1 + 0.05 * ease(p), 500, 1000, t=t)
    if k == 3:  # 99th minute goal, celebration, benches explode
        im = stadium(); d = ImageDraw.Draw(im)
        if p < 0.55:
            pp = p / 0.55
            goal(d, 60, 760, 380, 990)
            plr(d, 230, 990, 0.9, t, (60, 60, 70), arms="up", face="wow")
            plr(d, 600, 1290, 1.25, t, AWAY, num="9", ncol=AWAYN, arms="up" if pp > 0.7 else "down", face="wow" if pp > 0.7 else "smile")
            q = ease(min(1, max(0, pp - 0.2) * 1.8))
            ball(d, 560 - 420 * q, 1250 - 400 * q - math.sin(q * math.pi) * 200, 24)
            im = cinematic(im, light=(400, 1000)); d = ImageDraw.Draw(im)
            tag(d, 540, 220, "90+9", 110, fill=GOLD, tcol=NAVY)
            if pp > 0.7: board(d, 1, 3, y=360)
        else:
            pp = (p - 0.55) / 0.45
            crowd_pile(d, t, pp)
            im = cinematic(im, light=(400, 1000), warm=(255, 200, 150)); d = ImageDraw.Draw(im)
            tag(d, 540, 240, "שני הספסלים", 84, fill=RED, tcol=WHITE)
            if pp > 0.4: tag(d, 540, 400, "...מתפוצצים", 70)
        return punch(im, 1 + 0.06 * ease(p), 400, 1000, shake=10 if 0.55 < p < 0.75 else 0, t=t)
    if k == 4:  # card after card: 43 + 8 + 2
        n1 = int(43 * ease(min(1, p * 1.8))); n2 = int(8 * ease(max(0, min(1, (p - 0.45) * 4))))
        n3 = 2 if p > 0.75 else 0
        im = ref_scene(t, n1 + n2 + n3)
        im = cinematic(im, light=(400, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 210, "אדום · ועוד אדום · ועוד", 56, fill=RED, tcol=WHITE)
        tag(d, 760, 380, str(n1), 100, fill=GOLD, tcol=NAVY); d.text((760, 490), "שחקנים", font=F(48), fill=WHITE, anchor="mm")
        if p > 0.45: tag(d, 470, 380, str(n2), 100, fill=GOLD, tcol=NAVY); d.text((470, 490), "צוות", font=F(48), fill=WHITE, anchor="mm")
        if p > 0.75: tag(d, 200, 380, "2", 100, fill=GOLD, tcol=NAVY); d.text((200, 490), "מנהלים*", font=F(44), fill=WHITE, anchor="mm")
        if p > 0.75: d.text((540, 570), "* לפי הפרסומים", font=F(36), fill=(230, 230, 230), anchor="mm")
        return punch(im, 1 + 0.07 * ease(p), 400, 1000, shake=5 if (lt * 3) % 1 < 0.12 else 0, t=t)
    if k == 5:  # old record: Argentina 2011, 36
        im = stadium(); d = ImageDraw.Draw(im)
        n = int(36 * ease(min(1, p * 1.5)))
        for i in range(n): card(d, 90 + (i % 9) * 66, 760 + (i // 9) * 100, 0.62, 0.1 * math.sin(i))
        plr(d, 250, 1320, 1.2, t, (120, 170, 230), num="10", face="wow")
        plr(d, 520, 1320, 1.2, t, (250, 250, 250), num="4", ncol=(30, 30, 30), face="wow")
        im = cinematic(im, light=(450, 950), warm=(220, 230, 255)); d = ImageDraw.Draw(im)
        tag(d, 540, 220, "השיא הקודם", 76)
        tag(d, 540, 360, "ארגנטינה · 2011", 66, fill=GOLD, tcol=NAVY)
        big(d, 540, 560, str(n), 170)
        if p > 0.75: tag(d, 540, 700, "15 שנה – אף אחד", 56, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 450, 950, t=t)
    if k == 6:  # game over, Mamoré to the final, Guinness checking, report says 51
        im = stadium(); d = ImageDraw.Draw(im)
        referee(d, 380, 1300, 1.4, t, up=False, face="smile", whistle=True)
        if p > 0.3:
            for i in range(3): plr(d, 90 + i * 70, 1200, 0.85, t + i, AWAY, arms="up", num=str(6 + i), ncol=AWAYN)
        im = cinematic(im, light=(420, 1000)); d = ImageDraw.Draw(im)
        if p < 0.3: tag(d, 540, 250, "המשחק נגמר", 90, fill=GOLD, tcol=NAVY)
        elif p < 0.55:
            tag(d, 540, 250, "מאמורה – לגמר", 80, fill=GOLD, tcol=NAVY)
            tag(d, 540, 400, "גינס: עוד בודקים", 64)
        else:
            tag(d, 540, 250, "בדוח הרשמי", 76)
            big(d, 540, 430, "51", 190)
            tag(d, 540, 590, "הזוי!", 70, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 420, 1000, shake=6 if 0.55 < p < 0.62 else 0, t=t)
    if k == 7:  # tomorrow + question
        im = ref_scene(t, 30)
        im = cinematic(im, light=(400, 1000)); d = ImageDraw.Draw(im)
        if p < 0.5:
            tag(d, 540, 260, "מחר:", 80, fill=GOLD, tcol=NAVY)
            tag(d, 540, 400, "ישראל במונדיאל", 70)
            tag(d, 540, 520, "הפעם היחידה", 56, fill=RED, tcol=WHITE)
        else:
            tag(d, 540, 260, "שופט כזה?", 84, fill=RED, tcol=WHITE)
            tag(d, 540, 420, "1 גיבור · 2 מוגזם", 70, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.05 * ease(p), 400, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        durs = {1: 2.6, 2: 9.3, 3: 8.6, 4: 10.5, 5: 9.3, 6: 9.2, 7: 6.9}
        shots = [(1, 0.5), (1, 2.2), (2, 2), (2, 7), (3, 2), (3, 6), (3, 8), (4, 3), (4, 9), (5, 3), (5, 8.5), (6, 1), (6, 4), (6, 8), (7, 2)]
        st = [0]; [st.append(st[-1] + durs[k]) for k in range(1, 7)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], st[k - 1] + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            doctor_rig.draw(im, st[k - 1] + lt, 0.5, st, 28, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.paste(make_cover().resize((216, 384)), (7 * 216, 384)); o.save(sys.argv[2] if len(sys.argv) > 2 else "/tmp/f055.jpg")
    else:
        total = render_video(D, 7, scene, SUBS, os.path.join(D, "..", "055.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
