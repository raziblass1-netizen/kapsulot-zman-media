"""Video 003 – צבא הרפאים (Ghost Army): hook card -> animated story -> closing card, told by פרופסור קפסולה."""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import lipsync
from anim_lib import *
from build_video_mascot import prop

D = os.path.dirname(os.path.abspath(__file__))
FPS = 30; LEAD = 0.25; TAIL = 0.7; X = 0.35

SUBS = {
    2: "לפני כ-80 שנה, בצבא ארצות הברית, הייתה יחידה סודית: צבא הרפאים",
    3: "החיילים ניפחו טנקים מגומי, כמו בלונים ענקיים!",
    4: "מטוסי ריגול ראו שורות של טנקים... מזויפים",
    5: "בלילה: רמקולים ענקיים השמיעו קולות של טנקים",
    6: "ארבעה חיילים הרימו טנק ענק בידיים!",
    7: "והכי מטורף? רבים מהחיילים היו ציירים ואמנים",
}

def scene(k, lt, dur, t):
    p = lt / dur
    if k == 1:
        im = Image.open(f"{D}/card_hook.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        prop(d, "question", 300, 1480, 1.0, t); return im
    if k == 8:
        im = Image.open(f"{D}/card_end.jpg").convert("RGB"); d = ImageDraw.Draw(im)
        prop(d, "tank", 300, 1490, 0.9, t); return im
    if k == 2:
        im = day_bg(); d = ImageDraw.Draw(im)
        cloud(d, 120 + 40 * p, 560, 1.0); cloud(d, 640 - 30 * p, 700, 0.8)
        tx = 1350 - 900 * ease(p * 1.4)
        truck_speaker(d, tx, 1240, 1.1, t, waves=False)
        for i in range(3):
            d.rounded_rectangle((tx - 210 + i * 80, 990, tx - 140 + i * 80, 1050), radius=18, fill=(150, 130, 90), outline=INK, width=3)
        title(im, "צבא הרפאים", 820, 120 if p > 0.25 else int(120 * ease(p * 4)) + 1)
        return im
    if k == 3:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 700, 560, 0.9)
        infl = ease((p - 0.08) / 0.8)
        tank(d, 380, 1240, 1.0, inflate=infl, wobble=t * 6)
        soldier(d, 800, 1240, 1.05, t, arms="pump", face="smile")
        d.line((725, 1130, 610, 1160), fill=(60, 60, 60), width=10)  # hose
        if infl > 0.95: bubble(d, 380, 860, "פוּף!", 1.0, col=(255, 240, 170))
        return im
    if k == 4:
        im = day_bg(); d = ImageDraw.Draw(im)
        for i, x in enumerate((180, 470, 760)):
            tank(d, x, 1240 + (i % 2) * 15, 0.55)
        px = -250 + 1500 * p
        plane(d, px, 700, 1.0, t)
        if 0.35 < p: bubble(d, px - 20, 560, "צבא ענק?!", 1.0)
        return im
    if k == 5:
        im = night_bg(t); d = ImageDraw.Draw(im)
        truck_speaker(d, 640, 1240, 1.15, t, waves=True, night=True)
        if int(t * 2) % 2 == 0: bubble(d, 330, 760, "ברררום!", 1.1, col=(255, 230, 120))
        return im
    if k == 6:
        im = day_bg(); d = ImageDraw.Draw(im)
        lift = ease(p * 2.2)
        ty = 1240 - 205 * lift
        tank(d, 340, ty, 0.62)
        for i, x in enumerate((170, 280, 400, 510)):
            soldier(d, x, 1240, 0.85, t + i, arms="up" if lift > 0.2 else "down", face="smile")
        cyclist(d, 820, 1240, 0.8, t * (1 - min(1, p * 3)), shocked=p > 0.2, flip=True)
        if p > 0.45: bubble(d, 520, 640, "האמריקאים חזקים מאוד!", 0.85, col=(255, 240, 170))
        return im
    if k == 7:
        im = day_bg(); d = ImageDraw.Draw(im); cloud(d, 600, 560, 0.8)
        painter(d, 330, 1240, 1.0, t, progress=ease(p * 1.3))
        return im

def main():
    n = 8
    clips = []
    for i in range(1, n + 1):
        with wave.open(f"{D}/vo/{i}.wav") as w:
            sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
        if sr != 44100: a = np.interp(np.linspace(0, len(a), int(len(a) * 44100 / sr), endpoint=False), np.arange(len(a)), a)
        clips.append(a.astype(np.float32))
    durs = [len(c) / 44100 + LEAD + TAIL for c in clips]
    starts = [0.0]
    for i in range(1, n): starts.append(starts[-1] + durs[i - 1] - X)
    total = starts[-1] + durs[-1]
    audio = np.zeros(int(total * 44100) + 44100, np.float32)
    for st, c in zip(starts, clips): o = int((st + LEAD) * 44100); audio[o:o + len(c)] += c
    audio = np.clip(audio[:int(total * 44100)], -1, 1)
    tmpwav = f"{D}/tmp.wav"
    with wave.open(tmpwav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    nfr = int(total * FPS); spf = 44100 / FPS
    rms = np.array([np.sqrt(np.mean(audio[int(i * spf):int((i + 1) * spf)] ** 2)) for i in range(nfr)])
    rms = rms / np.percentile(rms[rms > 0.005], 85); rms = np.where(rms < 0.12, 0, np.clip(rms, 0, 1.2))
    mo = np.zeros(nfr); cur = 0
    for i, x in enumerate(rms): cur += (x - cur) * (0.75 if x > cur else 0.45); mo[i] = cur
    lipsync.LIP_Y, lipsync.MX, lipsync.MW, lipsync.JAW_END, lipsync.X0, lipsync.X1, lipsync.MAX_DROP = 866, 782, 118, 1110, 560, 1010, 26
    prof = np.array(Image.open(f"{ROOT}/character/professor_cartoon.jpg").convert("RGB"))
    PCROP = (300, 40, 1290, 1330); BW, BH = 340, 442; BX, BY = W - 70 - BW, 1260
    bmask = Image.new("L", (BW, BH), 0); ImageDraw.Draw(bmask).rounded_rectangle((0, 0, BW - 1, BH - 1), radius=34, fill=255)
    shadow = Image.new("L", (BW + 40, BH + 40), 0); ImageDraw.Draw(shadow).rounded_rectangle((20, 26, BW + 20, BH + 26), radius=38, fill=150)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    out = f"{D}/../003.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", tmpwav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(nfr):
        t = f / FPS
        def render(k):
            lt = t - starts[k - 1]; im = scene(k, lt, durs[k - 1], t)
            if k in SUBS:
                subtitle(im, SUBS[k], 1480, alpha=ease(lt / 0.3), x0=50, x1=640, size=58)
            m = float(mo[f]) if t >= starts[k - 1] + LEAD else 0.0
            face = Image.fromarray(lipsync.talk(prof, min(1.0, m * 0.9), t)).crop(PCROP).resize((BW, BH), Image.BILINEAR)
            bob = int(math.sin(t * 2) * 4)
            im.paste((5, 10, 25), (BX - 20, BY - 20 + bob), shadow)
            im.paste(face, (BX, BY + bob), bmask)
            ImageDraw.Draw(im).rounded_rectangle((BX - 3, BY - 3 + bob, BX + BW + 2, BY + BH + 2 + bob), radius=36, outline=GOLD, width=7)
            return im
        k = max(i + 1 for i in range(n) if starts[i] <= t)
        frame = render(k)
        if k > 1 and t < starts[k - 1] + X:
            frame = Image.blend(render(k - 1), frame, (t - starts[k - 1]) / X)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait(); os.remove(tmpwav)
    print(f"{total:.1f}s")

if __name__ == "__main__":
    main()
