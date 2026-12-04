"""Video 004 – מלחמת החזיר (The Pig War, 1859): hook -> animated story -> closing card."""
import os, sys
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
from build_video_mascot import prop

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {
    2: "1859: אי קטן בשם סן חואן. ארצות הברית ובריטניה: הוא שלנו!",
    3: "חזיר של חברה בריטית נכנס לגינה של חוואי אמריקאי...",
    4: "החוואי כעס, והחזיר המסכן לא שרד את המפגש",
    5: "צבא ארצות הברית שלח חיילים, ובריטניה שלחה ספינות מלחמה",
    6: "האדמירל הבריטי: לא נתחיל מלחמה בגלל חזיר!",
    7: "12 שנה של שקט, ואז קיסר גרמניה החליט: האי של ארצות הברית",
}

COVER = ("1 חזיר", "כמעט הצית מלחמה בין ארצות הברית לבריטניה", "והקיסר של גרמניה הכריע", "המלחמות הכי מוזרות")
def make_cover(t=0.0):
    im = day_bg(); d = ImageDraw.Draw(im)
    flag(d, 140, 1060, "us", 1.0, t); flag(d, 790, 1060, "uk", 1.0, t)
    pig(d, 540, 1450, 1.2, t, walk=False, munch=True)
    return cover(im, *COVER)

def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    if k == 1:
        return make_cover(t)
    if k == 8:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        pig(d, 300, 1640, 0.75, t, angel=True); return im
    if k == 2:
        im = sea_bg(t); d = ImageDraw.Draw(im); cloud(d, 120, 420, 0.9); cloud(d, 640, 560, 0.7)
        island(d, 470, 1110, 1.1)
        a = ease(p * 2)
        if a > 0.05: flag(d, 230, 760 + 60 * (1 - a), "us", 1.0, t)
        if p > 0.35: flag(d, 640, 760 + 60 * (1 - ease((p - 0.35) * 2)), "uk", 1.0, t)
        if p > 0.6:
            bubble(d, 300, 640, "שלנו!", 0.9, col=(255, 240, 170)); bubble(d, 720, 640, "שלנו!", 0.9, col=(200, 225, 255))
        return im
    if k == 3:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 600, 500, 0.8)
        d.rectangle((60, 1150, 640, 1250), fill=(120, 85, 55))
        for i in range(8):
            if not (p > 0.55 and i in (5, 6, 7)): potato(d, 110 + i * 70, 1190 + (i % 2) * 22, 1.0)
        for i in range(8): d.line((110 + i * 70, 1150, 110 + i * 70 - 8, 1105), fill=(80, 150, 70), width=6)
        px = -200 + 680 * ease(p * 1.6)
        pig(d, px, 1250, 0.9, t, walk=p < 0.62, munch=p >= 0.55)
        farmer(d, 860, 1240, 1.0, t, angry=False)
        if p > 0.7: bubble(d, 860, 830, "התפוחי אדמה שלי?!", 0.75, col=(255, 230, 200))
        return im
    if k == 4:
        im = day_bg(); d = ImageDraw.Draw(im)
        farmer(d, 760, 1240, 1.0, t, angry=True)
        rise = ease(max(0, p - 0.2) / 0.8)
        pig(d, 330, 1240 - 520 * rise, 0.85, t, angel=True)
        if p > 0.6: bubble(d, 330, 560 - 0 * rise, "בריטניה כועסת!", 0.8, col=(200, 225, 255))
        return im
    if k == 5:
        im = sea_bg(t); d = ImageDraw.Draw(im)
        island(d, 260, 1150, 0.75)
        for i in range(3): soldier(d, 160 + i * 90 - 300 * (1 - ease(p * 2)), 1060, 0.55, t, walk=p < 0.5)
        flag(d, 380, 820, "us", 0.6, t)
        sx = 1300 - 520 * ease(p * 1.3)
        warship(d, sx, 1130, 0.75, t)
        if p > 0.45: warship(d, sx + 330, 1220, 0.6, t)
        return im
    if k == 6:
        im = sea_bg(t); d = ImageDraw.Draw(im)
        warship(d, 760, 1160, 0.7, t)
        admiral(d, 330, 1060, 1.15, t)
        if p > 0.2: bubble(d, 360, 640, "לא נילחם בגלל חזיר!", 0.85, col=(255, 240, 170))
        pig(d, 560, 820 + math.sin(t * 2) * 15, 0.45, t, angel=True)
        return im
    if k == 7:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 500, 480, 0.8)
        tent(d, 170, 1210); flag(d, 250, 950, "us", 0.6, t)
        tent(d, 760, 1210, col=(200, 190, 160)); flag(d, 840, 950, "uk", 0.6, t)
        wave = math.sin(t * 6) > 0
        soldier(d, 380, 1240, 0.8, t, arms="up" if wave else "down")
        admiral(d, 590, 1240, 0.8, t)
        if p > 0.5:
            crown(d, 470, 620 - 30 * (1 - ease((p - 0.5) * 3)), 1.0)
            bubble(d, 470, 760, "האי של ארצות הברית!", 0.75, col=(255, 240, 170))
        return im

if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    total = render_video(D, 8, scene, SUBS, os.path.join(D, "..", "004.mp4"), ROOT)
    print(f"{total:.1f}s")
