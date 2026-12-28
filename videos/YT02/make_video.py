"""YT02 – סדרה "עובדות על המוח" (יוטיוב, 2026-12-29, סרטון ניסיון): המוח שלכם לא מרגיש כאב.
Facts: Australian Academy of Science / Azevedo et al. 2009 (~86 billion neurons; 2% of body weight, 20% of energy);
Open University (energy use almost the same asleep); Dummies 'Neuroscience' (brain tissue has no pain receptors ->
awake brain surgery possible); headaches come from muscles, blood vessels and the meninges around the brain.
World population ~8.2 billion -> 86 / 8.2 ≈ 10.5."""
import os, sys, math, importlib.util
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
from yt_series import *
_s = importlib.util.spec_from_file_location("yt01", os.path.join(ROOT, "videos", "YT01", "make_video.py"))
yt01 = importlib.util.module_from_spec(_s); _s.loader.exec_module(yt01)

D = os.path.dirname(os.path.abspath(__file__))
SUBS = {1: "המוח לא מרגיש כאב", 2: "86 מיליארד תאים", 3: "2% משקל, 20% אנרגיה",
        4: "ניתוח – והוא ער!", 5: "אז מאיפה כאב ראש?", 6: "1 או 2? כתבו למטה"}
COVER = ("0", "חיישני כאב במוח", "אז איך כואב לנו הראש?", "עובדות על המוח")


def make_cover(t=0.0):
    im = lab_bg(t); d = ImageDraw.Draw(im); brain(d, 520, 1120, 1.3, t, glow=0.6)
    return cover(cine(im, (520, 1100)), *COVER)


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    im = lab_bg(t); d = ImageDraw.Draw(im)
    if k == 1:
        brain(d, 500, 1000, 1.25 + 0.03 * math.sin(t * 4), t, glow=0.3)
        px = 820 - 220 * ease(min(1, p * 2))
        d.line((px, 820, px + 160, 700), fill=(200, 200, 210), width=10); d.ellipse((px + 150, 680, px + 185, 715), fill=RED)
        im = cine(im, (500, 1000)); d = ImageDraw.Draw(im)
        big(d, 540, 320, "לא כואב?!", 170, RED)
        if p > 0.45: tag(d, 540, 520, "המוח לא מרגיש כאב", 66)
        return punch(im, 1 + 0.06 * ease(p), 500, 1000, shake=8 if 0.45 < p < 0.6 else 0, t=t)
    if k == 2:
        brain(d, 500, 980, 1.2, t, glow=0.4 + 0.6 * ease(p))
        n = int(86 * ease(min(1, p * 1.6)))
        if p > 0.55:
            for i in range(10):
                x = 120 + i * 50; person(d, x, 1300, 0.35, t + i, body=[(90, 120, 200), (200, 90, 90), (90, 170, 110)][i % 3])
        im = cine(im, (500, 980)); d = ImageDraw.Draw(im)
        big(d, 540, 320, f"{n} מיליארד", 150)
        tag(d, 540, 500, "תאי עצב במוח אחד", 60)
        if p > 0.6: tag(d, 540, 640, "פי 10 מכל האנשים בעולם!", 54, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 500, 980, t=t)
    if k == 3:
        person(d, 300, 1300, 1.6, t, body=(80, 120, 190), face="smile")
        brain(d, 300, 760, 0.28, t, glow=0.5)
        q = ease(min(1, p * 1.4))
        d.rounded_rectangle((560, 820, 980, 900), radius=20, fill=(40, 46, 70)); d.rounded_rectangle((560, 820, 560 + 420 * 0.1 * q + 8, 900), radius=20, fill=GOLD)
        d.rounded_rectangle((560, 1000, 980, 1080), radius=20, fill=(40, 46, 70)); d.rounded_rectangle((560, 1000, 560 + 420 * 1.0 * q, 1080), radius=20, fill=RED)
        im = cine(im, (500, 1000)); d = ImageDraw.Draw(im)
        tag(d, 770, 770, "2% מהמשקל", 50); tag(d, 770, 950, "20% מהאנרגיה", 50, fill=RED, tcol=WHITE)
        big(d, 540, 330, "20%", 200, RED, rtl=False)
        if p > 0.65:
            tag(d, 540, 530, "גם כשאתם ישנים", 60, fill=WHITE)
            for i in range(3): d.text((300 + i * 50, 640 - i * 40 - 20 * math.sin(t * 3 + i)), "Z", font=F(60 + i * 10), fill=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 540, 950, t=t)
    if k == 4:
        d.rounded_rectangle((80, 1150, 900, 1240), radius=30, fill=(230, 235, 240))
        head(d, 360, 980, 0.9); d.ellipse((290, 960, 320, 990), fill=(40, 40, 50)); d.ellipse((400, 960, 430, 990), fill=(40, 40, 50))
        d.arc((320, 1010, 410, 1070), 20, 160, fill=(150, 60, 60), width=8)
        d.ellipse((250, 760, 470, 880), fill=(110, 170, 220))  # surgical cap
        bubble(d, 690, 860, "שלום דוקטור!", s=1.0, size=52)
        im = cine(im, (480, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "אין חיישני כאב במוח", 60)
        if p > 0.4: big(d, 540, 470, "ער לגמרי!", 150, RED)
        return punch(im, 1 + 0.05 * ease(p), 480, 980, shake=6 if 0.4 < p < 0.5 else 0, t=t)
    if k == 5:
        head(d, 500, 1000, 1.25)
        brain(d, 500, 900, 0.75, t)
        q = 0.5 + 0.5 * math.sin(t * 6)
        for a in range(0, 360, 30):
            x = 500 + 250 * math.cos(math.radians(a)); y = 960 + 290 * math.sin(math.radians(a))
            d.line((x, y, x + 30 * math.cos(math.radians(a)), y + 30 * math.sin(math.radians(a))), fill=(230, 50, 50), width=int(6 + 6 * q))
        d.arc((330, 720, 670, 1080), 190, 350, fill=(230, 60, 60), width=10)
        im = cine(im, (500, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 280, "כאב ראש?", 74)
        if p > 0.35: tag(d, 540, 440, "שרירים · כלי דם · קרומים", 56, fill=RED, tcol=WHITE)
        if p > 0.65: tag(d, 540, 590, "מסביב למוח – לא בתוכו", 54, fill=WHITE)
        return punch(im, 1 + 0.05 * ease(p), 500, 980, t=t)
    if k == 6:
        brain(d, 500, 1000, 1.1, t, glow=0.5)
        im = cine(im, (500, 1000)); d = ImageDraw.Draw(im)
        tag(d, 540, 290, "1 – 86 מיליארד תאים", 58)
        tag(d, 540, 430, "2 – ניתוח כשהוא ער", 58)
        if p > 0.5: tag(d, 540, 580, "כתבו למטה", 64, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 500, 1000, t=t)


if __name__ == "__main__":
    yt01.D = D
    yt01.main("YT02", 6, scene, SUBS, make_cover, prop="flask")
