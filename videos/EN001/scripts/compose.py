"""Compose the final 1080x1920 English Short from rendered shots.
Steps: per shot ffmpeg (20->30 fps motion interpolation + lanczos upscale) -> PIL overlays -> ffmpeg mux with narration."""
import os, sys, json, subprocess, math, random, glob, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/claude/en001"; FR = f"{ROOT}/frames"; UP = f"{ROOT}/up"; OUTF = f"{ROOT}/out"
FB = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"
W, H, FPS = 1080, 1920, 20
GOLD = (255, 196, 40); NAVY = (14, 20, 44); RED = (215, 35, 35); WHITE = (255, 255, 255)
DUR = {int(k): v for k, v in json.load(open(f"{ROOT}/scripts/durs.json")).items()}
LEAD = {k: (0.0 if k == 1 else 0.15) for k in DUR}
TEMPO = 1.12
TEXT = {
    1: "He won the Olympic marathon. In a car.",
    2: "St. Louis, 1904. Scorching heat, dusty roads, and just one water stop.",
    3: "Nine miles in, American runner Fred Lorz gets cramps. So he climbs into a car.",
    4: "He rides for eleven miles. Then the car breaks down, so he jogs to the finish.",
    5: "First place! The crowd goes wild. He even poses with the President's daughter. Then the truth comes out.",
    6: "But the craziest part? The real winner, Thomas Hicks. His team kept feeding him rat poison.",
    7: "Strychnine, egg whites and brandy. Back then, that was legal. He was nearly carried across the line.",
    8: "And fourth place? A Cuban mailman in cut-off pants, who ate rotten apples and took a nap mid-race.",
    9: "Only fourteen of thirty-two runners finished. Send this to the friend who always takes shortcuts.",
}
# (start, end, kind, text)  kind: big = gold number top, tag = gold pill, red = red pill
OVER = {
    1: [(0.0, 9, "tag", "OLYMPIC MARATHON WINNER"), (0.85, 9, "big", "IN A CAR?!")],
    2: [(0.1, 9, "big", "1904"), (0.6, 9, "tag", "ST. LOUIS, USA"), (2.6, 9, "red", "HEAT · DUST · 1 WATER STOP")],
    3: [(0.1, 9, "big", "MILE 9"), (0.5, 9, "tag", "FRED LORZ GETS CRAMPS"), (3.6, 9, "red", "...SO HE GETS IN A CAR")],
    4: [(0.1, 9, "big", "11 MILES"), (0.5, 9, "tag", "BY CAR"), (3.2, 9, "red", "THEN THE CAR BREAKS DOWN")],
    5: [(0.1, 9, "big", "1ST PLACE?"), (0.6, 4.6, "tag", "THE CROWD GOES WILD"), (4.8, 9, "red", "CHEATER! BANNED")],
    6: [(0.1, 9, "big", "THE REAL WINNER"), (0.6, 9, "tag", "THOMAS HICKS, USA"), (3.4, 9, "red", "RAT POISON?!")],
    7: [(0.1, 9, "big", "3:28:53"), (0.6, 9, "tag", "SLOWEST OLYMPIC MARATHON WIN"), (2.2, 9, "red", "LEGAL IN 1904")],
    8: [(0.1, 9, "big", "4TH PLACE"), (0.6, 9, "tag", "FÉLIX CARVAJAL, CUBA"), (3.2, 9, "red", "ROTTEN APPLES + A NAP")],
    9: [(0.1, 9, "big", "14 / 32"), (0.6, 9, "tag", "FINISHED THE RACE"), (3.0, 9, "red", "SEND TO YOUR SHORTCUT FRIEND")],
}
FONTS = {}
def F(n):
    if n not in FONTS: FONTS[n] = ImageFont.truetype(FB, n)
    return FONTS[n]


def vo_len(k):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{ROOT}/vo/{k}.wav"], capture_output=True, text=True).stdout
    return float(out) / TEMPO


def chunks(text, n=4):
    import re
    parts = [p.strip() for p in re.split(r"(?<=[.?!,])\s+", text) if p.strip()]
    out = []
    for p in parts:
        w = p.split()
        if len(w) <= n + 1: out.append(p)
        else:
            h = (len(w) + 1) // 2; out.append(" ".join(w[:h])); out.append(" ".join(w[h:]))
    # glue tiny leftovers
    res = []
    for c in out:
        if res and len(c.split()) == 1 and len(res[-1].split()) <= 3: res[-1] += " " + c
        else: res.append(c)
    return res


def sub_at(k, lt):
    L = vo_len(k) if k not in SUBCACHE else SUBCACHE[k][0]
    if k not in SUBCACHE:
        cs = chunks(TEXT[k]); tot = sum(len(c) + 6 for c in cs); acc = 0; spans = []
        for c in cs:
            a = LEAD[k] + L * acc / tot; acc += len(c) + 6; spans.append((a, LEAD[k] + L * acc / tot, c))
        SUBCACHE[k] = (L, spans)
    for a, b, c in SUBCACHE[k][1]:
        if a <= lt < b + 0.12: return c, lt - a
    return None, 0
SUBCACHE = {}


def pop(age, dur=0.22):
    x = min(1.0, max(0.0, age / dur))
    return 1 + 0.35 * (1 - x) ** 2 * (1 if x < 1 else 0) - 0.0, x


def draw_big(img, txt, age, y=235):
    sz = 160
    while F(sz).getlength(txt) > 960: sz -= 6
    s, x = pop(age, 0.25)
    layer = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((W // 2, 200), txt, font=F(sz), fill=GOLD, anchor="mm", stroke_width=11, stroke_fill=NAVY)
    if s != 1:
        layer = layer.resize((int(W * s), int(400 * s)), Image.LANCZOS)
    a = int(255 * min(1, age / 0.08))
    if a < 255:
        al = layer.split()[3].point(lambda v: v * a // 255); layer.putalpha(al)
    img.alpha_composite(layer, (int(W / 2 - layer.width / 2), int(y - layer.height / 2)))


def draw_tag(img, txt, age, y, fill, tcol):
    sz = 58 if len(txt) < 22 else 50
    d0 = ImageDraw.Draw(img); w = d0.textlength(txt, font=F(sz))
    s, _ = pop(age, 0.2); s = 1 + (s - 1) * 0.6
    layer = Image.new("RGBA", (int(w + 120), int(sz * 2.1)), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((8, 8, layer.width - 8, layer.height - 8), radius=int(sz * 0.7), fill=fill + (245,), outline=NAVY, width=5)
    d.text((layer.width / 2, layer.height / 2 + 2), txt, font=F(sz), fill=tcol, anchor="mm")
    if s != 1: layer = layer.resize((int(layer.width * s), int(layer.height * s)), Image.LANCZOS)
    img.alpha_composite(layer, (int(W / 2 - layer.width / 2), int(y - layer.height / 2)))


def draw_sub(img, txt, age):
    sz = 64; d = ImageDraw.Draw(img); txt = txt.upper()
    lines = [txt]
    if d.textlength(txt, font=F(sz)) > 920:
        w = txt.split(); best = None
        for i in range(1, len(w)):
            a, b = " ".join(w[:i]), " ".join(w[i:]); m = max(d.textlength(a, font=F(sz)), d.textlength(b, font=F(sz)))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
    y0 = 1400 - int(10 * max(0, 1 - age / 0.12)) - (len(lines) - 1) * 40
    for i, ln in enumerate(lines):
        d.text((W / 2, y0 + i * 80), ln, font=F(sz), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=(8, 8, 12))


VIG = None; GRAIN = None
def finish(base):
    global VIG, GRAIN
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        VIG = np.clip(1 - 0.32 * np.clip(r - 0.55, 0, 1) ** 1.4, 0, 1)[..., None].astype(np.float32)
        GRAIN = [np.random.RandomState(i).normal(0, 4.0, (H, W, 1)).astype(np.float32) for i in range(6)]
    a = np.asarray(base, dtype=np.float32)
    a = a * VIG
    a = (a - 118) * 1.07 + 118
    # warm filmic touch: lift blacks slightly, warm mids
    a = a * np.array([1.03, 1.0, 0.95], np.float32) + np.array([4, 3, 2], np.float32)
    return a


def frame(k, fi, n):
    lt = fi / FPS
    p = f"{UP}/s{k}/{fi + 1:05d}.jpg"
    if not os.path.exists(p):
        ps = sorted(glob.glob(f"{UP}/s{k}/*.jpg")); p = ps[min(fi, len(ps) - 1)]
    im = Image.open(p).convert("RGB")
    if k == 1:  # slam zoom in on the hook
        z = 1.0 + 0.12 * max(0, 1 - lt / 0.5) ** 2 + 0.03 * lt / DUR[1]
        im = im.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))
    a = finish(im)
    a += GRAIN[fi % 6]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    # top gradient for text legibility
    if TOPG is not None: img.alpha_composite(TOPG)
    ys = {"tag": 420, "red": 420}
    red0 = min([o[0] for o in OVER[k] if o[2] == "red"] or [99])
    for (a0, a1, kind, txt) in OVER[k]:
        if kind == "tag": a1 = min(a1, red0)
        if a0 <= lt < a1:
            if kind == "big": draw_big(img, txt, lt - a0)
            elif kind == "tag": draw_tag(img, txt, lt - a0, ys["tag"], GOLD, NAVY)
            else: draw_tag(img, txt, lt - a0, ys["red"], RED, WHITE)
    if k == 8 and lt > 0.62 * DUR[8] + 0.4:  # Zzz
        d = ImageDraw.Draw(img); tt = lt - 0.62 * DUR[8] - 0.4
        for j in range(3):
            ph = (tt * 0.6 + j / 3) % 1
            d.text((800 + 90 * ph + j * 10, 1300 - 280 * ph), "Z", font=F(int(60 + 50 * ph)), fill=(255, 255, 255, int(255 * (1 - ph))), anchor="mm", stroke_width=6, stroke_fill=NAVY)
    s, age = sub_at(k, lt)
    if s: draw_sub(img, s, age)
    # dip to white flash on cut
    if fi < 2 and k > 1:
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 250, 240, 255)), 0.35 if fi == 0 else 0.15)
    return img.convert("RGB")


TOPG = None
def make_topg():
    g = Image.new("L", (1, H));
    for y in range(H): g.putpixel((0, y), int(150 * max(0, 1 - y / 760) ** 1.6))
    g = g.resize((W, H)); t = Image.new("RGBA", (W, H), (8, 10, 22, 0)); t.putalpha(g); return t


def upscale(k):
    od = f"{UP}/s{k}"; shutil.rmtree(od, ignore_errors=True); os.makedirs(od)
    n = int(round(DUR[k] * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "20", "-i", f"{FR}/s{k}/%04d.jpg",
           "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5",
           "-frames:v", str(n), "-q:v", "2", f"{od}/%05d.jpg"]
    subprocess.run(cmd, check=True)


def audio():
    import wave
    sr = 48000; segs = []
    for k in sorted(DUR):
        tmp = f"{OUTF}/t{k}.raw"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{ROOT}/vo/{k}.wav", "-af", f"atempo={TEMPO}", "-ar", str(sr), "-ac", "1", "-f", "s16le", tmp], check=True)
        v = np.frombuffer(open(tmp, "rb").read(), np.int16).astype(np.float32) / 32768
        n = int(round(DUR[k] * sr)); seg = np.zeros(n, np.float32); st = int(LEAD[k] * sr)
        m = min(len(v), n - st); seg[st:st + m] = v[:m]; segs.append(seg)
    vo = np.concatenate(segs)
    rms = np.sqrt(np.mean(vo[np.abs(vo) > 0.01] ** 2)); vo *= 0.16 / rms
    pk = np.abs(vo).max()
    if pk > 0.95: vo = np.tanh(vo / 0.95) * 0.95
    fx = np.zeros_like(vo); rng = np.random.RandomState(1); t0 = 0
    for k in sorted(DUR):
        if k > 1:
            L = int(0.45 * sr); nz = rng.normal(0, 1, L); env = np.sin(np.linspace(0, math.pi, L)) ** 2
            y = np.zeros(L); c = np.linspace(0.02, 0.35, L); acc = 0.0
            for i in range(L): acc += c[i] * (nz[i] - acc); y[i] = acc
            st = int((t0 - 0.25) * sr); fx[st:st + L] += 0.12 * y * env / (np.abs(y).max() + 1e-6)
        t0 += DUR[k]
    mix = np.clip(vo + fx, -1, 1)
    st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(f"{OUTF}/mix.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())


def video(name="EN001.mp4", only=None):
    global TOPG
    TOPG = make_topg()
    total = sum(DUR.values())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"{OUTF}/mix.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"{OUTF}/{name}"], stdin=subprocess.PIPE)
    for k in sorted(DUR):
        if only and k not in only: continue
        n = int(round(DUR[k] * FPS))
        for fi in range(n):
            p.stdin.write(frame(k, fi, n).tobytes())
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    os.makedirs(OUTF, exist_ok=True)
    what = sys.argv[1]
    if what == "up":
        for k in map(int, sys.argv[2:]): upscale(k)
    elif what == "audio": audio()
    elif what == "video": video()
    elif what == "still":  # still k lt -> png
        TOPG = make_topg(); k = int(sys.argv[2]); fi = int(float(sys.argv[3]) * FPS)
        frame(k, fi, 0).save(f"{OUTF}/still_{k}_{sys.argv[3]}.jpg", quality=90)
