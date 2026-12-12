"""Video 022 (sample, dialogue format) – למה לישראלים כמעט אין אלרגיה לבוטנים? (במבה).
Format modelled on the user's reference page: one persistent host + a second character who asks, a fixed question title
on top, 1–3-word karaoke captions, Israeli slang, a 'tomorrow' teaser and a targeted share ask.
Boy doctor = original male voice (soniox tts-rt-v2); girl doctor = female voice (Tamar, ElevenLabs).
Facts: Du Toit et al., J Allergy Clin Immunol 2008 (UK Jewish 1.85% vs Israel 0.17%, ~10x; Israeli infants eat peanut
early, mainly Bamba); Gideon Lack's lecture in Israel where only 2–3 hands went up; LEAP trial (NEJM 2015): early
peanut introduction lowered peanut allergy; guidelines changed. Ends with 'ask your doctor first'."""
import os, sys, math, subprocess, wave, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from anim_lib import *
import doctor_rig as RIG
_s = importlib.util.spec_from_file_location("v019", os.path.join(ROOT, "videos", "019", "make_video.py"))
v019 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v019)
tag, big, israel_flag, BLUE = v019.tag, v019.big, v019.israel_flag, v019.BLUE

D = os.path.dirname(os.path.abspath(__file__))  # samples/bamba_dialogue
FPS, TEMPO, GAP = 25, 1.1, 0.12
F = lambda n: ImageFont.truetype(FB, n)
LINES = [  # (speaker, text)  – the text is only used for the karaoke captions
    ("girl", "רגע, זה נכון שבמבה הצילה את ישראל מאלרגיה?!"),
    ("boy", "וואלה, יש מצב. תקשיבי: ילדים יהודים באנגליה סובלים מאלרגיה לבוטנים פי עשרה יותר מילדים בישראל."),
    ("girl", "פי עשרה?! אבל זה אותם גנים!"),
    ("boy", "בדיוק! רופא בריטי מגיע להרצאה בישראל ושואל: מי פה ראה אלרגיה לבוטנים? רק שתיים שלוש ידיים. בלונדון, כל האולם היה מרים יד."),
    ("girl", "אז מה ההבדל?"),
    ("boy", "במבה! באנגליה אמרו להורים להרחיק בוטנים מתינוקות. ובישראל? תינוקות אוכלים במבה כבר מגיל כמה חודשים."),
    ("girl", "רגע, אז הבמבה... שומרת עליהם?"),
    ("boy", "מחקר ענק מצא שחשיפה מוקדמת לבוטנים מורידה בהרבה את הסיכוי לאלרגיה. והעולם כולו שינה את ההמלצות... בגלל חטיף ישראלי. רק תתייעצו קודם עם הרופא, כן?"),
    ("girl", "מטורף. ומה מחר?"),
    ("boy", "מחר: זר הפרחים שחשף את הנאצי הכי מבוקש. ועכשיו, שלחו את זה לאמא שתמיד מחזיקה במבה בתיק!"),
]
TITLE = ("למה לישראלים כמעט אין", "אלרגיה לבוטנים?!")


def load_audio():
    clips = []
    for i in range(1, len(LINES) + 1):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{D}/vo/{i}.wav", "-af", f"atempo={TEMPO}", "-ac", "1", "-ar", "44100", "-f", "f32le", "-"], capture_output=True).stdout
        clips.append(np.frombuffer(raw, np.float32).copy())
    starts, t = [], 0.0
    for c in clips: starts.append(t); t += len(c) / 44100 + GAP
    total = t + 0.6
    audio = np.zeros(int(total * 44100) + 44100, np.float32)
    for st, c in zip(starts, clips): o = int(st * 44100); audio[o:o + len(c)] += c
    return clips, starts, total, audio


def energy_track(clips, starts, total):
    n = int(total * FPS) + 2; e = {"boy": np.zeros(n), "girl": np.zeros(n)}
    spf = 44100 // FPS
    for (who, _), c, st in zip(LINES, clips, starts):
        rms = np.array([np.sqrt(np.mean(c[k * spf:(k + 1) * spf] ** 2)) for k in range(len(c) // spf)])
        if len(rms) == 0: continue
        rms = rms / (np.percentile(rms, 90) + 1e-6)
        f0 = int(st * FPS)
        for k, v in enumerate(rms):
            if f0 + k < n: e[who][f0 + k] = min(1, v)
    for who in e:  # smooth attack / release
        cur = 0; out = e[who].copy()
        for i, v in enumerate(e[who]): cur += (v - cur) * (.75 if v > cur else .45); out[i] = cur
        e[who] = out
    return e


def word_chunks(text, dur):
    words = text.replace("?!", "?! ").split(); chunks = []
    i = 0
    while i < len(words):
        k = 1 if len(words[i]) > 6 else 2
        chunks.append(" ".join(words[i:i + k])); i += k
    weights = [len(c) + 2 for c in chunks]; tot = sum(weights); t = 0; out = []
    for c, w in zip(chunks, weights):
        out.append((t, t + dur * w / tot, c)); t += dur * w / tot
    return out


# ------------------------------------------------------------------ backgrounds (one per line)
def bag(d, x, y, s=1.0, t=0.0):
    w, h = 260 * s, 360 * s; wob = math.sin(t * 2) * 6 * s
    d.polygon([(x - w / 2, y - h / 2 + wob), (x + w / 2, y - h / 2 - wob), (x + w / 2 - 10 * s, y + h / 2), (x - w / 2 + 10 * s, y + h / 2)], fill=(240, 130, 30))
    d.rectangle((x - w / 2 + 6 * s, y - h / 2 + 6 * s, x + w / 2 - 6 * s, y - h / 2 + 50 * s), fill=(250, 200, 60))
    d.text((x, y), "במבה", font=F(int(90 * s)), fill=(30, 60, 160), anchor="mm", direction="rtl", stroke_width=int(4 * s), stroke_fill=WHITE)
    for i in range(5):
        px = x - 80 * s + i * 40 * s; py = y + 110 * s
        d.rounded_rectangle((px - 14 * s, py - 30 * s, px + 14 * s, py + 30 * s), radius=int(14 * s), fill=(245, 200, 110))


def puff(d, x, y, s=1.0, a=0.0):
    d.rounded_rectangle((x - 16 * s, y - 40 * s, x + 16 * s, y + 40 * s), radius=int(16 * s), fill=(245, 200, 110), outline=(200, 140, 60), width=max(1, int(3 * s)))


def bg(i, lt, t):
    im = vgrad((24, 30, 58), (58, 46, 80)); d = ImageDraw.Draw(im)
    rnd = np.random.RandomState(i)
    for k in range(14):  # floating puffs
        x = (rnd.rand() * W + t * 30 * (rnd.rand() - .5)) % W; y = 560 + rnd.rand() * 500 + math.sin(t + k) * 12
        puff(d, x, y, .5 + rnd.rand() * .4)
    if i == 0:
        bag(d, 540, 800, 1.3, t); bubble(d, 760, 560, "?!", 1.1, col=(255, 240, 170))
    elif i == 1:
        flag(d, 200, 560, "uk", 1.6, t); israel_flag(d, 700, 560, 1.15, t)
        big(d, 330, 960, "×10", 150, col=RED); d.text((330, 1060), "אלרגיה", font=F(54), fill=WHITE, anchor="mm", direction="rtl")
        d.text((820, 960), "פחות", font=F(70), fill=(120, 220, 140), anchor="mm", direction="rtl", stroke_width=6, stroke_fill=(10, 20, 30))
    elif i == 2:
        for k, cx in enumerate((300, 780)):
            for j in range(10):
                y = 620 + j * 40; a = math.sin(j * .7 + t * 2) * 60
                d.ellipse((cx + a - 14, y - 14, cx + a + 14, y + 14), fill=(120, 190, 255)); d.ellipse((cx - a - 14, y - 14, cx - a + 14, y + 14), fill=(255, 150, 190))
        big(d, 540, 820, "=", 160, col=GOLD)
    elif i == 3:
        london = lt > 6.5
        for r_ in range(4):
            for c in range(8):
                hx = 110 + c * 125 + (r_ % 2) * 40; hy = 700 + r_ * 110
                d.ellipse((hx - 34, hy - 34, hx + 34, hy + 34), fill=(90 + 20 * (c % 3), 70, 60))
                d.rectangle((hx - 40, hy + 30, hx + 40, hy + 90), fill=(60, 80, 120))
                up = london or (r_, c) in ((1, 2), (2, 6), (0, 5))
                if up: d.line((hx + 30, hy + 30, hx + 46, hy - 70), fill=SKIN, width=16); d.ellipse((hx + 32, hy - 92, hx + 62, hy - 62), fill=SKIN)
        tag(d, 540, 560, "לונדון: כל האולם" if london else "ישראל: 2–3 ידיים", 60, fill=RED if london else GOLD, tcol=WHITE if london else NAVY)
    elif i == 4:
        for k in range(5):
            big(d, 160 + k * 190, 760 + math.sin(t * 3 + k) * 30, "?", 140, col=GOLD)
    elif i == 5:
        flag(d, 120, 560, "uk", 1.1, t); d.ellipse((150, 760, 330, 940), outline=RED, width=14); d.line((180, 790, 300, 910), fill=RED, width=14)
        d.text((240, 850), "בוטנים", font=F(40), fill=WHITE, anchor="mm", direction="rtl")
        israel_flag(d, 640, 560, .9, t)
        bx, by = 760, 880  # a happy baby with a puff
        d.ellipse((bx - 110, by - 40, bx + 110, by + 150), fill=(250, 245, 235)); d.ellipse((bx - 80, by - 170, bx + 80, by - 10), fill=SKIN)
        for sx in (-1, 1): d.ellipse((bx + sx * 30 - 9, by - 110, bx + sx * 30 + 9, by - 92), fill=INK)
        d.arc((bx - 30, by - 90, bx + 30, by - 45), 20, 160, fill=INK, width=5)
        puff(d, bx + 120, by - 60 + math.sin(t * 4) * 10, 1.2)
    elif i == 6:
        d.polygon([(540, 600), (760, 680), (740, 900), (540, 1060), (340, 900), (320, 680)], fill=(60, 140, 220), outline=WHITE)
        bag(d, 540, 830, .55, t)
    elif i == 7:
        d.line((140, 620, 140, 1040), fill=WHITE, width=6); d.line((140, 1040, 940, 1040), fill=WHITE, width=6)
        q = min(1, lt / 3)
        pts = [(140 + 800 * k / 20, 700 + 300 * (k / 20) ** .7 * q) for k in range(21)]
        d.line(pts, fill=(120, 230, 150), width=12)
        tag(d, 540, 560, "מחקר LEAP: חשיפה מוקדמת = פחות אלרגיה", 44, fill=WHITE)
        if lt > 7: tag(d, 540, 1110, "קודם להתייעץ עם הרופא!", 50, fill=RED, tcol=WHITE)
    elif i == 8:
        d.rounded_rectangle((380, 600, 700, 920), radius=30, fill=WHITE); d.rectangle((380, 600, 700, 680), fill=RED)
        d.text((540, 640), "מחר", font=F(54), fill=WHITE, anchor="mm", direction="rtl"); d.text((540, 800), "?", font=F(150), fill=INK, anchor="mm")
    else:
        sky = ImageDraw.Draw(im)
        for k in range(5):
            c = [(230, 60, 80), (250, 200, 60), (240, 120, 170), (230, 60, 80), (250, 240, 240)][k]
            fx, fy = 540 + (k - 2) * 60, 760 - abs(k - 2) * 30
            d.ellipse((fx - 50, fy - 50, fx + 50, fy + 50), fill=c)
        d.polygon([(460, 820), (620, 820), (560, 1000), (520, 1000)], fill=(235, 230, 210))
        tag(d, 540, 560, "מחר: זר הפרחים שחשף נאצי", 52, fill=GOLD)
    return im


def title_layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((540, 300), TITLE[0], font=F(76), fill=WHITE, anchor="mm", direction="rtl", stroke_width=9, stroke_fill=(10, 10, 20))
    d.text((540, 400), TITLE[1], font=F(96), fill=(240, 50, 50), anchor="mm", direction="rtl", stroke_width=10, stroke_fill=(10, 10, 20))
    return im


def karaoke(im, txt, who, p):
    d = ImageDraw.Draw(im); f = F(96)
    x = 540; y = 1045
    s = 1 + .12 * max(0, 1 - p * 6)
    f = F(int(96 * s))
    d.text((x, y), txt, font=f, fill=(255, 224, 70) if who == "boy" else WHITE, anchor="mm", direction="rtl", stroke_width=10, stroke_fill=(10, 10, 20))


def main(preview=False):
    clips, starts, total, audio = load_audio()
    EN = energy_track(clips, starts, total)
    TL = title_layer()
    chunks = [word_chunks(txt, len(c) / 44100) for (_, txt), c in zip(LINES, clips)]
    n = int(total * FPS)
    if not preview:
        wav = f"{D}/tmp_audio.wav"
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                                "-movflags", "+faststart", os.path.join(D, "bamba_dialogue.mp4")], stdin=subprocess.PIPE)
    shots = []
    pick = [int(s_ * FPS) + 20 for s_ in starts] if preview else []
    for fi in range(n):
        if preview and fi not in pick: continue
        t = fi / FPS
        i = max(k for k, s_ in enumerate(starts) if s_ <= t + 1e-6)
        lt = t - starts[i]; who = LINES[i][0]
        im = bg(i, lt, t)
        if lt < .3:  # quick zoom-in on every new line
            im = punch(im, 1 + .08 * (1 - lt / .3), 540, 800, t=t)
        im.paste(TL, (0, 0), TL)
        eb, eg = float(EN["boy"][fi]), float(EN["girl"][fi])
        RIG.draw_at(im, t, eg, 830, -1, 0.0, "girl", "flask", h=560 if who != "girl" else 600, base_y=1690, gesture=.3 if who == "girl" and lt < .4 else 0)
        RIG.draw_at(im, t, eb, 270, 1, 0.0, "boy", "bamba", h=600 if who != "boy" else 640, base_y=1720, gesture=.3 if who == "boy" and lt < .4 else 0)
        for a, b, txt in chunks[i]:
            if a <= lt < b: karaoke(im, txt, who, (lt - a) / max(.01, b - a)); break
        if preview: shots.append(im.resize((216, 384)))
        else: enc.stdin.write(im.tobytes())
    if preview:
        o = Image.new("RGB", (216 * 5, 384 * 2))
        for k, s_ in enumerate(shots): o.paste(s_, ((k % 5) * 216, (k // 5) * 384))
        o.save("/tmp/f022.jpg")
    else:
        enc.stdin.close(); enc.wait(); os.remove(wav)
    print(f"{total:.1f}s")


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "frames")
