"""Cinematic covers for the first reels (001-003) so the whole grid looks the same."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from anim_lib import *
from build_video_mascot import prop
R = os.path.join(os.path.dirname(__file__), "..", "videos")

def c001():
    im = night_room_bg(); d = ImageDraw.Draw(im)
    prop(d, "clock", 540, 1250, 2.2, 0.0)
    return cover(cinematic(im, light=(540, 1250)), "60 דקות", "למה דווקא כך בשעה?", "הכל התחיל לפני 4,000 שנה", "קפסולה מהירה")

def c002():
    im = night_room_bg(); d = ImageDraw.Draw(im)
    prop(d, "pencil", 540, 1250, 2.2, 0.0)
    return cover(cinematic(im, light=(540, 1250)), "0 עופרת", "בתוך העיפרון שלכם", "אז למה קוראים לזה עופרת?", "קפסולה מהירה")

def c003():
    im = night_bg(0.0); d = ImageDraw.Draw(im)
    d.rectangle((0, 1380, W, H), fill=(40, 60, 40))
    tank(d, 540, 1360, 1.6, inflate=1.0)
    return cover(cinematic(im, light=(540, 1250)), "טנקים מתנפחים", "צבא ארצות הברית עבד על הגרמנים", "עם צבא של בלונים!", "המלחמות הכי מוזרות")

for n, f in (("001", c001), ("002", c002), ("003", c003)):
    f().save(os.path.join(R, n, "cover.jpg"), quality=92)
