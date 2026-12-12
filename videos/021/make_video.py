"""Video 021 (long, default Speko voice) – לכידת אייכמן 1960: זר הפרחים שחשף אותו. Same look as 019.
Facts (Yad Vashem, History.com, Times of Israel, Aspects of History): 'Ricardo Klement' worked at a Mercedes-Benz plant
and took the same bus home every evening to Garibaldi St., San Fernando; tip from Lothar Hermann, a Holocaust survivor,
whose daughter Sylvia dated Eichmann's son (who boasted); Mossad confirmed his identity when he brought flowers home
on 21 Mar 1960 – Eichmann's silver wedding anniversary; captured 11 May 1960 near a 'broken-down' car; hidden in a
safe house while Argentina marked 150 years since the May Revolution; flown out 20 May on El Al, drugged and dressed as
crew; the plane nearly ran out of fuel before Dakar; Ben-Gurion announced it in the Knesset on 23 May 1960."""
import os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, big, sky_night, israel_flag, jumbo, BLUE = v019.tag, v019.big, v019.sky_night, v019.israel_flag, v019.jumbo, v019.BLUE

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "זר פרחים אחד חשף את הנאצי הכי מבוקש",
    2: "ארגנטינה 1960: \"ריקרדו קלמנט\", מפעל מרצדס, אותו אוטובוס",
    3: "הבן מתרברב – ואבא של החברה, ניצול שואה, מבין",
    4: "21 במרץ: פרחים ביום הנישואים של אדולף אייכמן",
    5: "11 במאי, רחוב גריבלדי: תוך שניות הוא בפנים",
    6: "9 ימים בבית מסתור – ואף אחד לא יודע",
    7: "20 במאי: מורדם, במדים של צוות אל על",
    8: "בדרך לדקאר – הדלק כמעט נגמר",
    9: "23 במאי, בן גוריון בכנסת: אייכמן נמצא בישראל",
}
COVER = ("1960", "זר פרחים אחד", "חשף את הנאצי הכי מבוקש", "המוסד")
F = lambda n: ImageFont.truetype(FB, n)
COAT = (70, 72, 80)


def street(t, lamp=True):
    im = sky_night(t, 6); d = ImageDraw.Draw(im)
    d.rectangle((0, 1180, W, H), fill=(40, 40, 52)); d.rectangle((0, 1180, W, 1200), fill=(80, 80, 92))
    for i, (hx, hw, hh) in enumerate(((40, 260, 300), (330, 300, 360), (670, 330, 280))):
        d.rectangle((hx, 1180 - hh, hx + hw, 1180), fill=(70, 62, 60), outline=(100, 90, 85), width=3)
        d.polygon([(hx - 20, 1180 - hh), (hx + hw / 2, 1180 - hh - 90), (hx + hw + 20, 1180 - hh)], fill=(95, 50, 45))
        d.rectangle((hx + hw / 2 - 40, 1180 - 150, hx + hw / 2 + 40, 1180), fill=(45, 35, 30))
        d.rectangle((hx + 30, 1180 - hh + 60, hx + 100, 1180 - hh + 130), fill=(240, 200, 110) if (i + int(t)) % 3 else (60, 60, 80))
    if lamp:
        d.line((960, 1180, 960, 760), fill=(90, 90, 100), width=12)
        d.ellipse((925, 730, 995, 790), fill=(255, 225, 150))
    return im


def flowers(d, x, y, s=1.0):
    d.polygon([(x - 26 * s, y), (x + 26 * s, y), (x + 6 * s, y + 70 * s), (x - 6 * s, y + 70 * s)], fill=(235, 230, 210))
    for i, (fx, fy) in enumerate(((-22, -10), (0, -30), (22, -10), (-10, -40), (12, -44))):
        c = [(230, 60, 80), (250, 200, 60), (240, 120, 170), (230, 60, 80), (250, 240, 240)][i]
        d.ellipse((x + fx * s - 16 * s, y + fy * s - 16 * s, x + fx * s + 16 * s, y + fy * s + 16 * s), fill=c)


def klement(d, x, y, s=1.0, t=0.0, arms="hold", face="smile", bouquet=True, walk=0.0):
    yy = y - abs(math.sin(t * 6)) * 6 * s * walk
    person(d, x, yy, s, t, body=COAT, hair="dark", arms=arms, face=face)
    hx, hy = x, yy - 205 * s  # hat
    d.rectangle((hx - 52 * s, hy - 40 * s, hx + 52 * s, hy - 30 * s), fill=(35, 35, 40))
    d.rounded_rectangle((hx - 34 * s, hy - 88 * s, hx + 34 * s, hy - 34 * s), radius=int(10 * s), fill=(35, 35, 40))
    for sx in (-1, 1): d.ellipse((hx + sx * 15 * s - 11 * s, hy - 12 * s, hx + sx * 15 * s + 11 * s, hy + 6 * s), outline=INK, width=max(2, int(3 * s)))
    if bouquet: flowers(d, x + 70 * s, yy - 120 * s, s * 1.1)


def bus(d, x, y, s=1.0, t=0.0):
    d.rounded_rectangle((x - 300 * s, y - 230 * s, x + 300 * s, y - 40 * s), radius=int(30 * s), fill=(210, 160, 50))
    d.rectangle((x - 300 * s, y - 120 * s, x + 300 * s, y - 100 * s), fill=(150, 60, 40))
    for i in range(7):
        wx = x - 260 * s + i * 78 * s
        d.rectangle((wx, y - 210 * s, wx + 60 * s, y - 140 * s), fill=(250, 230, 160))
    for wx in (-190, 190):
        d.ellipse((x + wx * s - 48 * s, y - 88 * s, x + wx * s + 48 * s, y + 8 * s), fill=(25, 25, 30))
        d.ellipse((x + wx * s - 20 * s, y - 60 * s, x + wx * s + 20 * s, y - 20 * s), fill=(120, 120, 130))
    d.ellipse((x + 280 * s, y - 100 * s, x + 310 * s, y - 70 * s), fill=(255, 240, 180))


def car(d, x, y, s=1.0, hood=False):
    d.rounded_rectangle((x - 230 * s, y - 120 * s, x + 230 * s, y - 40 * s), radius=int(30 * s), fill=(30, 30, 38))
    d.rounded_rectangle((x - 130 * s, y - 190 * s, x + 110 * s, y - 110 * s), radius=int(30 * s), fill=(30, 30, 38))
    d.rectangle((x - 110 * s, y - 175 * s, x - 15 * s, y - 120 * s), fill=(80, 100, 130)); d.rectangle((x, y - 175 * s, x + 90 * s, y - 120 * s), fill=(80, 100, 130))
    for wx in (-140, 140):
        d.ellipse((x + wx * s - 45 * s, y - 85 * s, x + wx * s + 45 * s, y + 5 * s), fill=(15, 15, 18))
        d.ellipse((x + wx * s - 18 * s, y - 58 * s, x + wx * s + 18 * s, y - 22 * s), fill=(140, 140, 150))
    if hood: d.polygon([(x + 120 * s, y - 120 * s), (x + 230 * s, y - 120 * s), (x + 170 * s, y - 230 * s)], fill=(45, 45, 55))


def ben_gurion(d, x, y, s=1.0, t=0.0, arms="point"):
    person(d, x, y, s, t, body=(225, 225, 215), hair="none", arms=arms, face="smile")
    hx, hy = x, y - 205 * s
    for sx in (-1, 1):  # famous white side tufts, sticking out sideways
        for k in range(4):
            cx_ = hx + sx * (52 + k * 16) * s; cy_ = hy - (18 + k * 9) * s
            d.ellipse((cx_ - 22 * s, cy_ - 18 * s, cx_ + 22 * s, cy_ + 18 * s), fill=(250, 250, 250))


def make_cover(t=0.0):
    im = street(t); d = ImageDraw.Draw(im)
    klement(d, 640, 1300, 1.5, t, arms="hold")
    return cover(cinematic(im, light=(640, 1150), warm=(255, 215, 150)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # man with flowers under a lamp, '?' over his head
        im = street(t); d = ImageDraw.Draw(im)
        klement(d, 360 + p * 220, 1330, 1.5, t, walk=1.0)
        big(d, 540, 330, "?", 230, col=RED)
        tag(d, 540, 520, "הנאצי הכי מבוקש", 64, fill=RED, tcol=WHITE)
        return cinematic(im, light=(560, 1100), warm=(255, 215, 150))
    if k == 2:  # Argentina 1960, the same bus every evening
        im = street(t); d = ImageDraw.Draw(im)
        big(d, 540, 300, "1960", 190)
        tag(d, 540, 460, "ריקרדו קלמנט", 62)
        bx = -400 + ease(min(1, p * 1.6)) * 900
        bus(d, bx, 1230, 1.0, t)
        if p > 0.6: klement(d, 820, 1330, 1.15, t, bouquet=False)
        d.rectangle((60, 980, 300, 1060), fill=(240, 240, 235)); d.text((180, 1020), "MERCEDES-BENZ", font=F(26), fill=INK, anchor="mm")
        return cinematic(im, light=(540, 1100))
    if k == 3:  # the son boasts; the girl's father understands
        im = night_room_bg(); d = ImageDraw.Draw(im)
        person(d, 230, 1360, 1.45, t, body=(120, 60, 60), hair="dark", arms="up", face="smile")      # the son
        bubble(d, 260, 760, "אבא שלי...", 0.9, col=(255, 240, 170))
        person(d, 530, 1360, 1.3, t, body=(170, 120, 190), hair="wild", arms="down", face="wow")      # the daughter
        person(d, 850, 1360, 1.5, t, body=(90, 100, 120), hair="none", arms="down", face="wow")        # her father
        d.rounded_rectangle((785, 1030, 915, 1072), radius=14, fill=(20, 20, 25))                       # dark glasses
        if p > 0.45:
            bubble(d, 880, 760, "!", 1.0, col=WHITE)
            tag(d, 540, 400, "ניצול שואה מבין", 66, fill=RED, tcol=WHITE)
        return cinematic(im, light=(560, 1050))
    if k == 4:  # 21 March: flowers on the wedding anniversary
        im = street(t); d = ImageDraw.Draw(im)
        big(d, 540, 300, "21.3", 190)
        klement(d, 430, 1360, 1.55, t, arms="hold")
        person(d, 720, 1360, 1.4, t, body=(150, 90, 120), hair="wild", arms="down", face="smile")     # his wife at the door
        if p > 0.35:
            binoculars_eye(d, 180, 640, 1.0)
            tag(d, 540, 460, "יום הנישואים של אייכמן", 56, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(560, 1100))
        return punch(im, 1 + 0.08 * ease(max(0, p - 0.35) * 3), 560, 1050, t=t)
    if k == 5:  # 11 May: broken-down car, the bus, seconds
        im = street(t); d = ImageDraw.Draw(im)
        big(d, 540, 300, "11.5", 190)
        tag(d, 540, 460, "רחוב גריבלדי", 62)
        car(d, 740, 1330, 1.0, hood=p < 0.6)
        if p < 0.4:
            bus(d, -300 + p / 0.4 * 600, 1230, 0.8, t)
        if p < 0.65:
            klement(d, 200 + p * 500, 1330, 1.05, t, bouquet=False, walk=1.0)
        else:
            d.rectangle((560, 1140, 640, 1215), fill=(30, 30, 38))  # door shut
            tag(d, 540, 600, "תוך שניות", 74, fill=RED, tcol=WHITE)
        im = cinematic(im, light=(620, 1150))
        return punch(im, 1 + 0.12 * ease(max(0, p - 0.62) * 4), 700, 1150, shake=7 if 0.62 < p < 0.8 else 0, t=t)
    if k == 6:  # 9 days hidden; Argentina celebrates
        im = sky_night(t, 7); d = ImageDraw.Draw(im)
        days = 1 + int(8 * ease(min(1, p * 1.2)))
        big(d, 540, 300, f"{days}", 220)
        tag(d, 540, 470, "ימים בבית מסתור", 62)
        d.rectangle((300, 900, 780, 1250), fill=(60, 55, 60)); d.polygon([(270, 900), (540, 740), (810, 900)], fill=(85, 45, 40))
        d.rectangle((420, 990, 520, 1080), fill=(240, 200, 110)); d.rectangle((600, 1100, 680, 1250), fill=(40, 30, 25))
        d.rectangle((0, 1250, W, H), fill=(35, 35, 45))
        for i in range(4):  # fireworks: Argentina 150
            ph = (t * 0.7 + i * 0.37) % 1.0; cx, cy = 140 + i * 270, 760 - i % 2 * 60
            col = [(120, 190, 255), (255, 255, 255), (255, 210, 80), (120, 190, 255)][i]
            for j in range(12):
                a = j * math.pi / 6; r = 30 + 120 * ph
                d.ellipse((cx + math.cos(a) * r - 6, cy + math.sin(a) * r - 6, cx + math.cos(a) * r + 6, cy + math.sin(a) * r + 6), fill=col)
        if p > 0.5: tag(d, 540, 600, "ארגנטינה חוגגת 150", 54, fill=WHITE)
        return cinematic(im, light=(470, 1030), warm=(255, 210, 140))
    if k == 7:  # 20 May: El Al, drugged, in crew uniform
        im = sky_night(t, 8); d = ImageDraw.Draw(im)
        big(d, 540, 300, "20.5", 190)
        d.rectangle((0, 1240, W, H), fill=(45, 45, 55))
        jumbo(d, 600, 1050, 0.95, t, gear=True)
        for i, x in enumerate((180, 290, 400)):
            person(d, x + p * 120, 1330, 0.8, t, body=(30, 60, 130), hair="dark", arms="down", face="smile" if i != 1 else "sad")
        if p > 0.4: tag(d, 540, 460, "מדים של אל על", 64, fill=BLUE, tcol=WHITE)
        return cinematic(im, light=(540, 1150), warm=(200, 215, 255))
    if k == 8:  # the fuel nearly ran out
        im = sky_night(t, 9); d = ImageDraw.Draw(im)
        jumbo(d, 540 + math.sin(t * 2) * 20, 760, 0.9, t)
        cx, cy, r = 540, 1150, 170
        d.pieslice((cx - r, cy - r, cx + r, cy + r), 200, 340, fill=(30, 34, 50))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), 200, 225, fill=RED)
        a = math.radians(330 - 118 * ease(p))
        d.line((cx, cy, cx + math.cos(a) * (r - 20), cy + math.sin(a) * (r - 20)), fill=WHITE, width=10)
        d.text((cx, cy + 50), "דלק", font=F(52), fill=WHITE, anchor="mm", direction="rtl")
        tag(d, 540, 330, "כמעט נגמר הדלק", 70, fill=RED, tcol=WHITE)
        if p > 0.6: tag(d, 540, 470, "דקאר, אפריקה", 56, fill=WHITE)
        im = cinematic(im, light=(540, 900), warm=(255, 180, 140))
        return punch(im, 1 + 0.1 * ease(p), 540, 1050, shake=5 if p > 0.6 else 0, t=t)
    if k == 9:  # 23 May: the Knesset announcement
        im = vgrad((40, 34, 30), (90, 70, 50)); d = ImageDraw.Draw(im)
        big(d, 540, 300, "23.5.1960", 140)
        israel_flag(d, 720, 700, 1.4, t)
        d.rectangle((300, 1120, 620, 1300), fill=(120, 80, 50)); d.rectangle((280, 1100, 640, 1130), fill=(150, 100, 60))
        ben_gurion(d, 460, 1120, 1.2, t, arms="point")
        d.rectangle((0, 1300, W, H), fill=(70, 50, 35))
        if p > 0.3: tag(d, 540, 470, "אייכמן נמצא בישראל", 66, fill=GOLD, tcol=NAVY)
        return cinematic(im, light=(500, 1000), warm=(255, 220, 160))


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        shots = [(1, 0.4), (1, 2.8), (2, 2), (2, 7), (3, 2), (3, 6), (4, 2), (4, 6), (5, 2), (5, 6.5), (6, 3), (6, 7), (7, 5), (8, 5), (9, 2), (9, 7)]
        o = Image.new("RGB", (216 * 8, 384 * 2))
        for i, (k, lt) in enumerate(shots):
            dd = {1: 3.5, 2: 9, 3: 7, 4: 8.5, 5: 8, 6: 9, 7: 6, 8: 8, 9: 8}[k]
            im = scene(k, lt, dd, 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=90, x1=W - 90, size=66)
            o.paste(im.resize((216, 384)), ((i % 8) * 216, (i // 8) * 384))
        o.save("/tmp/f021.jpg")
        make_cover().resize((432, 768)).save("/tmp/c021.jpg")
    else:
        total = render_video(D, 9, scene, SUBS, os.path.join(D, "..", "021.mp4"), ROOT, SUB_SIZE=60, DOCTOR=True, WHO="boy", PROP="magnifier")
        print(f"{total:.1f}s")
