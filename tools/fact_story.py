"""Fact story card (1080x1920) – new design, one colour theme per category.

Usage:
  python3 tools/fact_story.py OUT.jpg CATEGORY "FACT TEXT" ["SMALL LINE"] [--icon NAME] [--flag SPEC]

CATEGORY: animals | money | fitness | world | flags | life | general | history | football (pitch lines, use --icon ball)
--icon: any build_video_mascot prop (elephant, bird, pig, rabbit, sheep, globe, lightbulb, clock, crown,
        castle, ship, scroll, tree, question, ...) or one of: coins, dumbbell, heart, brain, plane, pyramid, owl.
--flag: flag drawing spec for the flags category, e.g.
        "h:#000000,#DD0000,#FFCE00"  (horizontal stripes, top->bottom)
        "v:#0055A4,#FFFFFF,#EF4135"  (vertical stripes, left->right)
        "c:#FFFFFF,#BC002D"          (field colour, centred circle colour – Japan)
--poll: poll/question story – badge "שאלה!" instead of "הידעתם?" and a reply-to-story footer.
Text is kept inside Instagram's story safe zone (y 300-1700). Hebrew only in the text, no emoji (they render as boxes). Raises "TEXT TOO LONG" if it doesn't fit.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from anim_lib import W, H, FB, vgrad, wrap, GOLD, NAVY, WHITE
from build_video_mascot import prop

FR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "LiberationSans-Regular.ttf")
THEMES = {  # top, bottom, accent, label
    "animals": ((18, 80, 60), (8, 40, 32), (120, 230, 160), "עולם החי"),
    "money":   ((70, 55, 10), (30, 24, 6), (255, 205, 80), "כסף"),
    "fitness": ((110, 25, 35), (50, 10, 18), (255, 120, 110), "כושר וגוף"),
    "world":   ((14, 50, 110), (6, 22, 55), (120, 190, 255), "מסביב לעולם"),
    "flags":   ((30, 35, 70), (12, 14, 32), (255, 215, 120), "דגלים"),
    "life":    ((70, 30, 100), (30, 12, 48), (210, 160, 255), "החיים"),
    "general": ((20, 70, 90), (8, 30, 42), (110, 220, 230), "ידע כללי"),
    "history": ((25, 38, 70), (10, 16, 34), (233, 185, 73), "היסטוריה"),
    "football": ((22, 96, 52), (8, 40, 22), (170, 255, 150), "כדורגל"),
}

def hexc(h):
    h = h.strip().lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def draw_flag(d, spec, cx, cy, w=560, h=373):
    kind, cols = spec.split(":", 1); cols = [hexc(c) for c in cols.split(",")]
    x0, y0 = cx - w / 2, cy - h / 2
    if kind == "h":
        for i, c in enumerate(cols): d.rectangle((x0, y0 + h * i / len(cols), x0 + w, y0 + h * (i + 1) / len(cols)), fill=c)
    elif kind == "v":
        for i, c in enumerate(cols): d.rectangle((x0 + w * i / len(cols), y0, x0 + w * (i + 1) / len(cols), y0 + h), fill=c)
    elif kind == "c":
        d.rectangle((x0, y0, x0 + w, y0 + h), fill=cols[0]); r = h * 0.3
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cols[1])
    d.rectangle((x0, y0, x0 + w, y0 + h), outline=(255, 255, 255), width=6)

def draw_icon(d, name, cx, cy, acc):
    if name == "ball":
        r = 190
        d.ellipse((cx - r + 18, cy - r + 30, cx + r + 18, cy + r + 30), fill=(0, 0, 0))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 250), outline=(30, 30, 35), width=8)
        pent = lambda x, y, s_, a0: [(x + s_ * math.cos(a0 + k * 2 * math.pi / 5), y + s_ * math.sin(a0 + k * 2 * math.pi / 5)) for k in range(5)]
        d.polygon(pent(cx, cy, 58, -math.pi / 2), fill=(25, 25, 30))
        for k in range(5):
            a = -math.pi / 2 + k * 2 * math.pi / 5
            px, py = cx + math.cos(a) * 140, cy + math.sin(a) * 140
            d.line((cx + math.cos(a) * 58, cy + math.sin(a) * 58, px, py), fill=(30, 30, 35), width=8)
            d.polygon(pent(px, py, 44, a + math.pi), fill=(25, 25, 30))
        d.ellipse((cx - 120, cy - 150, cx - 40, cy - 90), fill=(255, 255, 255))
        return
    if name == "coins":
        for i in range(5):
            y = cy + 110 - i * 45
            d.ellipse((cx - 150, y - 40, cx + 150, y + 40), fill=(255, 200, 60), outline=(180, 130, 20), width=6)
        d.text((cx, cy - 70), "$", font=ImageFont.truetype(FB, 90), fill=(180, 130, 20), anchor="mm")
    elif name == "dumbbell":
        d.rounded_rectangle((cx - 200, cy - 18, cx + 200, cy + 18), radius=18, fill=(200, 205, 215))
        for sx in (-1, 1):
            for j, (w, hh) in enumerate(((40, 220), (40, 170))):
                x = cx + sx * (150 + j * 45)
                d.rounded_rectangle((x - w / 2, cy - hh / 2, x + w / 2, cy + hh / 2), radius=12, fill=(60, 64, 75))
    elif name == "heart":
        d.ellipse((cx - 160, cy - 140, cx, cy + 20), fill=acc); d.ellipse((cx, cy - 140, cx + 160, cy + 20), fill=acc)
        d.polygon([(cx - 155, cy - 30), (cx + 155, cy - 30), (cx, cy + 160)], fill=acc)
    elif name == "brain":
        for (dx, dy, r) in ((-80, -40, 90), (40, -70, 95), (110, 20, 80), (-30, 50, 90), (-120, 50, 70)):
            d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=(245, 170, 190), outline=(200, 110, 140), width=6)
    elif name == "plane":
        d.polygon([(cx - 220, cy + 10), (cx + 200, cy - 20), (cx + 230, cy), (cx + 200, cy + 20)], fill=WHITE)
        d.polygon([(cx - 20, cy), (cx + 60, cy - 160), (cx + 100, cy - 160), (cx + 60, cy)], fill=(220, 225, 235))
        d.polygon([(cx - 20, cy + 10), (cx + 60, cy + 150), (cx + 100, cy + 150), (cx + 60, cy + 10)], fill=(220, 225, 235))
    elif name == "pyramid":
        top, base = (cx, cy - 190), cy + 150
        d.polygon([top, (cx - 270, base), (cx, base)], fill=(232, 196, 120))
        d.polygon([top, (cx, base), (cx + 270, base)], fill=(186, 146, 78))
        for k in range(1, 6):
            y = top[1] + (base - top[1]) * k / 6; hw = 270 * k / 6
            d.line((cx - hw, y, cx + hw, y), fill=(150, 112, 55), width=3)
        d.rectangle((cx - 300, base, cx + 300, base + 14), fill=(210, 175, 110))
    elif name == "owl":
        br, lt, dk = (120, 86, 54), (214, 186, 140), (70, 48, 30)
        d.ellipse((cx - 170, cy - 60, cx + 170, cy + 230), fill=br)            # body
        d.ellipse((cx - 105, cy + 20, cx + 105, cy + 210), fill=lt)            # belly
        for r in range(3):
            for k in range(-2, 3):
                x, y = cx + k * 34, cy + 70 + r * 40
                d.arc((x - 14, y - 10, x + 14, y + 14), 20, 160, fill=dk, width=4)
        d.polygon([(cx - 165, cy - 160), (cx - 120, cy - 250), (cx - 70, cy - 170)], fill=br)  # ear tufts
        d.polygon([(cx + 165, cy - 160), (cx + 120, cy - 250), (cx + 70, cy - 170)], fill=br)
        d.ellipse((cx - 175, cy - 210, cx + 175, cy + 40), fill=br)            # head
        for sx in (-1, 1):
            ex = cx + sx * 78
            d.ellipse((ex - 68, cy - 150, ex + 68, cy - 14), fill=lt)
            d.ellipse((ex - 44, cy - 126, ex + 44, cy - 38), fill=(255, 200, 40))
            d.ellipse((ex - 24, cy - 106, ex + 24, cy - 58), fill=(20, 20, 30))
            d.ellipse((ex - 14, cy - 100, ex - 2, cy - 88), fill=WHITE)
        d.polygon([(cx - 20, cy - 30), (cx + 20, cy - 30), (cx, cy + 15)], fill=(240, 170, 50))  # beak
        for sx in (-1, 1):
            for k in (-1, 0, 1):
                x = cx + sx * 55 + k * 18
                d.line((x, cy + 222, x + k * 6, cy + 250), fill=(240, 170, 50), width=8)
    else:
        prop(d, name, cx, cy, 1.9, 0.0)

def make(out, cat, fact, small="", icon=None, flag=None, poll=False):
    top, bot, acc, label = THEMES[cat]
    im = vgrad(top, bot); d = ImageDraw.Draw(im)
    # soft glow + dotted texture
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((W / 2 - 360, 450, W / 2 + 360, 1150), fill=acc + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(90)); im.paste(glow, (0, 0), glow); d = ImageDraw.Draw(im)
    if cat == "football":  # mown stripes + pitch lines
        for i in range(0, H, 160):
            d.rectangle((0, i, W, i + 80), fill=tuple(min(255, c + 10) for c in bot) + (0,)[:0])
        lc = (200, 240, 200)
        d.line((0, 960, W, 960), fill=lc, width=5); d.ellipse((W / 2 - 230, 730, W / 2 + 230, 1190), outline=lc, width=5)
        d.rectangle((W / 2 - 300, -10, W / 2 + 300, 230), outline=lc, width=5); d.rectangle((W / 2 - 300, 1760, W / 2 + 300, H + 10), outline=lc, width=5)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        for x in (0, W): gd.ellipse((x - 300, -300, x + 300, 300), fill=(255, 255, 230, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(80)); im.paste(glow, (0, 0), glow); d = ImageDraw.Draw(im)
    else:
        for yy in range(0, H, 60):
            for xx in range(30 * ((yy // 60) % 2), W, 60):
                d.ellipse((xx - 2, yy - 2, xx + 2, yy + 2), fill=tuple(min(255, c + 18) for c in bot))
    # header: brand + category chip
    d.text((W / 2, 330), "קפסולות זמן", font=ImageFont.truetype(FB, 46), fill=GOLD, anchor="mm", direction="rtl")
    f = ImageFont.truetype(FB, 44); w = d.textlength(label, font=f) + 70
    d.rounded_rectangle((W / 2 - w / 2, 385, W / 2 + w / 2, 465), radius=40, fill=acc)
    d.text((W / 2, 425), label, font=f, fill=bot, anchor="mm", direction="rtl")
    # icon / flag
    cy = 770
    if flag: draw_flag(d, flag, W / 2, cy)
    elif icon: draw_icon(d, icon, W / 2, cy, acc)
    # "הידעתם?" ribbon
    fr = ImageFont.truetype(FB, 64)
    d.rounded_rectangle((W / 2 - 210, 1040, W / 2 + 210, 1140), radius=50, fill=WHITE)
    d.text((W / 2, 1090), "שאלה!" if poll else "הידעתם?", font=fr, fill=bot, anchor="mm", direction="rtl")
    # fact text
    size = 78
    while True:
        ff = ImageFont.truetype(FB, size); lines = wrap(d, fact, ff, W - 180)
        if len(lines) * size * 1.25 <= 330 or size <= 56: break
        size -= 4
    if len(lines) * size * 1.25 > 340: raise SystemExit("TEXT TOO LONG")
    y = 1190
    for ln in lines:
        d.text((W / 2, y + size / 2), ln, font=ff, fill=WHITE, anchor="mm", direction="rtl"); y += int(size * 1.25)
    if small:
        fs = ImageFont.truetype(FR, 44)
        for ln in wrap(d, small, fs, W - 200)[:2]:
            y += 14; d.text((W / 2, y + 22), ln, font=fs, fill=acc, anchor="mm", direction="rtl"); y += 50
        if y > 1600: raise SystemExit("TEXT TOO LONG")
    # footer
    d.line((W / 2 - 160, 1630, W / 2 + 160, 1630), fill=acc, width=3)
    d.text((W / 2, 1680), "ענו בתגובה לסטורי" if poll else "שלחו למישהו שלא ידע את זה", font=ImageFont.truetype(FR, 42), fill=WHITE, anchor="mm", direction="rtl")
    im.convert("RGB").save(out, quality=92)

if __name__ == "__main__":
    a = sys.argv[1:]; icon = flag = None
    poll = "--poll" in a
    if poll: a.remove("--poll")
    if "--icon" in a: i = a.index("--icon"); icon = a[i + 1]; del a[i:i + 2]
    if "--flag" in a: i = a.index("--flag"); flag = a[i + 1]; del a[i:i + 2]
    make(a[0], a[1], a[2], a[3] if len(a) > 3 else "", icon, flag, poll)
