"""Video 057 (football, Doctor Roni, original soniox voice, Israeli angle) – ישראל במונדיאל 1970: הגול היחיד.
Facts (RSSSF 'Israel Official Games 1970-1979'; UEFA 'Emmanuel Scheffer: special leader and innovator' 30.12.2012;
Wikipedia 'Mordechai Spiegler'; 11v11 'Italy v Israel, 11 June 1970'; fbref Sweden–Israel 7.6.1970):
2.6.1970 Puebla, Estadio Cuauhtemoc: Uruguay 2–0 Israel (Maneiro 22, Mujica 52).
7.6.1970 Toluca: Israel 1–1 Sweden (Turesson 53, Spiegler 55) – Israel's only World Cup goal.
11.6.1970 Toluca: Israel 0–0 Italy (European champions; Italy later reached the final, lost 4–1 to Brazil/Pelé).
Coach Emmanuel Scheffer insisted on three training sessions a day (Itzhak Shum, UEFA). Israel's only World Cup to date
(failed to qualify for 2026). Tomorrow teaser: Pickles the dog who found the stolen Jules Rimet trophy (1966)."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v050", os.path.join(ROOT, "videos", "050", "make_video.py"))
v050 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v050)
stadium, shadow, ball, tag, big, goal, plr = v050.stadium, v050.shadow, v050.ball, v050.tag, v050.big, v050.goal, v050.plr

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גול אחד. בכל ההיסטוריה",
    2: "מקסיקו 1970 – הפעם היחידה",
    3: "אורוגוואי 2:0",
    4: "שפיגלר – גול!",
    5: "0:0 מול אלופת אירופה",
    6: "1 או 2? כתבו למטה",
}
COVER = ("1", "גול אחד במונדיאל", "ככה הוא נולד", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
ISR, ISRN = (245, 248, 255), (30, 80, 200)   # white shirts, blue numbers (no logos)
URU, URUN = (110, 170, 230), (20, 30, 60)    # sky blue
SWE, SWEN = (250, 210, 30), (20, 60, 160)    # yellow / blue
ITA, ITAN = (30, 70, 190), (255, 255, 255)   # azzurri
COACH = (45, 50, 65)


def board(d, home, away, sh, sa, top=None, y=260):
    """Right side (Hebrew reading order) = home team."""
    d.rounded_rectangle((150, y, 930, y + 200), radius=26, fill=(12, 12, 20), outline=GOLD, width=6)
    d.text((780, y + 55), home, font=F(44), fill=(190, 210, 255), anchor="mm")
    d.text((300, y + 55), away, font=F(44), fill=(255, 220, 160), anchor="mm")
    d.text((540, y + 130), f"{sa} : {sh}", font=F(100), fill=GOLD, anchor="mm")
    if top: d.text((540, y + 45), top, font=F(34), fill=WHITE, anchor="mm")


def spiegler(d, x, y, s, t, arms="up", face="smile"):
    plr(d, x, y, s, t, ISR, arms=arms, face=face, num="10", ncol=ISRN)


def make_cover(t=0.0):
    im = stadium(); d = ImageDraw.Draw(im)
    goal(d, 120, 860, 520, 1110)
    ball(d, 300, 1000, 30)
    spiegler(d, 650, 1320, 1.7, t, arms="up")
    return cover(cinematic(im, light=(500, 1050), warm=(255, 230, 170)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: one goal, ever
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 110, 880, 480, 1120)
        ball(d, 280, 1020, 28)
        spiegler(d, 640, 1320, 1.45, t, arms="up")
        im = cinematic(im, light=(420, 1050), warm=(255, 230, 170)); d = ImageDraw.Draw(im)
        big(d, 540, 330, "1", 300)
        if p > 0.35: tag(d, 540, 560, "גול במונדיאל", 90, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.1 * ease(p), 420, 1000, shake=7 if 0.35 < p < 0.5 else 0, t=t)
    if k == 2:  # Mexico 1970, coach Scheffer, three sessions a day
        im = stadium(); d = ImageDraw.Draw(im)
        shadow(d, 240, 1300, 1.3)
        person(d, 240, 1300, 1.3, t, body=COACH, hair="dark", arms="point", face="smile")
        for i in range(3):
            plr(d, 470 + i * 150, 1260 + 25 * math.sin(t * 5 + i), 1.0, t, ISR, arms="up" if (int(t * 2) + i) % 2 else "down", num=str(i + 2), ncol=ISRN)
        im = cinematic(im, light=(460, 1000), warm=(255, 225, 170)); d = ImageDraw.Draw(im)
        tag(d, 540, 270, "מקסיקו 1970", 76, fill=GOLD, tcol=NAVY)
        if p > 0.2: tag(d, 540, 430, "הפעם הראשונה – והיחידה", 60)
        if p > 0.62:
            n = 1 + min(2, int((p - 0.62) * 12))
            big(d, 540, 640, f"{n} אימונים ביום", 96)
        return punch(im, 1 + 0.06 * ease(p), 460, 1000, t=t)
    if k == 3:  # Puebla: Uruguay 2–0
        im = stadium(); d = ImageDraw.Draw(im)
        plr(d, 280, 1310, 1.3, t, ISR, arms="down", face="wow", num="10", ncol=ISRN)
        plr(d, 620, 1290, 1.35, t, URU, arms="up", num="9", ncol=URUN)
        ball(d, 450, 1300, 28)
        im = cinematic(im, light=(460, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 250, "משחק 1 · פואבלה", 60)
        sc = 0 if p < 0.35 else (1 if p < 0.55 else 2)
        board(d, "ישראל", "אורוגוואי", 0, sc, y=340)
        if p > 0.7: tag(d, 540, 640, "לא נשברים!", 84, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.05 * ease(p), 460, 1000, shake=5 if 0.35 < p < 0.42 or 0.55 < p < 0.62 else 0, t=t)
    if k == 4:  # Toluca: Sweden 53', Spiegler 55'
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 90, 860, 470, 1120)
        shot = p > 0.55
        plr(d, 280, 1150, 1.0, t, SWE, arms="up" if shot else "down", face="wow" if shot else "smile", num="1", ncol=SWEN)
        spiegler(d, 540, 1290, 1.35, t, arms="up" if p > 0.75 else "point", face="smile")
        q = ease(min(1, max(0, (p - 0.55) * 4)))
        ball(d, 480 - q * 280, 1250 - q * 230 - math.sin(q * math.pi) * 140, 30)
        im = cinematic(im, light=(400, 1000), warm=(255, 230, 170)); d = ImageDraw.Draw(im)
        tag(d, 540, 240, "משחק 2 · טולוקה", 60)
        if p < 0.3:
            board(d, "ישראל", "שוודיה", 0, 0, y=330)
        elif p < 0.62:
            board(d, "ישראל", "שוודיה", 0, 1, y=330); tag(d, 540, 620, "דקה 53", 70)
        else:
            board(d, "ישראל", "שוודיה", 1, 1, y=330)
            tag(d, 540, 620, "דקה 55 – שפיגלר!", 66, fill=GOLD, tcol=NAVY)
            if p > 0.75: tag(d, 540, 790, "גול!!!", 110, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.16 * ease(max(0, p - 0.62) * 3), 360, 1000, shake=10 if 0.62 < p < 0.78 else 0, t=t)
    if k == 5:  # Italy 0–0, then Italy reach the final
        im = stadium(); d = ImageDraw.Draw(im)
        goal(d, 110, 880, 500, 1130)
        plr(d, 300, 1180, 1.15, t, (40, 150, 90), arms="up", face="wow", num="1", ncol=(255, 230, 120))
        plr(d, 680, 1300, 1.35, t, ITA, arms="point", num="9", ncol=ITAN)
        ball(d, 320 + 20 * math.sin(t * 6), 960, 28)
        im = cinematic(im, light=(420, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 240, "משחק 3 · אלופת אירופה", 56)
        board(d, "ישראל", "איטליה", 0, 0, y=330)
        if p > 0.55: tag(d, 540, 630, "איטליה – עד הגמר!", 76, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 420, 1000, shake=6 if 0.55 < p < 0.65 else 0, t=t)
    if k == 6:  # 56 years later – question + tomorrow
        im = stadium(); d = ImageDraw.Draw(im)
        spiegler(d, 330, 1320, 1.5, t, arms="up")
        ball(d, 520, 1300, 30)
        im = cinematic(im, light=(420, 1050), warm=(255, 230, 170)); d = ImageDraw.Draw(im)
        if p < 0.3:
            big(d, 540, 320, "56 שנה", 170)
            tag(d, 540, 520, "עדיין הגול היחיד", 72, fill=RED, tcol=WHITE)
        else:
            tag(d, 540, 280, "1 – הגול נגד שוודיה", 60, fill=GOLD, tcol=NAVY)
            tag(d, 540, 420, "2 – ה-0:0 מול איטליה", 60, fill=GOLD, tcol=NAVY)
            if p > 0.72: tag(d, 540, 590, "מחר: הכלב שמצא את הגביע", 52, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 420, 1000, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.3), (1, 1.6), (2, 3), (2, 10), (3, 6), (4, 3), (4, 10), (5, 8), (6, 2), (6, 11)]
        durs = {1: 2.1, 2: 11.6, 3: 8.2, 4: 13.0, 5: 11.2, 6: 13.0}
        starts = [0, 2.1, 13.7, 21.9, 34.9, 46.1]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = "/tmp/claude-0/-home-claude-kapsulot-zman-media/e6fdf92c-bc32-52ad-add0-61afe6af2b32/scratchpad"
        os.makedirs(sp, exist_ok=True)
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=62)
            doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 58, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f057_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (4 * 216, 384)); o.save(f"{sp}/f057.jpg")
    else:
        total = render_video(D, 6, scene, SUBS, os.path.join(D, "..", "057.mp4"), ROOT, SUB_SIZE=62, TEMPO=1.14, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
