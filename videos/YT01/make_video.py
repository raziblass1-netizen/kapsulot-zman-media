"""YT01 – סדרה "מה היה קורה אם" (יוטיוב, 2026-12-29, סרטון ניסיון): מה היה קורה אם כדור הארץ היה עוצר?
Facts: Universe Today 'What would happen if the Earth stopped turning' (1,674 km/h at the equator; a day would last a year);
IFLScience 2018 (atmosphere + oceans keep moving; winds ~4x the fastest recorded 408 km/h; oceans migrate to the poles);
HowStuffWorks (half a year of daylight, half of night; poles under water). Israel ~32°N -> 1674*cos(32°) ≈ 1,420 km/h."""
import os, sys, math
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
from yt_series import *

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {1: "מה אם כדור הארץ עוצר?", 2: "אתם טסים עכשיו!", 3: "רוחות פי 4 מהשיא",
        4: "יום אחד = שנה", 5: "יבשת ענקית אחת", 6: "מה הייתם עושים?"}
COVER = ("?", "מה היה קורה אם", "כדור הארץ עוצר", "מה היה קורה אם")


def make_cover(t=0.0):
    im = space_bg(t); globe(im, 540, 1150, 330, 40)
    return cover(cine(im, (540, 1150)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        im = space_bg(t); spin = 200 * (1 - ease(min(1, p * 1.4)))
        globe(im, 520, 930, 330, 30 + t * spin)
        im = cine(im, (520, 930)); d = ImageDraw.Draw(im)
        big(d, 540, 330, "עוצר?!", 190, RED)
        if p > 0.4: tag(d, 540, 540, "מה היה קורה אם...", 70)
        return punch(im, 1 + 0.06 * ease(p), 540, 1030, shake=8 if 0.55 < p < 0.7 else 0, t=t)
    if k == 2:
        im = space_bg(t); globe(im, 520, 960, 320, 30 + t * 40); d = ImageDraw.Draw(im)
        d.line((200, 960, 840, 960), fill=(255, 210, 60), width=8)
        n = int(1670 * ease(min(1, p * 1.6)))
        d2 = ImageDraw.Draw(im)
        if p > 0.55:  # Israel dot
            d2.ellipse((610, 800, 636, 826), fill=RED); tag(d2, 760, 760, "ישראל: 1,400", 44, fill=WHITE)
        plane(d2, 300 + (p * 500) % 600, 1480 - 300, 0.9)
        im = cine(im, (540, 1020)); d = ImageDraw.Draw(im)
        big(d, 540, 330, f"{n:,}", 200, GOLD, rtl=False)
        tag(d, 540, 520, "קמ\"ש בקו המשווה", 62)
        if p > 0.78: tag(d, 540, 660, "יותר מהר ממטוס!", 62, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 540, 1000, t=t)
    if k == 3:
        im = land_bg(t); d = ImageDraw.Draw(im)
        q = ease(min(1, max(0, (p - 0.15) * 2)))
        for i, x in enumerate((200, 420, 640)):
            house(d, x + q * (80 + i * 30) * math.sin(t * 9 + i) * 0.2 + q * 60, 1180, 1.2, tilt=0.35 * q)
        r = np.random.RandomState(int(t * 20))
        for _ in range(int(90 * q) + 10):
            y = r.randint(250, 1250); x = (r.randint(0, W) + t * 2400) % (W + 300) - 300
            d.line((x, y, x + 220, y), fill=(250, 250, 255), width=r.randint(4, 9))
        for i in range(5):
            lx = (t * 900 + i * 260) % (W + 200) - 100
            d.ellipse((lx, 400 + i * 120, lx + 40, 420 + i * 120), fill=(90, 140, 60))
        im = cine(im, (500, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 260, "עוצר בבת אחת", 64)
        if p > 0.3: big(d, 540, 450, "פי 4", 190, RED)
        if p > 0.55: tag(d, 540, 640, "מהרוח הכי חזקה שנמדדה", 52, fill=WHITE)
        return punch(im, 1 + 0.08 * ease(p), 500, 900, shake=9 * q, t=t)
    if k == 4:
        im = Image.new("RGB", (W, H)); day = land_bg(t); night = land_bg(t, sky=((10, 14, 40), (30, 40, 80)))
        night = Image.blend(night, Image.new("RGB", (W, H), (10, 14, 40)), 0.45)
        im.paste(day.crop((W // 2, 0, W, H)), (W // 2, 0)); im.paste(night.crop((0, 0, W // 2, H)), (0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((180, 220, 300, 340), fill=(240, 240, 220)); d.ellipse((215, 205, 325, 325), fill=(14, 20, 50))
        for i in range(30): d.ellipse(((i * 97) % 520, 120 + (i * 53) % 400, (i * 97) % 520 + 4, 124 + (i * 53) % 400), fill=WHITE)
        d.line((540, 0, 540, H), fill=GOLD, width=6)
        im = cine(im, (540, 900)); d = ImageDraw.Draw(im)
        big(d, 540, 420, "יום = שנה", 150)
        if p > 0.4:
            tag(d, 810, 620, "6 חודשים אור", 50); tag(d, 270, 620, "6 חודשים חושך", 50, fill=(40, 50, 100), tcol=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 540, 900, t=t)
    if k == 5:
        im = space_bg(t); globe(im, 520, 940, 330, 30, water_poles=min(1, p * 1.5))
        im = cine(im, (540, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 270, "הים בורח לקטבים", 64)
        if p > 0.55: tag(d, 540, 430, "יבשת ענקית אחת!", 76, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.07 * ease(p), 540, 1000, shake=6 if 0.55 < p < 0.65 else 0, t=t)
    if k == 6:
        im = space_bg(t); globe(im, 520, 960, 320, 30, night=ease(min(1, p * 2)))
        im = cine(im, (540, 1020)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "אל דאגה – זה לא יקרה", 58, fill=WHITE)
        if p > 0.35: tag(d, 540, 450, "חצי שנה חושך – מה עושים?", 54)
        if p > 0.6: tag(d, 540, 600, "כתבו בתגובות 👇".replace(" 👇", ""), 60, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 540, 1000, t=t)


def main(name, n, scene, SUBS, make_cover, prop="flask"):
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        import doctor_rig
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i in range(12):
            k = i // 2 + 1; dur = 8.0; lt = 1.0 if i % 2 == 0 else 6.5
            im = scene(k, lt, dur, 3 + lt)
            subtitle(im, SUBS[k], 1480, x0=50, x1=660, size=62)
            im = doctor_rig.draw(im, 10 * k + lt, 0.5, [0, 10, 20, 30, 40, 50], 60, who="boy", prop=prop)
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
        o.save(f"{D}/frames.jpg", quality=85)
    else:
        total = render_video(D, n, scene, SUBS, os.path.join(D, "..", f"{name}.mp4"), ROOT, SUB_SIZE=62, TEMPO=1.1, DOCTOR=True, WHO="boy", PROP=prop)
        print(f"{total:.1f}s")


if __name__ == "__main__":
    main("YT01", 6, scene, SUBS, make_cover)
