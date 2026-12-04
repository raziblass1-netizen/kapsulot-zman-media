"""Highlight covers per series, same style as covers/videos.jpg (navy bg, gold ring, light-gold icon)."""
import math, os
from PIL import Image, ImageDraw
W, H = 1080, 1920; NAVY = (20, 33, 61); GOLD = (233, 185, 73); SAND = (242, 214, 148)
OUT = os.path.join(os.path.dirname(__file__), "..", "covers")

def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.ellipse((240, 660, 840, 1260), outline=GOLD, width=18); return im, d

def secret(d):  # crosshair
    cx, cy = 540, 960
    d.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), outline=SAND, width=22)
    d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), outline=SAND, width=18)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        d.line((cx + dx * 110, cy + dy * 110, cx + dx * 230, cy + dy * 230), fill=SAND, width=22)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=SAND)

def wars(d):  # crossed swords
    cx, cy = 540, 960
    for s in (-1, 1):
        x0, y0, x1, y1 = cx - 170 * s, cy + 170, cx + 150 * s, cy - 150
        d.line((x0, y0, x1, y1), fill=SAND, width=30)
        gx, gy = cx - 105 * s, cy + 105
        d.line((gx - 50, gy - 50 * s * s, gx + 50, gy + 50 * s * s) if s > 0 else (gx - 50, gy + 50, gx + 50, gy - 50), fill=GOLD, width=26)
        d.ellipse((x0 - 26, y0 - 26, x0 + 26, y0 + 26), fill=SAND)

def jewish(d):  # star of David
    cx, cy, r = 540, 960, 220
    for k in (0, 1):
        pts = [(cx + r * math.cos(math.pi / 2 + k * math.pi / 3 + j * 2 * math.pi / 3), cy - r * math.sin(math.pi / 2 + k * math.pi / 3 + j * 2 * math.pi / 3)) for j in range(3)]
        d.line(pts + [pts[0]], fill=SAND, width=26, joint="curve")

def didyouknow(d):  # lightbulb
    cx, cy = 540, 920
    d.ellipse((cx - 150, cy - 170, cx + 150, cy + 130), fill=SAND)
    d.polygon([(cx - 90, cy + 90), (cx + 90, cy + 90), (cx + 70, cy + 190), (cx - 70, cy + 190)], fill=SAND)
    for i in range(3):
        d.rounded_rectangle((cx - 75, cy + 200 + i * 38, cx + 75, cy + 226 + i * 38), radius=12, fill=GOLD)
    d.arc((cx - 70, cy - 90, cx + 70, cy + 50), 200, 280, fill=NAVY, width=16)

for name, fn in (("secret_ops", secret), ("weird_wars", wars), ("jewish", jewish), ("did_you_know", didyouknow)):
    im, d = base(); fn(d); im.save(os.path.join(OUT, f"{name}.jpg"), quality=93)
