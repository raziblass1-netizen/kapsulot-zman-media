"""Bog & Bogi stories (1080x1920) for @kapsulot.zman.
python3 tools/bog_story.py OUT.jpg IMAGE "label" "main" "sub" [--mode full|card] [--crop x0,y0,x1,y1] [--focus 0.5] [--text top|bottom] [--accent gold|teal|orange]
  full: the picture fills the story, a dark gradient behind the text.
  card: navy story, the picture sits in a rounded frame under the text.
"""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf"); FR = os.path.join(HERE, "fonts", "LiberationSans-Regular.ttf")
W, H = 1080, 1920
NAVY = (16, 26, 52); GOLD = (233, 185, 73); WHITE = (255, 255, 255); SAND = (244, 213, 141)
ACC = {"gold": GOLD, "teal": (32, 178, 170), "orange": (247, 140, 40)}
import re
EMO = re.compile('[\U0001F000-\U0001FFFF\u2600-\u27BF\u2300-\u23FF\u25A0-\u25FF\uFE0F]')


def F(p, s): return ImageFont.truetype(p, s)


def wrap(d, text, f, maxw):
    out = []
    for para in EMO.sub('', text).strip().split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f, direction="rtl") <= maxw: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return [l for l in out if l]


def cover(img, w, h, focus=0.5, vfocus=0.5):
    r = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = int((im.width - w) * focus); y = int((im.height - h) * vfocus)
    return im.crop((x, y, x + w, y + h))


def fit_text(d, text, maxw, sizes, maxlines):
    for s in sizes:
        f = F(FB, s); ls = wrap(d, text, f, maxw)
        if len(ls) <= maxlines: return f, ls, s
    print("TEXT TOO LONG:", text); sys.exit(1)


def shadow_text(img, xy, text, f, fill, anchor="mm", direction="rtl"):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.text((xy[0] + 3, xy[1] + 5), text, font=f, fill=(0, 0, 0, 200), anchor=anchor, direction=direction)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, direction=direction)


def text_block(img, y, label, main, sub, accent):
    d = ImageDraw.Draw(img)
    # label pill
    fl = F(FB, 58); tw = d.textlength(label, font=fl, direction="rtl")
    d.rounded_rectangle((W / 2 - tw / 2 - 40, y - 46, W / 2 + tw / 2 + 40, y + 46), 46, fill=accent)
    d.text((W / 2, y), label, font=fl, fill=NAVY, anchor="mm", direction="rtl")
    y += 110
    fm, lines, s = fit_text(d, main, 900, [96, 88, 80, 72, 66], 4)
    for ln in lines:
        shadow_text(img, (W / 2, y + s * 0.55), ln, fm, WHITE); y += int(s * 1.18)
    if sub:
        y += 24
        fs = F(FR, 50); sl = wrap(d, sub, fs, 900)
        if len(sl) > 3: print("TEXT TOO LONG (sub):", sub); sys.exit(1)
        for ln in sl:
            shadow_text(img, (W / 2, y + 30), ln, fs, SAND); y += 64
    return y


def frame(img):
    d = ImageDraw.Draw(img); d.rounded_rectangle((40, 40, W - 40, H - 40), 36, outline=GOLD, width=5)
    shadow_text(img, (W / 2, H - 100), "@kapsulot.zman", F(FB, 44), GOLD, direction="ltr")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out"); a.add_argument("image"); a.add_argument("label"); a.add_argument("main"); a.add_argument("sub", nargs="?", default="")
    a.add_argument("--mode", default="full"); a.add_argument("--crop"); a.add_argument("--focus", type=float, default=0.5)
    a.add_argument("--vfocus", type=float, default=0.5); a.add_argument("--text", default="top"); a.add_argument("--accent", default="gold")
    o = a.parse_args()
    src = Image.open(o.image).convert("RGB")
    if o.crop: src = src.crop(tuple(int(v) for v in o.crop.split(",")))
    acc = ACC[o.accent]
    if o.mode == "full":
        img = cover(src, W, H, o.focus, o.vfocus).convert("RGBA")
        g = Image.new("L", (1, H))
        for yy in range(H):
            k = yy / H if o.text == "bottom" else 1 - yy / H
            g.putpixel((0, yy), int(255 * min(1, max(0, (k - 0.35) / 0.35)) * 0.92))
        dark = Image.new("RGBA", (W, H), NAVY + (255,)); dark.putalpha(g.resize((W, H)))
        img.alpha_composite(dark)
        if o.text == "top": text_block(img, 200, o.label, o.main, o.sub, acc)
        else: text_block(img, 1020, o.label, o.main, o.sub, acc)
    else:
        img = Image.new("RGBA", (W, H), NAVY + (255,))
        glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((80, 300, W - 80, 1500), fill=90)
        img.paste(Image.new("RGBA", (W, H), (43, 61, 102, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(170)))
        y = text_block(img, 190, o.label, o.main, o.sub, acc) + 40
        bh = H - 180 - y; bw = 940
        pic = cover(src, bw, bh, o.focus, o.vfocus).convert("RGBA")
        m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), 40, fill=255)
        pic.putalpha(m); x = (W - bw) // 2
        ImageDraw.Draw(img).rounded_rectangle((x - 6, y - 6, x + bw + 6, y + bh + 6), 44, fill=acc)
        img.alpha_composite(pic, (x, y))
    frame(img)
    img.convert("RGB").save(o.out, quality=92); print(o.out)


if __name__ == "__main__":
    main()
