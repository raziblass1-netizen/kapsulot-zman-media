"""YT03 – סדרה "סודות של מותגים" (יוטיוב, 2026-12-29, סרטון ניסיון): למה הקולה במקדונלד'ס טעימה יותר.
Facts: McDonald's own statement (pre-chilled filtered water and syrup; syrup ratio set to allow for melting ice;
straw slightly wider than a typical straw) and The New York Times (syrup delivered in stainless steel tanks, while most
restaurants get bag-in-box plastic bags) – via People/Yahoo, Fox News, Deseret News 2024. No logos drawn."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
from yt_series import *
_s = importlib.util.spec_from_file_location("yt01", os.path.join(ROOT, "videos", "YT01", "make_video.py"))
yt01 = importlib.util.module_from_spec(_s); _s.loader.exec_module(yt01)

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {1: "זה לא בראש שלכם", 2: "שקית בתוך קרטון", 3: "מכלי נירוסטה", 4: "מקורר מראש",
        5: "קש רחב יותר", 6: "איזה מותג הבא?"}
COVER = ("3", "סודות של הקולה", "במקדונלד'ס", "סודות של מותגים")


def make_cover(t=0.0):
    im = diner_bg(t); d = ImageDraw.Draw(im); cup(d, 480, 1300, 1.4, t)
    return cover(cine(im, (480, 1050)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    im = diner_bg(t); d = ImageDraw.Draw(im)
    if k == 1:
        cup(d, 470, 1300, 1.45 + 0.04 * math.sin(t * 5), t)
        im = cine(im, (470, 1050)); d = ImageDraw.Draw(im)
        big(d, 540, 320, "טעימה יותר?", 150, RED)
        if p > 0.4: tag(d, 540, 510, "זה לא בראש שלכם", 70)
        return punch(im, 1 + 0.06 * ease(p), 470, 1050, shake=8 if 0.4 < p < 0.55 else 0, t=t)
    if k == 2:
        box_bag(d, 440, 1250, 1.3)
        im = cine(im, (440, 1050)); d = ImageDraw.Draw(im)
        tag(d, 540, 290, "רוב המסעדות", 70)
        if p > 0.35: tag(d, 540, 450, "שקית פלסטיק בתוך קרטון", 60, fill=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 440, 1050, t=t)
    if k == 3:
        q = ease(min(1, p * 2))
        tank(d, 300 - 300 * (1 - q), 1250, 1.0, shine=t * 0.6); tank(d, 620 - 300 * (1 - q), 1250, 1.0, shine=t * 0.6 + 0.4)
        for i in range(6):
            a = t * 3 + i; sx, sy, r = 200 + i * 90, 780 + 30 * math.sin(a), 14 + 6 * math.sin(a * 2); d.polygon([(sx, sy - r), (sx + r / 3, sy), (sx, sy + r), (sx - r / 3, sy)], fill=(255, 255, 230)); d.polygon([(sx - r, sy), (sx, sy - r / 3), (sx + r, sy), (sx, sy + r / 3)], fill=(255, 255, 230))
        im = cine(im, (460, 1050)); d = ImageDraw.Draw(im)
        tag(d, 540, 290, "במקדונלד'ס:", 70)
        if p > 0.3: big(d, 540, 470, "נירוסטה", 160)
        if p > 0.6: tag(d, 540, 640, "הסירופ נשאר טרי", 58, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 460, 1050, t=t)
    if k == 4:
        cup(d, 640, 1300, 1.0, t)
        x0 = 230; d.rounded_rectangle((x0 - 30, 760, x0 + 30, 1240), radius=30, fill=(240, 240, 245), outline=(120, 120, 130), width=5)
        lev = 1200 - 400 * (1 - ease(min(1, p * 1.5)))
        d.rounded_rectangle((x0 - 16, lev, x0 + 16, 1230), radius=16, fill=(60, 140, 230)); d.ellipse((x0 - 45, 1210, x0 + 45, 1300), fill=(60, 140, 230))
        for i in range(10):
            sx = (i * 103 + t * 40) % W; sy = (i * 211 + t * 160) % 700 + 700
            [d.line((sx - 18 * math.cos(a2), sy - 18 * math.sin(a2), sx + 18 * math.cos(a2), sy + 18 * math.sin(a2)), fill=(220, 240, 255), width=4) for a2 in (0, 1.047, 2.094)]
        im = cine(im, (480, 1050)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "מים + סירופ", 66)
        if p > 0.3: big(d, 540, 460, "מקוררים מראש", 120, (120, 200, 255))
        if p > 0.65: tag(d, 540, 640, "+ סירופ בשביל הקרח", 56, fill=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 480, 1000, t=t)
    if k == 5:
        q = ease(min(1, p * 1.6))
        for x, wdt, col, lab in ((190, 16, (250, 250, 250), "רגיל"), (560, 16 + 14 * q, (250, 250, 250), "מקדונלד'ס")):
            d.rounded_rectangle((x - wdt, 700, x + wdt, 1260), radius=int(wdt), fill=col, outline=(200, 200, 205), width=3)
            for yy in range(720, 1250, 60): d.line((x - wdt, yy, x + wdt, yy - 20), fill=(220, 40, 40), width=8)
            tag(d, x, 1320, lab, 46, fill=GOLD)
        im = cine(im, (460, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "והטריק הכי חמוד:", 62)
        if p > 0.35: big(d, 540, 460, "קש רחב יותר", 130)
        if p > 0.65: tag(d, 540, 620, "יותר טעם בכל לגימה", 56, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 460, 1000, t=t)
    if k == 6:
        cup(d, 470, 1300, 1.3, t)
        im = cine(im, (470, 1050)); d = ImageDraw.Draw(im)
        tag(d, 540, 300, "איזה מותג לחשוף בפעם הבאה?", 54)
        if p > 0.4: tag(d, 540, 460, "כתבו בתגובות", 66, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 470, 1050, t=t)


if __name__ == "__main__":
    yt01.D = D
    yt01.main("YT03", 6, scene, SUBS, make_cover, prop="magnifier")
