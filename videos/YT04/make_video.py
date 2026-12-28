"""YT04 – "מה היה קורה אם" v2 (kids-first, 2026-12-29): קופצים לחור שעובר דרך כל כדור הארץ.
Facts: Scientific American (fall through a tunnel along the diameter ~42 min, speed at the centre ~7,900 m/s ≈ 28,400 km/h);
Klotz 2015, Am. J. Phys. (with Earth's real density ~38 min) -> narration says "about 40 minutes";
Live Science / National Geographic (core about as hot as the surface of the Sun, ~5,000–6,000 °C);
geodatos antipodes (Tel Aviv's antipode: South Pacific, near the Austral Islands, French Polynesia);
frictionless tunnel -> you'd oscillate back and forth.
Look: Doctor Roni himself falls through the planet; constant motion, synth music + SFX mixed after render."""
import os, sys, math, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
from yt_series import tag, big, F, space_bg, cine

D = os.path.dirname(os.path.abspath(__file__))
TEMPO = 1.12
SUBS = {1: "קופצים לחור?!", 2: "נופלים מהר יותר ויותר", 3: "חם כמו השמש!", 4: "עפים למעלה בצד השני",
        5: "ספלאש באוקיינוס!", 6: "הלוך וחזור לנצח!"}
DOC = Image.open(os.path.join(ROOT, "character", "doctor.png")).convert("RGBA")
_E = {}


def earth_img(R):
    """Cross-section of the Earth (2R x 2R RGBA) with a vertical tunnel, Israel on top, the Pacific at the bottom."""
    if R in _E: return _E[R]
    S = 2 * R; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, S - 1, S - 1), fill=(110, 170, 80))
    d.pieslice((0, 0, S - 1, S - 1), 45, 135, fill=(40, 120, 210))   # the Pacific at the bottom (antipode)
    for rr, c in ((0.97, (150, 105, 70)), (0.92, (225, 95, 45)), (0.70, (240, 140, 40)),
                  (0.55, (250, 190, 60)), (0.36, (255, 225, 110)), (0.2, (255, 250, 200))):
        r = R * rr; d.ellipse((R - r, R - r, R + r, R + r), fill=c)
    # mantle swirls
    r = np.random.RandomState(4)
    for _ in range(40):
        a = r.rand() * 6.28; rad = R * (0.72 + r.rand() * 0.17)
        x, y = R + rad * math.cos(a), R + rad * math.sin(a); s = R * 0.03
        d.arc((x - s * 2, y - s, x + s * 2, y + s), 0, 180, fill=(250, 130, 60), width=max(2, int(R * 0.006)))
    # surface on top: trees + houses ("Israel")
    for k in range(-9, 10):
        a = math.radians(-90 + k * 2.2); x, y = R + R * math.cos(a), R + R * math.sin(a); s = R * 0.018
        if abs(k) < 2: continue
        if k % 3 == 0:
            d.rectangle((x - s, y - s * 1.6, x + s, y), fill=(240, 230, 210)); d.polygon([(x - s * 1.3, y - s * 1.6), (x + s * 1.3, y - s * 1.6), (x, y - s * 2.8)], fill=(200, 70, 55))
        else:
            d.rectangle((x - s * 0.2, y - s * 1.5, x + s * 0.2, y), fill=(90, 60, 40)); d.ellipse((x - s, y - s * 2.6, x + s, y - s * 1.1), fill=(60, 130, 60))
    # tunnel
    tw = max(30, R * 0.075)
    d.rectangle((R - tw / 2, 0, R + tw / 2, S), fill=(25, 20, 30))
    d.rectangle((R - tw / 2, 0, R - tw / 2 + tw * 0.12, S), fill=(60, 50, 60))
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    _E[R] = out; return out


def put_earth(frame, R, cx, cy):
    e = earth_img(R); frame.paste(e, (int(cx - R), int(cy - R)), e)


def doc(frame, x, y, h=260, ang=0.0, flip=False, squash=1.0):
    s = h / DOC.height; im = DOC.resize((int(DOC.width * s), int(h * squash)), Image.BILINEAR)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if ang: im = im.rotate(ang, resample=Image.BILINEAR, expand=True)
    frame.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)


def speed_lines(d, x, y, t, n=14, up=True, col=(255, 255, 255)):
    r = np.random.RandomState(int(t * 30))
    for _ in range(n):
        ox = x + r.randint(-140, 140); oy = y + r.randint(-260, 260); L = r.randint(80, 220)
        d.line((ox, oy, ox, oy + (-L if up else L)), fill=col, width=r.randint(3, 7))


def sun_icon(d, x, y, r, t):
    for i in range(12):
        a = i * math.pi / 6 + t; d.line((x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), x + r * 1.6 * math.cos(a), y + r * 1.6 * math.sin(a)), fill=(255, 200, 40), width=10)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 50)); d.ellipse((x - r * 0.5, y - r * 0.2, x - r * 0.25, y + r * 0.05), fill=(60, 40, 20)); d.ellipse((x + r * 0.25, y - r * 0.2, x + r * 0.5, y + r * 0.05), fill=(60, 40, 20))
    d.arc((x - r * 0.5, y - r * 0.1, x + r * 0.5, y + r * 0.6), 20, 160, fill=(60, 40, 20), width=8)


def ocean_bg(t):
    im = vgrad((90, 190, 245), (190, 235, 255)); d = ImageDraw.Draw(im)
    d.ellipse((800, 170, 940, 310), fill=(255, 235, 140))
    for i in range(4):
        x = (i * 300 + t * 30) % (W + 300) - 150; d.ellipse((x, 300 + i * 50, x + 230, 360 + i * 50), fill=(255, 255, 255))
    d.polygon([(0, 760), (180, 690), (330, 740), (330, 780), (0, 780)], fill=(120, 170, 140))  # far islands (horizon)
    d.polygon([(760, 780), (900, 700), (1080, 760), (1080, 780)], fill=(110, 160, 130))
    d.rectangle((0, 780, W, H), fill=(30, 130, 210))
    for y in range(800, H, 60):
        for x in range(-60, W, 140):
            xx = x + 40 * math.sin(t * 2 + y * 0.02); d.arc((xx, y, xx + 120, y + 30), 200, 340, fill=(140, 210, 255), width=5)
    # island with a palm (the Austral Islands vibe)
    d.ellipse((620, 880, 1020, 990), fill=(240, 220, 150))
    d.line((820, 920, 860 + 10 * math.sin(t * 2), 700), fill=(120, 80, 40), width=18)
    px, py = 860 + 10 * math.sin(t * 2), 700
    for a in (-160, -120, -60, -20, 200):
        d.chord((px - 120, py - 40, px + 120, py + 60), a - 30, a + 30, fill=(50, 150, 60))
        d.line((px, py, px + 130 * math.cos(math.radians(a)), py + 50 + 40 * math.sin(math.radians(a))), fill=(40, 130, 50), width=16)
    return im


def make_cover(t=0.0):
    im = space_bg(t); put_earth(im, 520, 540, 1150)
    doc(im, 540, 620, 300, ang=170)
    return cover(cine(im, (540, 1000)), "?!", "קופצים לחור", "דרך כל כדור הארץ", "מה היה קורה אם")


def scene(k, lt, dur, t):
    p = min(1.0, lt / dur)
    im = space_bg(t); d = ImageDraw.Draw(im)
    if k == 1:  # standing on the edge of the hole, wobbling
        R = 1500; cy = 900 + R
        put_earth(im, R, 540, cy)
        wob = 14 * math.sin(t * 9)
        doc(im, 610, 780 - abs(wob) * 0.5, 280, ang=wob)
        d = ImageDraw.Draw(im)
        if p > 0.25: bubble(d, 300, 600, "?!", s=1.2, size=80)
        big(d, 540, 300, "קופצים?!", 190, RED)
        return punch(im, 1 + 0.08 * ease(p), 540, 850, t=t)
    if k == 2:  # falling down the tunnel, camera follows
        R = 1500; depth = 300 + 1500 * (ease(p) ** 1.6)
        put_earth(im, R, 540, 900 + R - depth)
        d = ImageDraw.Draw(im); speed_lines(d, 540, 900, t, n=10 + int(30 * p))
        doc(im, 540, 900, 260, ang=180 + 25 * math.sin(t * 6) + 360 * p)
        d = ImageDraw.Draw(im)
        tag(d, 540, 260, "נופלים!", 90, fill=GOLD)
        n = int(28000 * ease(p) ** 2)
        tag(d, 540, 440, f"{n:,} קמ\"ש", 70, fill=WHITE)
        return punch(im, 1.04 + 0.04 * math.sin(t * 7), 540, 900, shake=4 + 8 * p, t=t)
    if k == 3:  # the core: as hot as the Sun, top speed
        R = 1100; put_earth(im, R, 540, 1000)
        glow = Image.new("RGBA", (W, H), (255, 220, 120, int(60 + 40 * math.sin(t * 8)))); im.paste(glow, (0, 0), glow)
        d = ImageDraw.Draw(im); speed_lines(d, 540, 1000, t, n=40, col=(255, 255, 220))
        y = 1000 + 600 * math.sin((p - 0.5) * 2.6)
        doc(im, 540, y, 240, ang=180 + 720 * p)
        d = ImageDraw.Draw(im)
        sun_icon(d, 200, 360, 70, t)
        big(d, 640, 330, "חם כמו השמש!", 110, RED)
        if p > 0.45: tag(d, 540, 560, "28,000 קמ\"ש!", 90, fill=GOLD)
        return punch(im, 1.05 + 0.03 * math.sin(t * 11), 540, 1000, shake=10, t=t)
    if k == 4:  # whole planet: rising up on the other side, slowing down, a clock
        R = 520; put_earth(im, R, 540, 1000)
        y = 1000 + (R - 60) * ease(p)
        doc(im, 540, y, 160, ang=180 + 8 * math.sin(t * 5))
        d = ImageDraw.Draw(im)
        cx, cy = 880, 330; d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=WHITE, outline=NAVY, width=10)
        a = -math.pi / 2 + 2 * math.pi * min(1, p * 1.2) * 0.67
        d.line((cx, cy, cx + 85 * math.cos(a), cy + 85 * math.sin(a)), fill=RED, width=10); d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=NAVY)
        tag(d, 400, 300, "עפים למעלה!", 76)
        if p > 0.4: big(d, 400, 470, "40 דקות", 130)
        return punch(im, 1 + 0.06 * ease(p), 540, 1100, t=t)
    if k == 5:  # pop out of the Pacific: splash!
        im = ocean_bg(t); d = ImageDraw.Draw(im)
        q = min(1, p * 2.2); jump = math.sin(q * math.pi) * 520
        r = np.random.RandomState(7)
        for i in range(26):
            a = math.radians(200 + i * 5.5); sp = (0.4 + r.rand()) * 420 * min(1, q * 1.5)
            x = 380 + sp * math.cos(a) * 1.3; y = 1150 - sp * abs(math.sin(a)) * 1.4 + 300 * q * q
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(220, 245, 255))
        d.ellipse((260, 1110, 500, 1190), outline=WHITE, width=10)
        doc(im, 380, 1100 - jump, 300, ang=25 * math.sin(t * 6), squash=1.0 - 0.15 * math.sin(t * 12) * (1 - q))
        d = ImageDraw.Draw(im)
        big(d, 540, 300, "ספלאש!", 200, (40, 120, 220))
        if p > 0.35: tag(d, 540, 500, "האוקיינוס השקט", 70, fill=GOLD)
        if p > 0.6: tag(d, 540, 650, "הצד השני של תל אביב", 54, fill=WHITE)
        return punch(im, 1 + 0.06 * ease(p), 400, 1000, shake=12 if p < 0.15 else 0, t=t)
    if k == 6:  # ping-pong through the planet forever
        R = 520; put_earth(im, R, 540, 1000)
        y = 1000 - (R - 40) * math.cos(t * 2.6)
        doc(im, 540, y, 140, ang=180 * (1 if math.sin(t * 2.6) > 0 else 0) + 20 * math.sin(t * 9))
        d = ImageDraw.Draw(im)
        tag(d, 540, 280, "הלוך וחזור. לנצח!", 76, fill=GOLD)
        if p > 0.4: tag(d, 540, 440, "שלחו לחבר שהייתם קופצים איתו", 50, fill=RED, tcol=WHITE)
        return punch(im, 1 + 0.04 * ease(p), 540, 1000, t=t)


# ------------------------------------------------------------------ music + SFX (synthesised, no external files)
SR = 44100


def timeline(LEAD=0.2, TAIL=0.4, X=0.3):
    durs = []
    for i in range(1, 7):
        with wave.open(f"{D}/vo/{i}.wav") as w: L = w.getnframes() / w.getframerate() / TEMPO
        durs.append(L + (0.0 if i == 1 else LEAD) + TAIL)
    st = [0.0]
    for i in range(1, 6): st.append(st[-1] + durs[i - 1] - X)
    return st, st[-1] + durs[-1]


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)


def music(total):
    bpm = 124; beat = 60 / bpm; n = int(total * SR) + SR; out = np.zeros(n, np.float32)
    rnd = np.random.RandomState(1)
    kick = np.sin(2 * np.pi * np.cumsum(np.linspace(150, 45, int(0.25 * SR))) / SR) * env(int(0.25 * SR), 0.002, 0.09)
    hat = rnd.randn(int(0.05 * SR)) * env(int(0.05 * SR), 0.001, 0.012); hat = np.diff(hat, prepend=0)
    clap = rnd.randn(int(0.15 * SR)) * env(int(0.15 * SR), 0.002, 0.04)
    roots = [57, 53, 60, 55]  # A F C G – bright and bouncy
    b = 0
    while b * beat < total:
        i = int(b * beat * SR)
        def add(x, at, g):
            at = int(at); e = min(n, at + len(x)); out[at:e] += g * x[:e - at]
        add(kick, i, 0.55)
        add(hat, i + beat * SR / 2, 0.18); add(hat, i, 0.10)
        if b % 2 == 1: add(clap, i, 0.25)
        bar = int(b // 4) % 4; f = 440 * 2 ** ((roots[bar] - 69 - 12) / 12)
        L = int(beat * SR * 0.9); tt = np.arange(L) / SR
        bass = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt)
        add(bass * env(L, 0.005, 0.18), i, 0.16)
        if b % 2 == 0:  # plucky arpeggio
            for j, semi in enumerate((12, 16, 19, 24)):
                fa = f * 2 ** (semi / 12) * 2; La = int(beat * SR / 2)
                ta = np.arange(La) / SR; tone = np.sin(2 * np.pi * fa * ta) + 0.3 * np.sin(4 * np.pi * fa * ta)
                add(tone * env(La, 0.003, 0.07), i + j * beat * SR / 4, 0.07)
        b += 1
    return out


def whoosh(L=0.9, up=False):
    n = int(L * SR); x = np.random.RandomState(3).randn(n)
    fc = np.linspace(300, 3000, n) if up else np.linspace(3000, 300, n)
    y = np.zeros(n); a = 0.0
    for i in range(n):  # one-pole low-pass with a sweeping cutoff
        k = 1 - math.exp(-2 * math.pi * fc[i] / SR); a += k * (x[i] - a); y[i] = a
    return (y * np.sin(np.linspace(0, math.pi, n)) * 1.6).astype(np.float32)


def boom(L=1.2):
    n = int(L * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (60 - 25 * t) * t) * np.exp(-t / 0.35) + 0.3 * np.random.RandomState(5).randn(n) * np.exp(-t / 0.08)).astype(np.float32)


def splash(L=1.0):
    n = int(L * SR); x = np.random.RandomState(9).randn(n); y = np.zeros(n); a = 0
    for i in range(n): a += 0.25 * (x[i] - a); y[i] = a
    return (y * np.exp(-np.arange(n) / SR / 0.25) * 2.2).astype(np.float32)


def boing(L=0.5, f0=300):
    t = np.arange(int(L * SR)) / SR
    return (np.sin(2 * np.pi * (f0 + 160 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4)) * t) * np.exp(-t / 0.18)).astype(np.float32)


def mix_audio(video):
    st, total = timeline()
    vo = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", video, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    voice = np.frombuffer(vo, np.int16).astype(np.float32) / 32768
    n = len(voice); bed = music(n / SR)[:n] * 0.32
    sfx = np.zeros(n, np.float32)
    def add(x, at, g=1.0):
        i = int(at * SR); e = min(n, i + len(x)); sfx[i:e] += g * x[:e - i]
    add(boing(0.4, 500), 0.05, 0.35); add(boing(0.5, 380), st[0] + 2.2, 0.3)
    add(whoosh(1.6), st[1] + 0.1, 0.55); add(whoosh(1.2), st[1] + 2.6, 0.4)
    add(boom(1.4), st[2] + 0.15, 0.6); add(whoosh(1.0), st[2] + 2.0, 0.4)
    add(whoosh(1.2, up=True), st[3] + 0.2, 0.45)
    add(splash(1.1), st[4] + 0.05, 0.7); add(boing(0.5, 420), st[4] + 1.4, 0.3)
    for k in range(4): add(whoosh(0.5, up=k % 2 == 0), st[5] + 0.3 + k * 1.2, 0.3)
    duck = np.convolve(np.abs(voice), np.ones(2205) / 2205, mode="same"); duck = 1 - 0.45 * np.clip(duck * 12, 0, 1)
    out = np.clip(voice * 1.05 + bed * duck + sfx * 0.8, -1, 1)
    wav = f"{D}/mix.wav"
    with wave.open(wav, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    final = os.path.join(D, "..", "YT04.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", final], check=True)
    os.remove(wav); os.remove(video)


if __name__ == "__main__":
    make_cover().save(f"{D}/cover.jpg", quality=92)
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        o = Image.new("RGB", (216 * 6, 384 * 2))
        for i in range(12):
            k = i // 2 + 1; lt = 0.6 if i % 2 == 0 else 4.5
            im = scene(k, lt, 5.5, 3 + lt); subtitle(im, SUBS[k], 1480, size=70)
            o.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
        o.save(f"{D}/frames.jpg", quality=85)
    else:
        raw = os.path.join(D, "raw.mp4")
        total = render_video(D, 6, scene, SUBS, raw, ROOT, SUB_SIZE=66, TEMPO=TEMPO, DOCTOR=False)
        mix_audio(raw); print(f"{total:.1f}s")
