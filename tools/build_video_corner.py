"""(Corner version) Cards full screen + prop on the left + the cartoon professor image (character/professor_cartoon.jpg)
in a framed box at the bottom-right corner, with subtle lip-sync.
Usage: python3 tools/build_video_corner.py videos/NNN <num_cards> videos/NNN.mp4 videos/NNN/vo videos/NNN/scenes.json

Original doc: Build a narrated video told by the page's storyteller character: by default "פרופסור קפסולה" (a friendly cartoon teacher; CHARACTER=teacher), or the hourglass mascot "שעונית" (CHARACTER=hourglass).

Usage:
  python3 tools/build_video_mascot.py videos/NNN <num_cards> videos/NNN.mp4 videos/NNN/vo [scenes.json]

- Cards: videos/NNN/card_K.jpg (made with tools/make.py story ...)
- Narration: videos/NNN/vo/K.wav (one per card)
- Optional scenes.json: {"1": "question", "2": "storm", ...} – a small illustration drawn next to the mascot.
  Available props: question, storm, tree, stones, sheep, pencil, crown, castle, ship, elephant, bird, pig,
  bucket, tank, rabbit, clock, scroll, globe, lightbulb, none.
The mascot's mouth moves with the narration volume, it blinks and bounces gently.
"""
import json, math, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lipsync
from PIL import Image, ImageDraw

FPS = 30; W, H = 1080, 1920; LEAD = 0.3; TAIL = 0.9; X = 0.4
NAVY = (20, 33, 61); GOLD = (233, 185, 73); GOLD2 = (200, 150, 50); GLASS = (205, 220, 238)
SAND = (244, 200, 110); INK = (20, 33, 61); BLUSH = (244, 160, 150); WHITE = (255, 255, 255)

def read_wav(p):
    with wave.open(p) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype={1: np.int8, 2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    a /= float(2 ** (8 * sw - 1))
    if sr != 44100:
        a = np.interp(np.linspace(0, len(a), int(len(a) * 44100 / sr), endpoint=False), np.arange(len(a)), a)
    return a.astype(np.float32)

def mascot(d, cx, cy, s, mouth, blink, t):
    """Cute hourglass with a face. cx,cy = center; s = scale (1 ≈ 300px tall)."""
    w, h = 95 * s, 150 * s
    top, bot, mid = cy - h, cy + h, cy
    def bulb(y0, y1, up):
        pts = []
        for i in range(0, 61):
            tt = i / 60; y = y0 + (y1 - y0) * tt; q = tt if up else 1 - tt
            ww = w * (0.18 + 0.82 * math.sin(math.pi / 2 * (1 - q)) ** 0.7)
            pts.append((cx - ww, y))
        return pts + [(2 * cx - x, y) for x, y in reversed(pts)]
    d.polygon(bulb(top + 12 * s, mid, True), fill=GLASS, outline=GOLD, width=max(3, int(6 * s)))
    d.polygon(bulb(mid, bot - 12 * s, False), fill=GLASS, outline=GOLD, width=max(3, int(6 * s)))
    # sand (top level slowly drops, bottom pile grows) + falling stream
    lvl = (t * 0.02) % 0.5
    d.polygon([(cx - w * (0.6 - lvl), top + h * (0.55 + lvl * 0.6)), (cx + w * (0.6 - lvl), top + h * (0.55 + lvl * 0.6)),
               (cx + 6 * s, mid - 4 * s), (cx - 6 * s, mid - 4 * s)], fill=SAND)
    d.pieslice((cx - w * 0.85, bot - 12 * s - w * (0.35 + lvl * 0.4), cx + w * 0.85, bot - 12 * s + w * (0.35 + lvl * 0.4)), 180, 360, fill=SAND)
    d.line((cx, mid, cx, bot - 30 * s), fill=SAND, width=max(2, int(4 * s)))
    for y in (top - 14 * s, bot - 10 * s):
        d.rounded_rectangle((cx - w * 1.3, y, cx + w * 1.3, y + 26 * s), radius=13 * s, fill=GOLD)
    for sx in (-1, 1):
        d.rounded_rectangle((cx + sx * w * 1.08 - 6 * s, top, cx + sx * w * 1.08 + 6 * s, bot), radius=6 * s, fill=GOLD2)
    # face on the top bulb
    ey = top + 52 * s
    for ex in (cx - w * 0.3, cx + w * 0.3):
        if blink:
            d.line((ex - 11 * s, ey, ex + 11 * s, ey), fill=INK, width=max(2, int(4 * s)))
        else:
            d.ellipse((ex - 11 * s, ey - 11 * s, ex + 11 * s, ey + 11 * s), fill=INK)
            d.ellipse((ex - 4 * s, ey - 8 * s, ex + 2 * s, ey - 2 * s), fill=WHITE)
    for ex in (cx - w * 0.5, cx + w * 0.5):
        d.ellipse((ex - 11 * s, ey + 10 * s, ex + 11 * s, ey + 21 * s), fill=BLUSH)
    my = ey + 24 * s; mw = 20 * s
    if mouth < 0.08:
        d.arc((cx - mw, my - 10 * s, cx + mw, my + 8 * s), 20, 160, fill=INK, width=max(2, int(4 * s)))
    else:
        oh = (6 + 24 * min(1.0, mouth)) * s
        d.ellipse((cx - mw * 0.8, my - 2 * s, cx + mw * 0.8, my + oh), fill=INK)
        d.ellipse((cx - mw * 0.45, my + oh * 0.45, cx + mw * 0.45, my + oh * 0.9), fill=(230, 110, 110))
    # little arms waving while talking
    wave_a = math.sin(t * 6) * 18 * min(1, mouth * 3)
    for sx in (-1, 1):
        x0 = cx + sx * w * 1.15; y0 = mid
        x1 = x0 + sx * 55 * s; y1 = y0 - 35 * s - (wave_a * s if sx == 1 else 0)
        d.line((x0, y0, x1, y1), fill=GOLD2, width=max(3, int(8 * s)))
        d.ellipse((x1 - 12 * s, y1 - 12 * s, x1 + 12 * s, y1 + 12 * s), fill=GOLD)


SKIN = (246, 205, 170); SKIN2 = (232, 180, 145); HAIR = (92, 58, 38); SWEATER = (52, 84, 140); SHIRT = (250, 246, 236)
def teacher(d, cx, cy, s, mouth, blink, t):
    """'פרופסור קפסולה' – a friendly cartoon teacher. cx,cy = center of head; s = scale."""
    sway = math.sin(t * 1.5) * 4 * s
    hx, hy = cx + sway, cy
    # body (sweater) + collar + bow tie + hourglass badge
    d.rounded_rectangle((cx - 150 * s, cy + 110 * s, cx + 150 * s, cy + 420 * s), radius=90 * s, fill=SWEATER)
    d.polygon([(cx - 55 * s, cy + 112 * s), (cx + 55 * s, cy + 112 * s), (cx, cy + 190 * s)], fill=SHIRT)
    d.polygon([(cx - 42 * s, cy + 118 * s), (cx, cy + 140 * s), (cx - 42 * s, cy + 162 * s)], fill=GOLD)
    d.polygon([(cx + 42 * s, cy + 118 * s), (cx, cy + 140 * s), (cx + 42 * s, cy + 162 * s)], fill=GOLD)
    d.ellipse((cx - 12 * s, cy + 128 * s, cx + 12 * s, cy + 152 * s), fill=GOLD2)
    bx, by = cx - 85 * s, cy + 230 * s
    d.polygon([(bx - 14 * s, by - 22 * s), (bx + 14 * s, by - 22 * s), (bx, by)], fill=GOLD)
    d.polygon([(bx - 14 * s, by + 22 * s), (bx + 14 * s, by + 22 * s), (bx, by)], fill=GOLD)
    # neck + head
    d.rectangle((hx - 32 * s, cy + 70 * s, hx + 32 * s, cy + 120 * s), fill=SKIN2)
    d.ellipse((hx - 120 * s, hy - 120 * s, hx + 120 * s, hy + 120 * s), fill=SKIN)
    for sx in (-1, 1):
        d.ellipse((hx + sx * 118 * s - 22 * s, hy - 10 * s, hx + sx * 118 * s + 22 * s, hy + 40 * s), fill=SKIN2)
    # hair (curly tufts) + small bald top for "professor" look
    for dx, dy, r in ((-95, -60, 45), (95, -60, 45), (-70, -100, 40), (70, -100, 40), (-30, -125, 35), (30, -125, 35), (0, -132, 30)):
        d.ellipse((hx + (dx - r) * s, hy + (dy - r) * s, hx + (dx + r) * s, hy + (dy + r) * s), fill=HAIR)
    # eyebrows (raise when talking)
    raise_ = 6 * s * min(1, mouth * 2)
    for sx in (-1, 1):
        d.line((hx + sx * 30 * s, hy - 52 * s - raise_, hx + sx * 75 * s, hy - 58 * s - raise_), fill=HAIR, width=int(9 * s))
    # eyes behind round glasses
    for sx in (-1, 1):
        ex, ey = hx + sx * 50 * s, hy - 15 * s
        if blink:
            d.line((ex - 14 * s, ey, ex + 14 * s, ey), fill=INK, width=int(5 * s))
        else:
            d.ellipse((ex - 14 * s, ey - 16 * s, ex + 14 * s, ey + 16 * s), fill=WHITE)
            d.ellipse((ex - 8 * s, ey - 8 * s, ex + 8 * s, ey + 10 * s), fill=INK)
            d.ellipse((ex - 4 * s, ey - 6 * s, ex + 1 * s, ey - 1 * s), fill=WHITE)
        d.ellipse((ex - 36 * s, ey - 34 * s, ex + 36 * s, ey + 34 * s), outline=GOLD2, width=int(7 * s))
    d.line((hx - 14 * s, hy - 18 * s, hx + 14 * s, hy - 18 * s), fill=GOLD2, width=int(6 * s))
    # nose, cheeks, moustache
    d.ellipse((hx - 13 * s, hy + 8 * s, hx + 13 * s, hy + 34 * s), fill=SKIN2)
    for sx in (-1, 1):
        d.ellipse((hx + sx * 78 * s - 16 * s, hy + 28 * s, hx + sx * 78 * s + 16 * s, hy + 46 * s), fill=BLUSH)
    # mouth
    my, mw = hy + 62 * s, 34 * s
    if mouth < 0.08:
        d.arc((hx - mw, my - 26 * s, hx + mw, my + 14 * s), 20, 160, fill=INK, width=int(7 * s))
    else:
        oh = (8 + 34 * min(1.0, mouth)) * s
        d.chord((hx - mw, my - 10 * s, hx + mw, my + oh), 0, 180, fill=(120, 40, 50))
        d.ellipse((hx - mw * 0.5, my + oh * 0.35, hx + mw * 0.5, my + oh * 0.95), fill=(235, 110, 120))
        d.rectangle((hx - mw * 0.7, my - 4 * s, hx + mw * 0.7, my + 4 * s), fill=WHITE)
    d.ellipse((hx - 40 * s, hy + 38 * s, hx + 0 * s, hy + 54 * s), fill=HAIR)
    d.ellipse((hx + 0 * s, hy + 38 * s, hx + 40 * s, hy + 54 * s), fill=HAIR)
    # arm with pointer stick (waves while talking)
    ang = math.radians(-35 + math.sin(t * 4) * 18 * min(1, mouth * 3))
    ax, ay = cx + 140 * s, cy + 190 * s
    hx2, hy2 = ax + 90 * s * math.cos(ang), ay + 90 * s * math.sin(ang)
    d.line((ax, ay, hx2, hy2), fill=SWEATER, width=int(42 * s))
    d.ellipse((hx2 - 24 * s, hy2 - 24 * s, hx2 + 24 * s, hy2 + 24 * s), fill=SKIN)
    d.line((hx2, hy2, hx2 + 170 * s * math.cos(ang - 0.5), hy2 + 170 * s * math.sin(ang - 0.5)), fill=(150, 100, 60), width=int(9 * s))
    d.ellipse((hx2 + 170 * s * math.cos(ang - 0.5) - 9 * s, hy2 + 170 * s * math.sin(ang - 0.5) - 9 * s,
               hx2 + 170 * s * math.cos(ang - 0.5) + 9 * s, hy2 + 170 * s * math.sin(ang - 0.5) + 9 * s), fill=GOLD)

def prop(d, name, cx, cy, s, t):
    k = s; b = math.sin(t * 2) * 6 * s
    if name in (None, "", "none"): return
    if name == "question":
        d.ellipse((cx - 110 * k, cy - 110 * k + b, cx + 110 * k, cy + 110 * k + b), outline=GOLD, width=int(10 * k))
        d.arc((cx - 45 * k, cy - 70 * k + b, cx + 45 * k, cy + 10 * k + b), 180, 90, fill=SAND, width=int(16 * k))
        d.line((cx, cy + 10 * k + b, cx, cy + 35 * k + b), fill=SAND, width=int(16 * k))
        d.ellipse((cx - 10 * k, cy + 52 * k + b, cx + 10 * k, cy + 72 * k + b), fill=SAND)
    elif name in ("storm", "lightning"):
        d.ellipse((cx - 120 * k, cy - 90 * k, cx + 20 * k, cy + 10 * k), fill=(120, 130, 150))
        d.ellipse((cx - 50 * k, cy - 120 * k, cx + 110 * k, cy + 10 * k), fill=(140, 150, 170))
        if int(t * 3) % 2 == 0:
            d.polygon([(cx, cy), (cx - 40 * k, cy + 90 * k), (cx - 5 * k, cy + 85 * k), (cx - 30 * k, cy + 170 * k), (cx + 45 * k, cy + 60 * k), (cx + 5 * k, cy + 65 * k), (cx + 25 * k, cy)], fill=SAND)
    elif name == "tree":
        d.rectangle((cx - 20 * k, cy - 10 * k, cx + 20 * k, cy + 130 * k), fill=(130, 85, 50))
        for dx, dy, r in ((0, -80, 85), (-70, -30, 65), (70, -30, 65)):
            d.ellipse((cx + (dx - r) * k, cy + (dy - r) * k + b, cx + (dx + r) * k, cy + (dy + r) * k + b), fill=(80, 150, 90))
    elif name == "stones":
        for dx, dy, r in ((-60, 40, 50), (30, 50, 60), (90, 10, 35), (-10, -20, 40)):
            d.ellipse((cx + (dx - r) * k, cy + (dy - r * 0.75) * k, cx + (dx + r) * k, cy + (dy + r * 0.75) * k), fill=(45, 45, 55), outline=(90, 90, 110), width=int(3 * k))
    elif name == "sheep":
        for dx, dy in ((-50, 0), (0, -30), (50, 0), (0, 25), (-30, -20), (30, -20)):
            d.ellipse((cx + (dx - 50) * k, cy + (dy - 45) * k + b, cx + (dx + 50) * k, cy + (dy + 45) * k + b), fill=WHITE)
        d.ellipse((cx + 70 * k, cy - 60 * k + b, cx + 140 * k, cy + 5 * k + b), fill=(60, 60, 70))
        d.ellipse((cx + 105 * k, cy - 40 * k + b, cx + 117 * k, cy - 28 * k + b), fill=WHITE)
        for dx in (-50, -15, 20, 55):
            d.rectangle((cx + (dx - 7) * k, cy + 50 * k, cx + (dx + 7) * k, cy + 100 * k), fill=(60, 60, 70))
        d.line((cx - 40 * k, cy - 10 * k + b, cx + 10 * k, cy - 10 * k + b), fill=(40, 40, 50), width=int(10 * k))
    elif name == "pencil":
        ang = math.radians(-35 + math.sin(t * 3) * 5)
        def rot(x, y): return (cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang))
        L, Wd = 150 * k, 26 * k
        d.polygon([rot(-L, -Wd), rot(L * 0.6, -Wd), rot(L * 0.6, Wd), rot(-L, Wd)], fill=SAND)
        d.polygon([rot(L * 0.6, -Wd), rot(L, 0), rot(L * 0.6, Wd)], fill=(230, 200, 160))
        d.polygon([rot(L * 0.88, -Wd * 0.3), rot(L, 0), rot(L * 0.88, Wd * 0.3)], fill=(40, 40, 50))
        d.polygon([rot(-L - 30 * k, -Wd), rot(-L, -Wd), rot(-L, Wd), rot(-L - 30 * k, Wd)], fill=(240, 150, 160))
    elif name == "crown":
        d.polygon([(cx - 110 * k, cy + 50 * k + b), (cx - 110 * k, cy - 50 * k + b), (cx - 55 * k, cy + b), (cx, cy - 80 * k + b), (cx + 55 * k, cy + b), (cx + 110 * k, cy - 50 * k + b), (cx + 110 * k, cy + 50 * k + b)], fill=GOLD)
        for dx in (-55, 0, 55):
            d.ellipse((cx + (dx - 12) * k, cy + 15 * k + b, cx + (dx + 12) * k, cy + 39 * k + b), fill=(220, 80, 90))
    elif name == "castle":
        d.rectangle((cx - 120 * k, cy - 40 * k, cx + 120 * k, cy + 120 * k), fill=(170, 170, 185))
        for dx in (-120, -60, 0, 60):
            d.rectangle((cx + dx * k, cy - 70 * k, cx + (dx + 30) * k, cy - 40 * k), fill=(170, 170, 185))
        d.rounded_rectangle((cx - 30 * k, cy + 40 * k, cx + 30 * k, cy + 120 * k), radius=30 * k, fill=(90, 60, 40))
    elif name == "ship":
        d.polygon([(cx - 140 * k, cy + 40 * k + b), (cx + 140 * k, cy + 40 * k + b), (cx + 100 * k, cy + 110 * k + b), (cx - 100 * k, cy + 110 * k + b)], fill=(130, 85, 50))
        d.line((cx, cy + 40 * k + b, cx, cy - 130 * k + b), fill=(90, 60, 40), width=int(10 * k))
        d.polygon([(cx + 8 * k, cy - 120 * k + b), (cx + 110 * k, cy + 20 * k + b), (cx + 8 * k, cy + 20 * k + b)], fill=WHITE)
    elif name == "elephant":
        d.ellipse((cx - 120 * k, cy - 60 * k + b, cx + 80 * k, cy + 80 * k + b), fill=(150, 155, 170))
        d.ellipse((cx + 40 * k, cy - 100 * k + b, cx + 150 * k, cy + 10 * k + b), fill=(150, 155, 170))
        d.ellipse((cx + 20 * k, cy - 90 * k + b, cx + 80 * k, cy - 10 * k + b), fill=(130, 135, 150))
        d.line((cx + 140 * k, cy - 20 * k + b, cx + 150 * k, cy + 90 * k + b), fill=(150, 155, 170), width=int(26 * k))
        d.ellipse((cx + 100 * k, cy - 70 * k + b, cx + 114 * k, cy - 56 * k + b), fill=INK)
        for dx in (-90, -40, 10, 50):
            d.rectangle((cx + dx * k, cy + 50 * k, cx + (dx + 28) * k, cy + 120 * k), fill=(150, 155, 170))
    elif name == "bird":
        d.ellipse((cx - 90 * k, cy - 20 * k + b, cx + 60 * k, cy + 90 * k + b), fill=(120, 95, 70))
        d.line((cx + 30 * k, cy + 10 * k + b, cx + 70 * k, cy - 110 * k + b), fill=(120, 95, 70), width=int(30 * k))
        d.ellipse((cx + 45 * k, cy - 150 * k + b, cx + 110 * k, cy - 95 * k + b), fill=(120, 95, 70))
        d.polygon([(cx + 105 * k, cy - 125 * k + b), (cx + 140 * k, cy - 118 * k + b), (cx + 105 * k, cy - 110 * k + b)], fill=SAND)
        d.ellipse((cx + 78 * k, cy - 133 * k + b, cx + 90 * k, cy - 121 * k + b), fill=INK)
        for dx in (-30, 10):
            d.line((cx + dx * k, cy + 85 * k, cx + dx * k, cy + 150 * k), fill=SAND, width=int(8 * k))
    elif name == "pig":
        d.ellipse((cx - 120 * k, cy - 60 * k + b, cx + 90 * k, cy + 80 * k + b), fill=(245, 170, 185))
        d.ellipse((cx + 50 * k, cy - 80 * k + b, cx + 150 * k, cy + 20 * k + b), fill=(245, 170, 185))
        d.ellipse((cx + 115 * k, cy - 45 * k + b, cx + 165 * k, cy - 5 * k + b), fill=(230, 140, 160))
        d.ellipse((cx + 90 * k, cy - 60 * k + b, cx + 102 * k, cy - 48 * k + b), fill=INK)
        for dx in (-90, -40, 10, 50):
            d.rectangle((cx + dx * k, cy + 60 * k, cx + (dx + 24) * k, cy + 115 * k), fill=(235, 150, 170))
    elif name == "bucket":
        d.polygon([(cx - 90 * k, cy - 60 * k + b), (cx + 90 * k, cy - 60 * k + b), (cx + 65 * k, cy + 100 * k + b), (cx - 65 * k, cy + 100 * k + b)], fill=(150, 100, 60))
        for yy in (-10, 50):
            d.line((cx - 85 * k, cy + yy * k + b, cx + 85 * k, cy + yy * k + b), fill=(90, 90, 100), width=int(8 * k))
        d.arc((cx - 90 * k, cy - 150 * k + b, cx + 90 * k, cy + 30 * k + b), 180, 360, fill=(90, 90, 100), width=int(8 * k))
    elif name == "tank":
        d.rounded_rectangle((cx - 140 * k, cy + 10 * k + b, cx + 140 * k, cy + 90 * k + b), radius=40 * k, fill=(110, 140, 100))
        d.rounded_rectangle((cx - 70 * k, cy - 50 * k + b, cx + 60 * k, cy + 20 * k + b), radius=25 * k, fill=(120, 150, 110))
        d.line((cx + 50 * k, cy - 20 * k + b, cx + 170 * k, cy - 35 * k + b), fill=(120, 150, 110), width=int(18 * k))
        for dx in (-100, -45, 10, 65, 110):
            d.ellipse((cx + (dx - 20) * k, cy + 50 * k + b, cx + (dx + 20) * k, cy + 90 * k + b), fill=(80, 90, 80))
        d.ellipse((cx - 150 * k, cy - 140 * k, cx - 90 * k, cy - 80 * k), outline=WHITE, width=int(5 * k))  # "air" bubble
    elif name == "rabbit":
        d.ellipse((cx - 80 * k, cy - 20 * k + b, cx + 80 * k, cy + 110 * k + b), fill=(235, 230, 225))
        d.ellipse((cx - 50 * k, cy - 110 * k + b, cx + 50 * k, cy - 10 * k + b), fill=(235, 230, 225))
        for dx in (-30, 30):
            d.ellipse((cx + (dx - 15) * k, cy - 230 * k + b, cx + (dx + 15) * k, cy - 90 * k + b), fill=(235, 230, 225))
        for dx in (-20, 20):
            d.ellipse((cx + (dx - 6) * k, cy - 75 * k + b, cx + (dx + 6) * k, cy - 63 * k + b), fill=INK)
        d.ellipse((cx - 8 * k, cy - 50 * k + b, cx + 8 * k, cy - 38 * k + b), fill=BLUSH)
    elif name == "clock":
        d.ellipse((cx - 110 * k, cy - 110 * k, cx + 110 * k, cy + 110 * k), fill=WHITE, outline=GOLD, width=int(10 * k))
        a1 = t * 2; a2 = t * 0.3
        d.line((cx, cy, cx + 80 * k * math.sin(a1), cy - 80 * k * math.cos(a1)), fill=INK, width=int(8 * k))
        d.line((cx, cy, cx + 55 * k * math.sin(a2), cy - 55 * k * math.cos(a2)), fill=INK, width=int(12 * k))
    elif name == "scroll":
        d.rectangle((cx - 100 * k, cy - 90 * k + b, cx + 100 * k, cy + 90 * k + b), fill=(240, 225, 190))
        for yy in (-90, 90):
            d.ellipse((cx - 120 * k, cy + (yy - 20) * k + b, cx + 120 * k, cy + (yy + 20) * k + b), fill=(215, 195, 150))
        for yy in (-40, 0, 40):
            d.line((cx - 70 * k, cy + yy * k + b, cx + 70 * k, cy + yy * k + b), fill=(150, 130, 100), width=int(5 * k))
    elif name == "globe":
        d.ellipse((cx - 110 * k, cy - 110 * k, cx + 110 * k, cy + 110 * k), fill=(90, 150, 210))
        off = (t * 25) % 220 - 110
        for dx, dy, r in ((off, -30, 40), (off - 90, 40, 35), (off + 70, 50, 30)):
            if abs(dx) < 90:
                d.ellipse((cx + (dx - r) * k, cy + (dy - r) * k, cx + (dx + r) * k, cy + (dy + r) * k), fill=(100, 180, 110))
        d.ellipse((cx - 110 * k, cy - 110 * k, cx + 110 * k, cy + 110 * k), outline=GOLD, width=int(6 * k))
    elif name == "lightbulb":
        glow = 0.5 + 0.5 * math.sin(t * 4)
        d.ellipse((cx - 85 * k, cy - 120 * k, cx + 85 * k, cy + 50 * k), fill=(255, int(220 + 30 * glow), int(120 + 60 * glow)))
        d.rectangle((cx - 40 * k, cy + 45 * k, cx + 40 * k, cy + 100 * k), fill=(160, 160, 175))
        for i in range(8):
            a = i * math.pi / 4
            d.line((cx + 110 * k * math.cos(a), cy - 35 * k + 110 * k * math.sin(a), cx + (130 + 20 * glow) * k * math.cos(a), cy - 35 * k + (130 + 20 * glow) * k * math.sin(a)), fill=SAND, width=int(6 * k))

def main():
    global CHAR
    CHAR = os.environ.get("CHARACTER", "teacher")
    d_, n, out, vo = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    scenes = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
    clips = [read_wav(f"{vo}/{i}.wav") for i in range(1, n + 1)]
    durs = [len(c) / 44100 + LEAD + TAIL for c in clips]
    starts = [0.0]
    for i in range(1, n): starts.append(starts[-1] + durs[i - 1] - X)
    total = starts[-1] + durs[-1]
    audio = np.zeros(int(total * 44100) + 44100, np.float32)
    for st, c in zip(starts, clips):
        o = int((st + LEAD) * 44100); audio[o:o + len(c)] += c
    audio = np.clip(audio[:int(total * 44100)], -1, 1)
    wav_path = out + ".tmp.wav"
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    nfr = int(total * FPS); spf = 44100 // FPS
    rms = np.array([np.sqrt(np.mean(audio[i * spf:(i + 1) * spf] ** 2)) if (i + 1) * spf <= len(audio) else 0 for i in range(nfr)])
    rms = rms / (np.percentile(rms[rms > 0], 90) if (rms > 0).any() else 1)
    rms = np.convolve(rms, np.ones(3) / 3, mode="same")
    cards = [Image.open(f"{d_}/card_{i}.jpg").convert("RGB").resize((W, H)) for i in range(1, n + 1)]
    # clear the lower area of each card (keep frame + handle) for the mascot stage
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav_path, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    # cartoon professor setup
    lipsync.LIP_Y, lipsync.MX, lipsync.MW, lipsync.JAW_END, lipsync.X0, lipsync.X1, lipsync.MAX_DROP = 866, 782, 118, 1110, 560, 1010, 26
    prof = np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "character", "professor_cartoon.jpg")).convert("RGB"))
    PCROP = (300, 40, 1290, 1330)          # face + bow tie + pointer
    BW, BH = 380, 494; BX, BY = W - 92 - BW, 1200
    box_mask = Image.new("L", (BW, BH), 0); ImageDraw.Draw(box_mask).rounded_rectangle((0, 0, BW - 1, BH - 1), radius=36, fill=255)
    for f in range(nfr):
        t = f / FPS
        i = max(k for k in range(n) if starts[k] <= t)
        def render(k):
            im = cards[k].copy(); dr = ImageDraw.Draw(im)
            lt = t - starts[k]
            z = 1 + min(lt, 8) * 0.004
            if z > 1.001:
                cw, ch = int(W / z), int(H / z); im = im.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H)); dr = ImageDraw.Draw(im)
            bob = math.sin(t * 2) * 6
            has_prop = scenes.get(str(k + 1), "none") not in ("none", "", None)
            mx = 320 if has_prop else 540
            blink = (int(t * FPS) % 110) < 4
            mo = float(rms[f]) if starts[k] + LEAD <= t else 0.0
            if has_prop: prop(dr, scenes.get(str(k + 1)), 300, 1480, 1.0, t)
            face = Image.fromarray(lipsync.talk(prof, min(1.0, mo * 0.9), t)).crop(PCROP)
            zz = 1 + 0.01 * math.sin(t * 1.6)
            face = face.resize((int(BW * zz), int(BH * zz)), Image.BILINEAR).crop((0, 0, BW, BH))
            sh = Image.new("L", (BW + 40, BH + 40), 0); ImageDraw.Draw(sh).rounded_rectangle((20, 26, BW + 20, BH + 26), radius=40, fill=140)
            from PIL import ImageFilter as _IF
            im.paste((5, 10, 25), (BX - 20, BY - 20 + int(bob * 0.4)), sh.filter(_IF.GaussianBlur(14)))
            im.paste(face, (BX, BY + int(bob * 0.4)), box_mask)
            ImageDraw.Draw(im).rounded_rectangle((BX - 3, BY - 3 + int(bob * 0.4), BX + BW + 2, BY + BH + 2 + int(bob * 0.4)), radius=38, outline=GOLD, width=7)
            return im
        frame = render(i)
        if i + 1 < n and t >= starts[i + 1] - 1e-6:
            pass
        if i > 0 and t < starts[i] + X:
            a = (t - starts[i]) / X
            frame = Image.blend(render(i - 1), frame, a)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav_path)
    print(f"{total:.1f}s")

if __name__ == "__main__":
    main()
