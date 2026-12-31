"""Page overlays exactly as today (tag, subtitle, Doctor Roni) on top of a football3d frame."""
import sys, os
import football3d as f
from anim_lib import *
import doctor_rig
def tag(d, x, y, text, size, fill=GOLD, tcol=NAVY):
    fnt = ImageFont.truetype(FB, size); w = d.textlength(text, font=fnt, direction="rtl"); d.rounded_rectangle((x - w / 2 - 36, y - size * .72, x + w / 2 + 36, y + size * .72), radius=int(size * .7), fill=fill); d.text((x, y), text, font=fnt, fill=tcol, anchor="mm", direction="rtl")
def dress(im, head, sub, t=2.0, red=False):
    d = ImageDraw.Draw(im); tag(d, 540, 330, head, 92, *( ((232, 66, 56), WHITE) if red else (GOLD, NAVY)))
    subtitle(im, sub, 1480, x0=50, x1=660, size=62); doctor_rig.draw(im, t, .5, [0], 58, who="boy", prop="ball"); return im
