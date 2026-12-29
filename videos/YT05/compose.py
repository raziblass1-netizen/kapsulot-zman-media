"""Compose YT05 (3D hole-through-the-Earth Short): 8 fps Cycles shots -> 24 fps (minterpolate) 1080x1920,
PIL overlays (big text, tags, Hebrew subtitles), audio = the finished YT04 mix (same narration timeline + music + SFX)."""
import os, sys, math, subprocess, glob, shutil
import numpy as np
from PIL import Image, ImageDraw
REPO = "/home/claude/kapsulot-zman-media"
sys.path.insert(0, f"{REPO}/tools")
from anim_lib import subtitle, GOLD, RED, WHITE, NAVY
from yt_series import tag, big

FR = "/home/claude/yt05"; UP = f"{FR}/up"; FPS = 24; RFPS = 8
ST = [0.0, 4.06, 9.24, 15.25, 20.28, 26.14]; TOTAL = 34.43
DUR = {k: (ST[k] if k < 6 else TOTAL) - ST[k - 1] for k in range(1, 7)}
SUBS = {1: "קופצים לחור?!", 2: "נופלים מהר יותר ויותר", 3: "חם כמו השמש!", 4: "עפים למעלה בצד השני",
        5: "ספלאש באוקיינוס!", 6: "הלוך וחזור לנצח!"}


def clock(d, cx, cy, p):
    d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=WHITE, outline=NAVY, width=10)
    a = -math.pi / 2 + 2 * math.pi * min(1, p * 1.2) * 0.67
    d.line((cx, cy, cx + 85 * math.cos(a), cy + 85 * math.sin(a)), fill=RED, width=10); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=NAVY)


def overlay(im, k, lt):
    p = min(1, lt / DUR[k]); d = ImageDraw.Draw(im)
    if k == 1:
        big(d, 540, 290, "קופצים?!", 190, RED)
    elif k == 2:
        tag(d, 540, 260, "נופלים!", 90); n = int(28000 * p ** 2); tag(d, 540, 440, f"{n:,} קמ\"ש", 70, fill=WHITE)
    elif k == 3:
        big(d, 540, 300, "חם כמו השמש!", 120, RED)
        if p > 0.45: tag(d, 540, 500, "28,000 קמ\"ש!", 90)
    elif k == 4:
        tag(d, 380, 300, "עפים למעלה!", 76); clock(d, 880, 320, p)
        if p > 0.4: big(d, 380, 470, "40 דקות", 130)
    elif k == 5:
        big(d, 540, 290, "ספלאש!", 200, (40, 120, 220))
        if p > 0.35: tag(d, 540, 490, "האוקיינוס השקט", 70)
        if p > 0.6: tag(d, 540, 640, "הצד השני של תל אביב", 54, fill=WHITE)
    elif k == 6:
        tag(d, 540, 280, "הלוך וחזור. לנצח!", 76)
        if p > 0.4: tag(d, 540, 440, "שלחו לחבר שהייתם קופצים איתו", 50, fill=RED, tcol=WHITE)
    subtitle(im, SUBS[k], 1480, size=66)
    return im


def upscale(k):
    od = f"{UP}/s{k}"; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(RFPS), "-i", f"{FR}/s{k}/%04d.jpg",
                    "-vf", f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5",
                    "-q:v", "3", f"{od}/%05d.jpg"], check=True)


def main():
    for k in range(1, 7): upscale(k)
    raw = f"{FR}/raw.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    for k in range(1, 7):
        fs = sorted(glob.glob(f"{UP}/s{k}/*.jpg")); n = int(round(DUR[k] * FPS))
        for fi in range(n):
            im = Image.open(fs[min(fi, len(fs) - 1)]).convert("RGB")
            p.stdin.write(np.asarray(overlay(im, k, fi / FPS)).tobytes())
    p.stdin.close(); p.wait()
    out = f"{REPO}/videos/YT05.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", f"{REPO}/videos/YT04.mp4", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest", out], check=True)
    subprocess.run(["python3", f"{REPO}/tools/yt_endcard.py", out, f"{REPO}/videos/YT05_yt.mp4", "he"], check=True)


if __name__ == "__main__":
    main()
