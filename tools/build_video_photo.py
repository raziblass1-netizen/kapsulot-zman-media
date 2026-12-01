"""Narrated video presented by the photo-realistic 'פרופסור קפסולה' (character/professor.jpg) with lip-sync.

Usage:
  python3 tools/build_video_photo.py videos/NNN <num_cards> videos/NNN.mp4 videos/NNN/vo

Layout (1080x1920): the professor fills the top part (gentle zoom + breathing, mouth synced to the narration);
the lower part shows the text of the current card (cropped from videos/NNN/card_K.jpg) with crossfades.
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lipsync import talk

FPS = 30; W, H = 1080, 1920; LEAD = 0.3; TAIL = 0.8; X = 0.4
TOP_H = 1060
GOLD = (233, 185, 73); NAVY = (20, 33, 61)
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTO = os.path.join(HERE, "..", "character", "professor.jpg")
FB = os.path.join(HERE, "fonts", "LiberationSans-Bold.ttf")

def read_wav(p):
    with wave.open(p) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype={1: np.int8, 2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    a /= float(2 ** (8 * sw - 1))
    if sr != 44100:
        a = np.interp(np.linspace(0, len(a), int(len(a) * 44100 / sr), endpoint=False), np.arange(len(a)), a)
    return a.astype(np.float32)

def mouth_curve(audio, nfr):
    """Per-frame mouth openness from the narration: band-limited energy, fast attack, slower release."""
    spf = 44100 / FPS; vals = []
    for i in range(nfr):
        seg = audio[int(i * spf):int((i + 1) * spf)]
        vals.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    v = np.array(vals)
    ref = np.percentile(v[v > 0.005], 85) if (v > 0.005).any() else 1.0
    v = np.clip(v / ref, 0, 1.2)
    v = np.where(v < 0.12, 0, v)            # closed in silences
    out = np.zeros_like(v); cur = 0.0
    for i, x in enumerate(v):
        cur = cur + (x - cur) * (0.75 if x > cur else 0.45)   # attack / release
        out[i] = cur
    # subtle syllable flutter so long vowels don't freeze
    out = out * (0.85 + 0.15 * np.abs(np.sin(np.arange(len(out)) * 0.9)))
    return np.clip(out, 0, 1)

def main():
    d_, n, out, vo = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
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
    nfr = int(total * FPS)
    mouth = mouth_curve(audio, nfr)

    photo = np.array(Image.open(PHOTO).convert("RGB"))
    PH, PW = photo.shape[:2]
    # base crop around the professor (face + pointer), aspect = W:TOP_H
    cx, cy = 900, 900; ch = 1640; cw = ch * W / TOP_H
    # lower panels from cards
    panels = []
    for i in range(1, n + 1):
        c = Image.open(f"{d_}/card_{i}.jpg").convert("RGB").resize((W, 1920))
        p = c.crop((0, 400, W, 400 + (H - TOP_H)))
        dr = ImageDraw.Draw(p)
        dr.rectangle((0, 0, W, 6), fill=GOLD)
        dr.text((W // 2, H - TOP_H - 70), "@kapsulot.zman", font=ImageFont.truetype(FB, 40), fill=GOLD, anchor="mm")
        panels.append(p)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav_path, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(nfr):
        t = f / FPS
        # professor: lip-sync on the full photo, then slow zoom + breathing
        img = talk(photo, float(mouth[f]), t)
        z = 1.0 + 0.06 * (t / total) + 0.006 * math.sin(t * 1.6)
        w_, h_ = cw / z, ch / z
        ox = cx + 12 * math.sin(t * 0.35); oy = cy - 6 * math.sin(t * 0.5)
        box = (max(0, ox - w_ / 2), max(0, oy - h_ / 2), min(PW, ox + w_ / 2), min(PH, oy + h_ / 2))
        top = Image.fromarray(img).crop(tuple(int(v) for v in box)).resize((W, TOP_H), Image.BILINEAR)
        frame = Image.new("RGB", (W, H), NAVY); frame.paste(top, (0, 0))
        i = max(k for k in range(n) if starts[k] <= t)
        panel = panels[i]
        if i > 0 and t < starts[i] + X:
            panel = Image.blend(panels[i - 1], panels[i], (t - starts[i]) / X)
        frame.paste(panel, (0, TOP_H))
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav_path)
    print(f"{total:.1f}s")

if __name__ == "__main__":
    main()
