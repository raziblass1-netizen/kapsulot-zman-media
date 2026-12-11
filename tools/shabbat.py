"""Clean white Shabbat designs for @kapsulot.zman (weekly, every Friday before Shabbat).

Carousel slide (1080x1350):
  python3 tools/shabbat.py cover OUT.jpg "תווית" "כותרת" "שורה קטנה"
  python3 tools/shabbat.py fact  OUT.jpg N TOTAL "כותרת העובדה" "הסבר קצר"
  python3 tools/shabbat.py end   OUT.jpg "כותרת" "שורה קטנה" IDX TOTAL "עיר=16:00=17:16" ["עיר=..." ...]
Story (1080x1920):
  python3 tools/shabbat.py story OUT.jpg "כותרת" "שורה קטנה" "עיר=16:00=17:16" [...]
No Latin letters or '#'. Script exits with TEXT TOO LONG if text overflows.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS_B = os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf")
SANS_R = os.path.join(HERE, "fonts", "LiberationSans-Regular.ttf")
if not os.path.exists(SERIF_B):
    SERIF_B = SANS_B
BG = "#fbfaf6"; NAVY = "#1c2541"; GOLD = "#c9a227"; GRAY = "#5b6170"; LINE = "#e6dfc8"; CREAM = "#f3ecd8"


def F(p, s): return ImageFont.truetype(p, s)


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.replace(" – ", "\u00a0– ").split(" "):
            if not w: continue
            t = (cur + " " + w).strip()
            if d.textlength(t.replace("\u00a0", " "), font=f, direction="rtl") <= maxw: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out


def block(d, lines, f, color, cx, y, lh):
    for ln in lines:
        d.text((cx, y), ln.replace("\u00a0", " "), font=f, fill=color, anchor="mm", direction="rtl"); y += lh
    return y


def base(W, H):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rectangle((40, 40, W - 40, H - 40), outline=GOLD, width=3)
    d.rectangle((54, 54, W - 54, H - 54), outline=LINE, width=2)
    return img, d


def candles(d, cx, cy, s=1.0):
    """Two Shabbat candles with flames on a small tray."""
    for dx in (-60, 60):
        x = cx + dx * s
        d.rounded_rectangle((x - 22 * s, cy - 120 * s, x + 22 * s, cy + 60 * s), radius=int(6 * s), fill="#ffffff", outline=LINE, width=3)
        d.line((x, cy - 120 * s, x, cy - 138 * s), fill=NAVY, width=max(2, int(3 * s)))
        d.ellipse((x - 30 * s, cy - 205 * s, x + 30 * s, cy - 135 * s), fill="#fdf1c7")
        d.polygon([(x, cy - 200 * s), (x + 15 * s, cy - 160 * s), (x, cy - 138 * s), (x - 15 * s, cy - 160 * s)], fill="#f2b632")
        d.polygon([(x, cy - 178 * s), (x + 7 * s, cy - 158 * s), (x, cy - 145 * s), (x - 7 * s, cy - 158 * s)], fill="#e8742a")
    d.rounded_rectangle((cx - 120 * s, cy + 60 * s, cx + 120 * s, cy + 80 * s), radius=int(8 * s), fill=GOLD)


def footer(d, W, H, idx=None, total=None):
    d.text((W // 2, H - 100), "@kapsulot.zman", font=F(SANS_B, 34), fill=GOLD, anchor="mm")
    if idx:
        r = 7; gap = 26; x0 = W // 2 + (total - 1) * gap / 2
        for i in range(total):  # RTL dots: first slide on the right
            x = x0 - i * gap
            d.ellipse((x - r, H - 150 - r, x + r, H - 150 + r), fill=GOLD if i + 1 == idx else LINE)


def check(y, lim):
    if y > lim: raise SystemExit(f"TEXT TOO LONG: ends at y={int(y)}, max {lim}. Shorten it.")


def cover(out, label, title, sub):
    W, H = 1080, 1350; img, d = base(W, H); cx = W // 2
    candles(d, cx, 370, 1.15)
    d.text((cx, 540), label, font=F(SANS_B, 42), fill=GOLD, anchor="mm", direction="rtl")
    d.line((cx - 80, 585, cx + 80, 585), fill=GOLD, width=3)
    ft = F(SERIF_B, 92); y = block(d, wrap(d, title, ft, 860), ft, NAVY, cx, 690, 110) + 20
    fs = F(SANS_R, 46); y = block(d, wrap(d, sub, fs, 820), fs, GRAY, cx, y + 20, 62)
    check(y, H - 230)
    d.text((cx, H - 200), "החליקו לעובדות", font=F(SANS_B, 38), fill=NAVY, anchor="mm", direction="rtl")
    footer(d, W, H); img.save(out, quality=93)


def fact(out, n, total, title, body):
    W, H = 1080, 1350; img, d = base(W, H); cx = W // 2
    d.ellipse((cx - 78, 150, cx + 78, 306), fill=CREAM, outline=GOLD, width=4)
    d.text((cx, 230), str(n), font=F(SERIF_B, 92), fill=NAVY, anchor="mm")
    ft = F(SERIF_B, 86); tl = wrap(d, title, ft, 880)
    fb = F(SANS_R, 56); bl = wrap(d, body, fb, 840)
    total_h = len(tl) * 106 + 80 + len(bl) * 78
    y = max(400, 360 + (H - 220 - 360 - total_h) // 2 + 40)
    y = block(d, tl, ft, NAVY, cx, y, 106) + 5
    d.line((cx - 60, y, cx + 60, y), fill=GOLD, width=4); y += 75
    y = block(d, bl, fb, GRAY, cx, y, 78)
    check(y, H - 200)
    footer(d, W, H, n + 1, total + 2); img.save(out, quality=93)


def times_table(d, cx, y, rows, W):
    fh = F(SANS_B, 36); fc = F(SANS_B, 44); ft = F(SANS_R, 44)
    xr, xm, xl = cx + 300, cx - 20, cx - 270
    d.text((xm, y), "כניסה", font=fh, fill=GOLD, anchor="mm", direction="rtl")
    d.text((xl, y), "יציאה", font=fh, fill=GOLD, anchor="mm", direction="rtl")
    y += 70
    for r in rows:
        city, a, b = r.split("=")
        d.line((cx - 400, y - 38, cx + 400, y - 38), fill=LINE, width=2)
        d.text((xr, y), city, font=fc, fill=NAVY, anchor="rm", direction="rtl")
        d.text((xm, y), a, font=ft, fill=NAVY, anchor="mm")
        d.text((xl, y), b, font=ft, fill=NAVY, anchor="mm")
        y += 82
    return y


def end(out, title, sub, rows, idx, total):
    W, H = 1080, 1350; img, d = base(W, H); cx = W // 2
    candles(d, cx, 330, 1.0)
    ft = F(SERIF_B, 84); y = block(d, wrap(d, title, ft, 860), ft, NAVY, cx, 480, 100)
    fs = F(SANS_R, 42); y = block(d, wrap(d, sub, fs, 820), fs, GRAY, cx, y + 10, 58) + 40
    y = times_table(d, cx, y, rows, W)
    check(y, H - 180)
    footer(d, W, H, idx, total); img.save(out, quality=93)


def story(out, title, sub, rows):
    W, H = 1080, 1920; img, d = base(W, H); cx = W // 2
    candles(d, cx, 560, 1.5)
    ft = F(SERIF_B, 110); y = block(d, wrap(d, title, ft, 880), ft, NAVY, cx, 790, 125) + 10
    fs = F(SANS_R, 50); y = block(d, wrap(d, sub, fs, 860), fs, GRAY, cx, y + 10, 68) + 60
    y = times_table(d, cx, y, rows, W)
    check(y, H - 200)
    d.text((cx, H - 130), "@kapsulot.zman", font=F(SANS_B, 40), fill=GOLD, anchor="mm")
    img.save(out, quality=93)


if __name__ == "__main__":
    kind, out, *a = sys.argv[1:]
    if kind == "cover": cover(out, a[0], a[1], a[2])
    elif kind == "fact": fact(out, int(a[0]), int(a[1]), a[2], a[3])
    elif kind == "end": end(out, a[0], a[1], a[4:], int(a[2]), int(a[3]))
    elif kind == "story": story(out, a[0], a[1], a[2:])
    else: raise SystemExit(__doc__)
