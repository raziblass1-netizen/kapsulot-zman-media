"""Video 060 (football short, Doctor Roni, original soniox voice) – אוטורינו באראסי החביא את גביע העולם בקופסת נעליים מתחת למיטה.
Promised in the promo of 059. Facts: Wikipedia 'Ottorino Barassi' (Italy won the 1938 World Cup; the next one came 12 years
later because of WWII, so he had the Jules Rimet trophy until the 1950 World Cup; "He secretly took the trophy home from a
bank in Rome" and "kept it under his bed in a shoebox so that the Nazi troops in Italy would not find it"; Italian FA
commissioner 1944-46, president 1946-58); Vice (Keph Senett, 2016): "When Nazi soldiers broke into his apartment, they
failed to discover it"; FourFourTwo (2013): "a place they failed to look when searching the Italian official's property".
FourFourTwo calls him FIFA vice-president but Wikipedia does not, so the script only says "from the Italian football federation".
Promo: Pelé's 1000th goal, 19.11.1969, penalty at the Maracanã against Vasco da Gama (History.com, FIFA, CBF)."""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
_s = importlib.util.spec_from_file_location("v058", os.path.join(ROOT, "videos", "058", "make_video.py"))
v058 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v058)
stadium, shadow, tag, big, trophy = v058.stadium, v058.shadow, v058.tag, v058.big, v058.trophy

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    1: "גביע העולם – בקופסת נעליים",
    2: "איטליה זוכה – 1938",
    3: "באראסי מחביא מתחת למיטה",
    4: "חיפשו... ולא מצאו!",
    5: "1. מתחת למיטה 2. במקרר",
}
COVER = ("מתחת למיטה", "גביע העולם הוחבא בקופסה", "והחיילים לא מצאו!", "דוקטור רוני – כדורגל")
F = lambda n: ImageFont.truetype(FB, n)
ITA, ITAN = (30, 80, 190), (255, 255, 255)    # Italy blue shirts (no logos)
GREY, GREYD = (95, 100, 95), (65, 70, 65)     # German army field-grey (no symbols)
SUIT = (55, 50, 60)
BOX, BOXD = (190, 140, 90), (130, 90, 55)
QUILT, QUILTD = (150, 40, 50), (110, 25, 35)

# ------------------------------------------------------------------ background: bedroom in Rome at night
_BG = {}
def bedroom():
    """Rome apartment at night: window with domes, a Colosseum silhouette, cypress trees, moon and stars;
    striped wallpaper, wardrobe, lamp, wooden floor."""
    if "b" in _BG: return _BG["b"].copy()
    im = vgrad((48, 40, 52), (78, 62, 58)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.rectangle((x, 0, x + 26, 1000), fill=(56, 46, 58))  # wallpaper stripes
    wx0, wy0, wx1, wy1 = 360, 180, 1010, 760
    win = vgrad((12, 18, 55), (70, 55, 110), h=wy1 - wy0, w=wx1 - wx0).convert("RGB"); wd = ImageDraw.Draw(win)
    rnd = np.random.RandomState(4)
    for i in range(45):
        x, y = rnd.randint(0, wx1 - wx0), rnd.randint(0, 240); wd.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(240, 235, 220))
    wd.ellipse((470, 50, 550, 130), fill=(250, 242, 210))  # moon
    # far hills
    pts = [(0, 580)] + [(x, 400 - 30 * math.sin(x / 90) - 15 * math.sin(x / 33)) for x in range(0, 660, 20)] + [(650, 580)]
    wd.polygon(pts, fill=(38, 40, 78))
    # big dome (St Peter's-like) + small domes
    wd.rectangle((70, 330, 250, 470), fill=(30, 32, 64)); wd.chord((80, 220, 240, 420), 180, 360, fill=(30, 32, 64))
    wd.rectangle((150, 190, 170, 230), fill=(30, 32, 64))
    wd.chord((420, 330, 500, 410), 180, 360, fill=(32, 34, 66)); wd.rectangle((420, 370, 500, 470), fill=(32, 34, 66))
    # Colosseum-like ring with arches
    wd.rectangle((270, 360, 420, 470), fill=(44, 42, 70))
    for r in range(3):
        for c in range(6):
            ax = 280 + c * 24; ay = 372 + r * 32
            wd.rectangle((ax, ay, ax + 12, ay + 20), fill=(250, 205, 120) if (r + c) % 3 else (25, 25, 45))
    # houses with lit windows
    for i in range(12):
        bx = i * 56; bh = 50 + (i * 31) % 70
        wd.rectangle((bx, 580 - bh, bx + 50, 580), fill=(28, 26, 46))
        for yy in range(580 - bh + 10, 570, 20):
            if rnd.rand() > 0.4: wd.rectangle((bx + 18, yy, bx + 30, yy + 10), fill=(250, 210, 120))
    for cx in (40, 600, 560):  # cypress trees
        wd.ellipse((cx - 18, 400, cx + 18, 580), fill=(18, 35, 30))
    im.paste(win, (wx0, wy0))
    d.rectangle((wx0, wy0, wx1, wy1), outline=(120, 95, 70), width=14)
    d.line(((wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1), fill=(120, 95, 70), width=10)
    d.line((wx0, 470, wx1, 470), fill=(120, 95, 70), width=8)
    for x in (320, 940):  # curtains
        d.rectangle((x, 160, x + 110, 820), fill=(40, 80, 70)); [d.line((x + k, 160, x + k, 820), fill=(28, 60, 52), width=4) for k in range(15, 110, 30)]
    # wardrobe on the left
    d.rectangle((30, 300, 300, 1000), fill=(95, 62, 40), outline=(60, 38, 25), width=8)
    d.line((165, 310, 165, 990), fill=(60, 38, 25), width=6)
    for x in (145, 185): d.ellipse((x - 8, 640, x + 8, 656), fill=GOLD)
    d.rectangle((0, 1000, W, H), fill=(110, 72, 45))
    for y in range(1030, H, 70): d.line((0, y, W, y), fill=(88, 56, 34), width=3)
    im = im.convert("RGB"); _BG["b"] = im
    return im.copy()


def bed(d, x0=120, y=1150, box=0.0, lid=0.0, glow=False, s=1.0):
    """Bed seen from the side (x0 = left end, y = floor). box 0..1 = shoebox slid in under it (from the right).
    Draws the shoebox first, so the bed's frame sits over it."""
    w = 620
    bx = x0 + 120 + 600 * (1 - box)  # shoebox slides in from the right
    if box > 0:
        shoebox(d, bx, y - 6, 1.0, lid=lid, glow=glow)
    d.rectangle((x0, y - 330, x0 + 40, y), fill=(120, 80, 50), outline=(80, 50, 30), width=4)  # headboard post
    d.rectangle((x0 + w - 30, y - 230, x0 + w, y), fill=(120, 80, 50), outline=(80, 50, 30), width=4)
    d.rectangle((x0, y - 200, x0 + w, y - 150), fill=(120, 80, 50))  # frame
    d.rounded_rectangle((x0 + 30, y - 280, x0 + w - 20, y - 190), radius=24, fill=(235, 230, 215))  # mattress
    d.rounded_rectangle((x0 + 50, y - 330, x0 + 210, y - 270), radius=24, fill=(250, 248, 240))  # pillow
    d.polygon([(x0 + 200, y - 300), (x0 + w - 10, y - 300), (x0 + w + 10, y - 175), (x0 + 190, y - 175)], fill=QUILT)  # quilt
    for k in range(4): d.line((x0 + 260 + k * 90, y - 300, x0 + 255 + k * 90, y - 178), fill=QUILTD, width=4)
    return bx


def shoebox(d, x, y, s=1.0, lid=0.0, glow=False):
    """Shoebox standing on the floor, (x, y) = bottom-left. lid 0..1 lifts the lid off."""
    w, h = 220 * s, 95 * s
    if glow and lid > 0.2:
        for r in range(5, 0, -1):
            d.ellipse((x + w / 2 - 40 * r, y - h - 30 * r, x + w / 2 + 40 * r, y - h + 20 * r), outline=(255, 225, 130))
    if lid > 0.3:  # the cup peeking out
        trophy(d, x + w / 2, y - h + 70 * s * (1 - lid) + 40 * s, 0.38 * s)
    d.rectangle((x, y - h, x + w, y), fill=BOX, outline=BOXD, width=4)
    d.rectangle((x + 70 * s, y - h + 25 * s, x + 150 * s, y - h + 60 * s), fill=(240, 230, 200))  # label
    ly = y - h - 70 * s * lid; lx = x - 20 * s * lid
    d.rectangle((lx - 8, ly - 22 * s, lx + w + 8, ly), fill=(205, 155, 100), outline=BOXD, width=4)


def barassi(d, x, y, s, t, arms="down", face="smile"):
    shadow(d, x, y, s)
    person(d, x, y, s, t, body=SUIT, hair="dark", arms=arms, face=face, mustache=False, tie=(150, 30, 40))
    hx, hy = x, y - 205 * s
    d.ellipse((hx - 30 * s, hy - 2 * s, hx - 6 * s, hy + 14 * s), outline=INK, width=3)  # round glasses
    d.ellipse((hx + 6 * s, hy - 2 * s, hx + 30 * s, hy + 14 * s), outline=INK, width=3)


def trooper(d, x, y, s, t, walk=False, torch=False, face="smile", arms="down"):
    shadow(d, x, y, s)
    soldier(d, x, y, s, t, walk=walk, arms=arms, face=face, helmet=GREY)
    if torch:
        tx, ty = torch if isinstance(torch, tuple) else (x - 330 * s, y - 10 * s)
        d.polygon([(x - 40 * s, y - 130 * s), (tx - 90, ty - 120), (tx + 90, ty + 120)], fill=(215, 200, 140))
        d.ellipse((tx - 100, ty - 130, tx + 100, ty + 130), fill=(230, 215, 150))
        d.rectangle((x - 58 * s, y - 140 * s, x - 30 * s, y - 120 * s), fill=(50, 50, 55))


def night(im, light=(420, 950), strength=0.85):
    return cinematic(im, light=light, warm=(255, 215, 160), strength=strength)


# ------------------------------------------------------------------ cover + scenes
def make_cover(t=0.0):
    im = bedroom(); d = ImageDraw.Draw(im)
    bed(d, 80, 1150, box=0.55, lid=0.8, glow=True)
    return cover(night(im, (420, 1080)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:  # hook: the shoebox under the bed, lid pops, the cup shines
        im = bedroom(); d = ImageDraw.Draw(im)
        bed(d, 80, 1150, box=0.55, lid=ease(p * 1.6), glow=p > 0.35)
        im = night(im, (430, 1080)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "גביע העולם", 110, fill=GOLD, tcol=NAVY)
        if p > 0.25: tag(d, 540, 470, "בקופסת נעליים!", 96, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.1 * ease(p), 430, 1050, shake=8 if 0.45 < p < 0.6 else 0, t=t)
    if k == 2:  # Italy wins 1938, the cup stays with Italy
        im = stadium(); d = ImageDraw.Draw(im)
        for i, x0 in enumerate((150, 330, 510)):
            shadow(d, x0, 1240, 1.1)
            person(d, x0, 1240, 1.1, t, body=ITA, hair="dark", arms="up", face="smile")
            d.text((x0, 1240 - 120 * 1.1), str(9 + i), font=F(38), fill=ITAN, anchor="mm")
        trophy(d, 330, 1240 - 1.1 * 250, 0.6 + 0.08 * math.sin(t * 4), glow=p > 0.5)
        rnd = np.random.RandomState(int(t * 8) % 50)
        for i in range(40):  # confetti in Italy colours
            x = rnd.randint(0, 720); y = (rnd.randint(0, 1100) + int(t * 300)) % 1100 + 100
            d.rectangle((x, y, x + 12, y + 18), fill=[(30, 150, 70), WHITE, (210, 40, 50), ITA][i % 4])
        im = cinematic(im, light=(330, 1000), warm=(255, 230, 190), strength=0.7); d = ImageDraw.Draw(im)
        tag(d, 540, 260, "איטליה", 96)
        big(d, 540, 470, "1938", int(130 + 30 * ease(p * 3)))
        if p > 0.55: tag(d, 540, 670, "הגביע נשאר אצלה", 72, fill=GOLD, tcol=NAVY)
        return punch(im, 1 + 0.06 * ease(p), 330, 1000, t=t)
    if k == 3:  # WWII: soldiers march past outside; Barassi slides the shoebox under the bed
        im = bedroom(); d = ImageDraw.Draw(im)
        q = ease(min(1, max(0, (p - 0.45) * 2.2)))
        bed(d, 80, 1150, box=q, lid=0.0)
        if p < 0.45:
            barassi(d, 720, 1150, 1.35, t, arms="hold", face="wow")
            shoebox(d, 610, 1150 - 60 * 1.35, 1.0)
        else:
            barassi(d, 720 - 20 * q, 1150, 1.35, t, arms="point", face="smile")
        # soldier helmets marching across the window (silhouettes)
        for j in range(4):
            sx = 1040 - ((t * 120 + j * 150) % 760)
            if 380 < sx < 990:
                d.ellipse((sx - 22, 640, sx + 22, 684), fill=(20, 22, 28)); d.rectangle((sx - 30, 664, sx + 30, 672), fill=(20, 22, 28))
                d.rectangle((sx - 16, 684, sx + 16, 745), fill=(20, 22, 28))
        im = night(im, (520, 1000), 0.9); d = ImageDraw.Draw(im)
        tag(d, 540, 230, "מלחמת העולם השנייה", 72)
        if p < 0.45: tag(d, 540, 390, "אוטורינו באראסי", 84, fill=GOLD, tcol=NAVY)
        else: tag(d, 540, 390, "מתחת למיטה!", 96, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 480, 1000, t=t)
    if k == 4:  # twist: soldiers search the room with a torch – wardrobe open – they miss the bed. punch on the box
        im = bedroom(); d = ImageDraw.Draw(im)
        if p > 0.15:  # wardrobe doors open
            d.rectangle((40, 310, 290, 990), fill=(35, 25, 20))
            for k2 in range(3): d.line((60, 420 + k2 * 160, 270, 420 + k2 * 160), fill=(90, 60, 40), width=8)
        bed(d, 80, 1150, box=1.0)
        trooper(d, 690, 1150, 1.35, t, walk=p < 0.2, torch=(165, 640), face="wow" if p > 0.5 else "smile")
        im = night(im, (330, 900), 0.85); d = ImageDraw.Draw(im)
        if p < 0.45: tag(d, 540, 260, "חיפשו בכל הבית...", 86, fill=GOLD, tcol=NAVY)
        else: tag(d, 540, 260, "לא הסתכלו מתחת למיטה!", 70, fill=RED, tcol=WHITE)
        zoom = 1 + 0.22 * ease(max(0, p - 0.45) * 3)
        return punch(im, zoom, 330, 1100, shake=12 if 0.45 < p < 0.6 else 0, t=t)
    if k == 5:  # ending: 1950 – the cup survived; question; promo
        im = bedroom(); d = ImageDraw.Draw(im)
        bed(d, 80, 1150, box=0.55, lid=1.0, glow=True)
        im = night(im, (430, 1080), 0.85); d = ImageDraw.Draw(im)
        if p < 0.3:
            tag(d, 540, 260, "שרד עד 1950!", 100, fill=GOLD, tcol=NAVY)
        elif p < 0.75:
            tag(d, 540, 240, "איפה אתם הייתם מחביאים?", 62, fill=RED, tcol=WHITE)
            tag(d, 540, 410, "1. מתחת למיטה  2. במקרר", 64, fill=GOLD, tcol=NAVY)
        else:
            tag(d, 540, 260, "1. מתחת למיטה  2. במקרר", 64, fill=GOLD, tcol=NAVY)
            tag(d, 540, 430, "מחר: הגול ה-1000 של פלה", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 430, 1050, t=t)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        shots = [(1, 0.3), (1, 2.0), (2, 1), (2, 6), (3, 2), (3, 9), (4, 1.5), (4, 3.5), (4, 5.2), (5, 2), (5, 10)]
        durs = {1: 2.4, 2: 7.6, 3: 12.3, 4: 5.7, 5: 11.5}
        starts = [0, 2.1, 9.4, 21.4, 26.8]
        o = Image.new("RGB", (216 * 6, 384 * 2))
        sp = sys.argv[2] if len(sys.argv) > 2 else D
        for i, (k, lt) in enumerate(shots):
            im = scene(k, lt, durs[k], 3.0 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=66)
            im = doctor_rig.draw(im, starts[k - 1] + lt, 0.5, starts, 38, who="boy", prop="ball")
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
            im.save(f"{sp}/f060_{i}.jpg")
        o.paste(make_cover().resize((216, 384)), (5 * 216, 384)); o.save(f"{sp}/f060.jpg")
    else:
        total = render_video(D, 5, scene, SUBS, os.path.join(D, "..", "060.mp4"), ROOT, SUB_SIZE=66, TEMPO=1.12, DOCTOR=True, WHO="boy", PROP="ball")
        print(f"{total:.1f}s")
