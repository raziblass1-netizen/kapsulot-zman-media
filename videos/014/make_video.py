"""Video 014 (long) – ויקטור לוסטיג מכר את מגדל אייפל פעמיים (1925)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "פריז 1925: המגדל מחליד, והעיתון נותן רעיון",
    3: "מתחזה לפקיד ממשלתי, שישה סוחרי גרוטאות",
    4: "\"הממשלה מפרקת את המגדל. בסוד!\"",
    5: "סוחר אחד שילם – ולוסטיג ברח לאוסטריה",
    6: "הקונה התבייש, ולא הלך למשטרה",
    7: "חצי שנה אחר כך – מכר אותו שוב!",
}
COVER = ("פעמיים!", "מכר את מגדל אייפל", "ולא היה שלו בכלל", "הנוכלים הכי גדולים")
RUST = (150, 85, 50)
SUIT = (45, 45, 55)

def tower(d, x, y, s=1.0, col=RUST):
    """Eiffel tower, x,y = base center."""
    h = 900 * s
    d.polygon([(x - 260 * s, y), (x - 40 * s, y - h * 0.62), (x - 12 * s, y - h), (x + 12 * s, y - h), (x + 40 * s, y - h * 0.62), (x + 260 * s, y),
               (x + 170 * s, y), (x + 60 * s, y - h * 0.3), (x - 60 * s, y - h * 0.3), (x - 170 * s, y)], fill=col)
    d.chord((x - 150 * s, y - h * 0.28, x + 150 * s, y + h * 0.05), 180, 360, fill=(135, 190, 230) if col == RUST else (40, 50, 80))
    for fy, fw in ((0.3, 150), (0.62, 70)):
        d.rectangle((x - fw * s, y - h * fy - 16 * s, x + fw * s, y - h * fy + 4 * s), fill=tuple(max(0, c - 30) for c in col))
    for i in range(1, 14):  # lattice
        yy = y - h * i / 14; ww = 260 * s * (1 - i / 14) ** 1.6 + 12 * s
        d.line((x - ww, yy, x + ww, yy), fill=tuple(max(0, c - 40) for c in col), width=max(2, int(4 * s)))
    d.line((x, y - h, x, y - h - 60 * s), fill=col, width=int(8 * s))

def lustig(d, x, y, s=1.0, t=0.0, arms="down", face="smile"):
    person(d, x, y, s, t, body=SUIT, hair="dark", arms=arms, face=face, mustache=False, tie=(200, 40, 50))
    hx, hy = x, y - 205 * s  # top hat
    d.rectangle((hx - 55 * s, hy - 40 * s, hx + 55 * s, hy - 28 * s), fill=(20, 20, 25))
    d.rectangle((hx - 32 * s, hy - 110 * s, hx + 32 * s, hy - 36 * s), fill=(20, 20, 25))
    d.rectangle((hx - 32 * s, hy - 58 * s, hx + 32 * s, hy - 46 * s), fill=(150, 30, 40))

def dealer(d, x, y, s=1.0, t=0.0, i=0, face="smile", arms="down"):
    cols = [(120, 90, 60), (70, 100, 70), (90, 80, 120), (130, 70, 70), (80, 110, 130), (110, 110, 90)]
    person(d, x, y, s, t, body=cols[i % 6], hair="dark" if i % 2 else "none", arms=arms, face=face)
    hx, hy = x, y - 205 * s  # flat cap
    d.chord((hx - 40 * s, hy - 46 * s, hx + 40 * s, hy + 4 * s), 180, 360, fill=(60, 60, 65))

def tag(d, x, y, txt, size=70, fill=GOLD, tcol=NAVY):
    f = ImageFont.truetype(FB, size); w = d.textlength(txt, font=f)
    d.rounded_rectangle((x - w / 2 - 34, y - size * 0.75, x + w / 2 + 34, y + size * 0.75), radius=int(size * 0.7), fill=fill)
    d.text((x, y), txt, font=f, fill=tcol, anchor="mm", direction="rtl")

def stamp(im, txt, x, y, q, col=RED, size=110, ang=-12):
    f = ImageFont.truetype(FB, size)
    tmp = Image.new("RGBA", (900, 300), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    w = td.textlength(txt, font=f)
    td.rounded_rectangle((450 - w / 2 - 30, 150 - size * 0.7, 450 + w / 2 + 30, 150 + size * 0.7), radius=20, outline=col + (255,), width=12)
    td.text((450, 150), txt, font=f, fill=col + (255,), anchor="mm", direction="rtl")
    sc = 1.8 - 0.8 * ease(q)
    tmp = tmp.rotate(ang, expand=True, resample=Image.BICUBIC)
    tmp = tmp.resize((int(tmp.width * sc), int(tmp.height * sc)))
    a = tmp.split()[3].point(lambda v: int(v * min(1, q * 3)))
    im.paste(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)), a)

def paris_bg(t, night=False):
    im = night_bg(t) if night else day_bg(); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(9)
    for i in range(9):  # rooftops
        x = i * 130 - 40; h = rnd.randint(160, 300)
        d.rectangle((x, 1300 - h, x + 125, 1300), fill=(205, 195, 175) if not night else (50, 55, 80))
        d.polygon([(x - 5, 1300 - h), (x + 130, 1300 - h), (x + 110, 1300 - h - 50), (x + 15, 1300 - h - 50)], fill=(80, 90, 110))
        for wy in range(1300 - h + 30, 1290, 70):
            d.rectangle((x + 25, wy, x + 50, wy + 35), fill=(70, 80, 100) if not night else (240, 210, 120))
            d.rectangle((x + 75, wy, x + 100, wy + 35), fill=(70, 80, 100) if not night else (240, 210, 120))
    return im

def money(d, x, y, s=1.0):
    d.ellipse((x - 70 * s, y - 80 * s, x + 70 * s, y + 60 * s), fill=(180, 150, 90))
    d.polygon([(x - 30 * s, y - 80 * s), (x + 30 * s, y - 80 * s), (x + 45 * s, y - 115 * s), (x - 45 * s, y - 115 * s)], fill=(180, 150, 90))
    d.line((x - 30 * s, y - 82 * s, x + 30 * s, y - 82 * s), fill=(110, 80, 40), width=int(8 * s))
    d.text((x, y - 5 * s), "₣", font=ImageFont.truetype(FB, int(80 * s)), fill=(90, 60, 25), anchor="mm")

def train(d, x, y, s=1.0):
    d.rounded_rectangle((x - 200 * s, y - 150 * s, x + 120 * s, y - 30 * s), radius=int(20 * s), fill=(40, 70, 50))
    d.rectangle((x + 120 * s, y - 110 * s, x + 220 * s, y - 30 * s), fill=(30, 30, 35))
    d.rectangle((x + 140 * s, y - 180 * s, x + 180 * s, y - 110 * s), fill=(30, 30, 35))
    for wx in (-150, -40, 70, 170):
        d.ellipse((x + wx * s - 32 * s, y - 60 * s, x + wx * s + 32 * s, y + 4 * s), fill=(20, 20, 20))
    for wx in (-160, -80, 0, 80):
        d.rectangle((x + wx * s - 25 * s, y - 130 * s, x + wx * s + 25 * s, y - 85 * s), fill=(230, 220, 170))

def ship(d, x, y, s=1.0):
    d.polygon([(x - 260 * s, y - 100 * s), (x + 260 * s, y - 100 * s), (x + 200 * s, y), (x - 200 * s, y)], fill=(30, 30, 40))
    d.rectangle((x - 180 * s, y - 170 * s, x + 160 * s, y - 100 * s), fill=WHITE)
    for cx in (-90, 0, 90):
        d.rectangle((x + cx * s - 22 * s, y - 260 * s, x + cx * s + 22 * s, y - 170 * s), fill=(200, 60, 50))
        d.rectangle((x + cx * s - 22 * s, y - 260 * s, x + cx * s + 22 * s, y - 240 * s), fill=(20, 20, 25))

def make_cover(t=0.0):
    im = paris_bg(t, night=True); d = ImageDraw.Draw(im)
    tower(d, 700, 1290, 0.95)
    lustig(d, 300, 1290, 1.3, t, arms="point")
    stamp(im, "נמכר!", 700, 1130, 1.0, size=90)
    return cover(cinematic(im, light=(560, 1050)), *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 8:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        tower(d, 330, 1500, 0.25)
        bubble(d, 440, 1280, "?", 0.8, col=(255, 240, 170))
        return im
    if k == 2:
        im = paris_bg(t); d = ImageDraw.Draw(im)
        tower(d, 720, 1290, 0.95, col=(130 + int(20 * math.sin(t * 2)), 80, 50))
        tag(d, 300, 380, "פריז 1925", 76)
        if p > 0.35:
            q = ease((p - 0.35) * 3)
            d.rectangle((90, 760, 520, 1060), fill=(240, 235, 220), outline=INK, width=4)
            d.text((305, 810), "LE JOURNAL", font=ImageFont.truetype(FB, 44), fill=INK, anchor="mm")
            d.text((305, 880), "המגדל מחליד", font=ImageFont.truetype(FB, 46), fill=RED, anchor="mm", direction="rtl")
            d.text((305, 940), "התיקון יקר מדי!", font=ImageFont.truetype(FB, 40), fill=INK, anchor="mm", direction="rtl")
            for ly in range(985, 1045, 18): d.line((120, ly, 490, ly), fill=(170, 170, 170), width=5)
            if p > 0.7:
                lustig(d, 330, 1290, 1.0, t, arms="hold", face="wow")
                bubble(d, 460, 690, "רעיון!", 0.8, col=(255, 240, 170))
        return im
    if k == 3:
        im = paris_bg(t); d = ImageDraw.Draw(im)
        d.rectangle((120, 600, 960, 1290), fill=(225, 210, 180), outline=(150, 120, 70), width=8)
        d.rectangle((120, 600, 960, 700), fill=(110, 30, 40))
        d.text((540, 650), "HÔTEL DE CRILLON", font=ImageFont.truetype(FB, 54), fill=GOLD, anchor="mm")
        tag(d, 540, 420, "\"פקיד ממשלתי\"", 70)
        lustig(d, 540, 1000, 1.0, t, arms="point")
        n = min(6, int(1 + p * 8))
        for i in range(n):
            x = 200 + i * 136; dealer(d, x, 1270, 0.75, t, i)
        if p > 0.6: tag(d, 540, 540, "6 סוחרי גרוטאות", 54, fill=WHITE)
        return im
    if k == 4:
        im = paris_bg(t); d = ImageDraw.Draw(im)
        tower(d, 540, 1290, 0.95)
        tag(d, 540, 380, "7,000 טון ברזל", 76)
        if p > 0.15: tag(d, 540, 520, "למכירה!", 66, fill=WHITE)
        if p > 0.5: stamp(im, "סודי!", 540, 900, (p - 0.5) * 4)
        return im
    if k == 5:
        if p < 0.5:
            im = paris_bg(t); d = ImageDraw.Draw(im)
            dealer(d, 330, 1270, 1.2, t, 0, arms="hold")
            lustig(d, 730, 1270, 1.2, t, arms="hold")
            money(d, 430 + ease(p * 2.5) * 200, 860, 1.0)
            tag(d, 540, 420, "עשרות אלפי פרנקים", 64)
            return im
        q = (p - 0.5) * 2
        im = day_bg(); d = ImageDraw.Draw(im)
        d.rectangle((0, 1270, W, 1290), fill=(90, 80, 70))
        train(d, -150 + q * 900, 1270, 1.2)
        tag(d, 540, 420, "לוסטיג ברח לאוסטריה", 66, fill=RED, tcol=WHITE)
        return im
    if k == 6:
        im = paris_bg(t); d = ImageDraw.Draw(im)
        d.rectangle((560, 820, 980, 1290), fill=(70, 90, 140))
        d.rectangle((560, 820, 980, 900), fill=(40, 55, 100))
        d.text((770, 860), "POLICE", font=ImageFont.truetype(FB, 54), fill=WHITE, anchor="mm")
        d.rectangle((700, 1100, 840, 1290), fill=(40, 30, 25))
        dealer(d, 320, 1270, 1.3, t, 0, face="sad")
        if p > 0.4:
            d.line((600, 860, 940, 1250), fill=RED, width=26); d.line((940, 860, 600, 1250), fill=RED, width=26)
            tag(d, 540, 420, "מתבייש לספר...", 70)
        return im
    if k == 7:
        if p < 0.55:
            im = paris_bg(t); d = ImageDraw.Draw(im)
            tower(d, 720, 1290, 0.95)
            lustig(d, 300, 1290, 1.3, t, arms="point")
            tag(d, 540, 380, "חצי שנה אחר כך...", 70)
            if p > 0.2:
                stamp(im, "נמכר שוב!", 720, 820, (p - 0.2) * 4)
                im = punch(im, 1 + 0.1 * ease((p - 0.2) * 4), 620, 900, shake=6 if p < 0.4 else 0, t=t)
            return im
        q = (p - 0.55) / 0.45
        im = sea_bg(t, night=False); d = ImageDraw.Draw(im)
        ship(d, -100 + q * 800, 1150, 1.1)
        tag(d, 540, 420, "המשטרה הגיעה – הוא ברח לאמריקה", 52, fill=RED, tcol=WHITE)
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        for k in range(1, 9):
            im = scene(k, 4.0, 5.0, 3.0)
            if k in SUBS: subtitle(im, SUBS[k], 1480, x0=50, x1=640, size=62)
            im.resize((360, 640)).save(f"/tmp/f014_{k}.jpg")
        scene(5, 1.5, 5.0, 1.0).resize((360, 640)).save("/tmp/f014_5a.jpg")
        scene(7, 4.8, 5.0, 1.0).resize((360, 640)).save("/tmp/f014_7b.jpg")
    else:
        total = render_video(D, 8, scene, SUBS, os.path.join(D, "..", "014.mp4"), ROOT, SUB_SIZE=62)
        print(f"{total:.1f}s")
