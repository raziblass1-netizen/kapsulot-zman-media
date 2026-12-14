"""Append a YouTube subscribe + bell end card to a finished video.

Rule (Razi, 2026-12-14): every video that goes up to YouTube ends with a
call to subscribe to the channel and turn on the bell: a short spoken line
plus on-screen text in the video's language.

Usage: python3 tools/yt_endcard.py IN.mp4 OUT.mp4 he|en
The card reuses the video's last frame (blurred, darkened) as background,
so it fits any style. Narration: tools/assets/cta_he.wav / cta_en.wav.
"""
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf")
TEXT = {
    "he": ("אהבתם?", "הירשמו לערוץ", "והפעילו את הפעמון", "הירשמו"),
    "en": ("Liked it?", "Subscribe to the channel", "and turn on the bell", "SUBSCRIBE"),
}
GOLD, RED, WHITE = (255, 200, 40), (230, 30, 35), (255, 255, 255)


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate:format=duration", "-of",
        "default=nw=1", path]).decode()
    d = dict(l.split("=", 1) for l in out.split())
    n, m = d["r_frame_rate"].split("/")
    return int(d["width"]), int(d["height"]), float(n) / float(m), float(d["duration"])


def wav_len(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
        "default=nw=1:nk=1", path]).decode())


def text(draw, xy, s, size, fill, lang, W):
    f = ImageFont.truetype(FONT, size)
    kw = {"direction": "rtl", "language": "he"} if lang == "he" else {}
    while draw.textlength(s, font=f, **kw) > W * 0.88 and size > 30:
        size -= 4
        f = ImageFont.truetype(FONT, size)
    w = draw.textlength(s, font=f, **kw)
    x = (W - w) / 2
    draw.text((x, xy[1]), s, font=f, fill=fill, stroke_width=max(3, size // 14),
              stroke_fill=(0, 0, 0), **kw)


def fit(s, size, lang, W):
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    kw = {"direction": "rtl", "language": "he"} if lang == "he" else {}
    while d.textlength(s, font=ImageFont.truetype(FONT, size), **kw) > W * 0.88 and size > 30:
        size -= 4
    return size


def bell(size, angle):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size
    d.ellipse((s*.44, s*.06, s*.56, s*.18), fill=WHITE)            # top knob
    d.pieslice((s*.2, s*.12, s*.8, s*.75), 180, 360, fill=WHITE)    # dome
    d.polygon([(s*.2, s*.44), (s*.8, s*.44), (s*.9, s*.74), (s*.1, s*.74)], fill=WHITE)
    d.rounded_rectangle((s*.06, s*.7, s*.94, s*.8), radius=s*.04, fill=WHITE)
    d.ellipse((s*.4, s*.78, s*.6, s*.94), fill=WHITE)               # clapper
    return im.rotate(angle, resample=Image.BICUBIC, center=(s/2, s*.1))


def main(src, dst, lang):
    W, H, fps, dur = probe(src)
    vo = os.path.join(HERE, "assets", f"cta_{lang}.wav")
    card_len = wav_len(vo) + 0.7
    tmp = tempfile.mkdtemp()
    last = os.path.join(tmp, "last.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.2", "-i", src,
                    "-frames:v", "1", last], check=True)
    bg = Image.open(last).convert("RGB").resize((W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(28))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.55)
    l1, l2, l3, btn = TEXT[lang]
    s23 = min(fit(l2, int(W*.085), lang, W), fit(l3, int(W*.085), lang, W))
    nframes = int(round(card_len * fps))
    for i in range(nframes):
        t = i / fps
        im = bg.copy()
        d = ImageDraw.Draw(im)
        text(d, (0, H*.24), l1, int(W*.13), GOLD, lang, W)
        text(d, (0, H*.36), l2, s23, WHITE, lang, W)
        text(d, (0, H*.43), l3, s23, WHITE, lang, W)
        # subscribe button pops in, then pulses
        k = min(1.0, t / 0.35)
        sc = (1 - (1 - k) ** 3) * (1 + 0.04 * math.sin(t * 7) * (t > 0.35))
        bw, bh = int(W * .62 * sc), int(W * .17 * sc)
        if bw > 10:
            bx, by = (W - bw) // 2 - int(W*.07), int(H*.56)
            d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 4, fill=RED)
            f = ImageFont.truetype(FONT, max(10, int(bh * .48)))
            kw = {"direction": "rtl", "language": "he"} if lang == "he" else {}
            tw = d.textlength(btn, font=f, **kw)
            d.text((bx + (bw - tw) / 2, by + bh * .22), btn, font=f, fill=WHITE, **kw)
            # bell to the right of the button, rings after the button lands
            ang = 18 * math.sin(t * 22) * math.exp(-max(0, t - .5) * 1.2) if t > .5 else 0
            b = bell(int(bh * 1.05), ang)
            im.paste(b, (bx + bw + int(W*.04), by - int(bh*.02)), b)
        im.save(os.path.join(tmp, f"f{i:04d}.png"))
    card = os.path.join(tmp, "card.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", f"{fps}", "-i",
                    os.path.join(tmp, "f%04d.png"), "-i", vo, "-af", "apad",
                    "-t", f"{card_len:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-r", f"{fps}", "-c:a", "aac", "-ar", "44100", "-ac", "2", card], check=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", src, "-i", card, "-filter_complex",
        f"[0:v]fps={fps},format=yuv420p,setsar=1[v0];[1:v]fps={fps},format=yuv420p,setsar=1[v1];"
        "[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];"
        "[1:a]aresample=44100,aformat=channel_layouts=stereo[a1];"
        "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "22", "-preset",
        "medium", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", dst],
        check=True)
    print(dst, f"{dur:.2f}s + {card_len:.2f}s card")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
