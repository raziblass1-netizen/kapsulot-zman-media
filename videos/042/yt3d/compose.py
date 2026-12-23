"""Compose the final 1080x1920 Hebrew Reel 042 (Moe Berg, the baseball catcher sent to Zurich, 1944) from rendered 3D shots.
Steps: per shot ffmpeg (12->24 fps motion interpolation + lanczos upscale) -> PIL overlays -> ffmpeg mux with narration."""
import os, sys, json, subprocess, math, random, glob, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/claude/he042"; FR = f"{ROOT}/frames"; UP = f"{ROOT}/up"; OUTF = f"{ROOT}/out"
REPO = "/home/claude/kapsulot-zman-media/videos/042"
FB = "/home/claude/kapsulot-zman-media/tools/fonts/LiberationSans-Bold.ttf"
W, H, FPS, RFPS = 1080, 1920, 24, 8
GOLD = (255, 196, 40); NAVY = (14, 20, 44); RED = (215, 35, 35); WHITE = (255, 255, 255)
DUR = {int(k): v for k, v in json.load(open(f"{REPO}/yt3d/durs.json")).items()}
LEAD = {k: (0.0 if k == 1 else 0.15) for k in DUR}
TEMPO = 1.12
TEXT = {
    1: "שחקן בייסבול נשלח לעצור את הפצצה של היטלר!",
    2: "קוראים לו מו ברג. הוא היה תופס בבוסטון רד סוקס, ולמד בפרינסטון.",
    3: "הוא ידע המון שפות. אבל במגרש? קצת פחות. אמרו עליו: מדבר שבע שפות, ולא מכה באף אחת!",
    4: "בשנת 1934, הוא טס ליפן עם בייב רות'. ושם הוא התגנב לגג של בית חולים בטוקיו, וצילם את כל העיר.",
    5: "במלחמת העולם השנייה, מו נהיה מרגל אמריקאי.",
    6: "ציריך, שווייץ. מו יושב בהרצאה של ורנר הייזנברג, המדען הכי חשוב של גרמניה הנאצית.",
    7: "הפקודה שלו: אם הגרמנים קרובים לפצצה, לעצור את הייזנברג בכל מחיר. בלי לחץ, נכון?",
    8: "מו הקשיב, והחליט: הם רחוקים מהפצצה. והוא פשוט הלך הביתה. אבל הכי מטורף זה מה שקרה אחר כך...",
    9: "הנשיא טרומן רצה לתת לו מדליה. ומו סירב! ולפי הסיפור, המילים האחרונות שלו היו: איך המטס שיחקו היום? הייתם מסרבים למדליה? כן או לא?",
}
PUNCH = {1: 1.15, 3: 4.4, 7: 5.26, 8: 6.0, 9: 4.43}
OVER = {
    1: [(0.0, 99, "big", "מו ברג"), (0.0, 99, "tag", "שחקן בייסבול יהודי"), (1.15, 99, "red", "נגד הפצצה של היטלר?!")],
    2: [(0.1, 99, "big", "בוסטון רד סוקס"), (0.6, 99, "tag", "תופס · בוגר פרינסטון")],
    3: [(0.1, 99, "big", "7 שפות"), (0.6, 99, "tag", "גאון בשפות"), (4.4, 99, "red", "ולא מכה באף אחת!")],
    4: [(0.1, 99, "big", "1934"), (0.6, 99, "tag", "יפן · עם בייב רות'"), (4.7, 99, "red", "מצלם את טוקיו מהגג")],
    5: [(0.1, 99, "big", "מרגל"), (0.6, 99, "tag", "מלחמת העולם השנייה")],
    6: [(0.1, 99, "big", "ציריך, 1944"), (0.6, 99, "tag", "ההרצאה של הייזנברג")],
    7: [(0.1, 99, "big", "הפקודה"), (0.6, 99, "tag", "אם הגרמנים קרובים לפצצה..."), (5.26, 99, "red", "בלי לחץ, נכון?")],
    8: [(0.1, 99, "big", "רחוקים מהפצצה"), (0.6, 99, "tag", "והלך הביתה"), (6.0, 99, "red", "אבל אז...")],
    9: [(0.1, 99, "big", "מדליה?"), (0.6, 99, "tag", "הנשיא טרומן"), (2.6, 99, "red", "מו סירב!"), (9.6, 99, "tag2", "הייתם מסרבים? כן או לא")],
}
DUO = "/home/claude/he042/duo"; DUO_FPS = 8
def ease_c(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3


FONTS = {}
def F(n):
    if n not in FONTS: FONTS[n] = ImageFont.truetype(FB, n)
    return FONTS[n]


def vo_len(k):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{REPO}/vo/{k}.wav"], capture_output=True, text=True).stdout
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
    while F(sz).getlength(txt, direction="rtl") > 960: sz -= 6
    s, x = pop(age, 0.25)
    layer = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((W // 2, 200), txt, font=F(sz), fill=GOLD, anchor="mm", stroke_width=11, stroke_fill=NAVY, direction="rtl")
    if s != 1:
        layer = layer.resize((int(W * s), int(400 * s)), Image.LANCZOS)
    a = int(255 * min(1, age / 0.08))
    if a < 255:
        al = layer.split()[3].point(lambda v: v * a // 255); layer.putalpha(al)
    img.alpha_composite(layer, (int(W / 2 - layer.width / 2), int(y - layer.height / 2)))


def draw_tag(img, txt, age, y, fill, tcol):
    sz = 58 if len(txt) < 22 else 50
    d0 = ImageDraw.Draw(img); w = d0.textlength(txt, font=F(sz), direction="rtl")
    s, _ = pop(age, 0.2); s = 1 + (s - 1) * 0.6
    layer = Image.new("RGBA", (int(w + 120), int(sz * 2.1)), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((8, 8, layer.width - 8, layer.height - 8), radius=int(sz * 0.7), fill=fill + (245,), outline=NAVY, width=5)
    d.text((layer.width / 2, layer.height / 2 + 2), txt, font=F(sz), fill=tcol, anchor="mm", direction="rtl")
    if s != 1: layer = layer.resize((int(layer.width * s), int(layer.height * s)), Image.LANCZOS)
    img.alpha_composite(layer, (int(W / 2 - layer.width / 2), int(y - layer.height / 2)))


def draw_sub(img, txt, age):
    sz = 66; d = ImageDraw.Draw(img)
    lines = [txt]
    if d.textlength(txt, font=F(sz), direction="rtl") > 920:
        w = txt.split(); best = None
        for i in range(1, len(w)):
            a, b = " ".join(w[:i]), " ".join(w[i:]); m = max(d.textlength(a, font=F(sz), direction="rtl"), d.textlength(b, font=F(sz), direction="rtl"))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
    y0 = 1320 - int(10 * max(0, 1 - age / 0.12)) - (len(lines) - 1) * 40
    for i, ln in enumerate(lines):
        d.text((W / 2, y0 + i * 80), ln, font=F(sz), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=(8, 8, 12), direction="rtl")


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
    PT = PUNCH.get(k) if k != 1 else None
    if PT is not None and PT <= lt < PT + 0.7:  # punch zoom on the twist
        z = 1.0 + 0.14 * (1 - (lt - PT) / 0.7) ** 2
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
            elif kind == "count":
                v = int(50_000_000 * ease_c(min(1, (lt - a0) / 1.0)))
                draw_big(img, f"{v:,}", 0.3 if lt - a0 > 0.05 else lt - a0)
            elif kind == "tag": draw_tag(img, txt, lt - a0, ys["tag"], GOLD, NAVY)
            elif kind == "tag2": draw_tag(img, txt.replace(" 👇", ""), lt - a0, ys["red"] + 130, GOLD, NAVY)
            else: draw_tag(img, txt, lt - a0, ys["red"], RED, WHITE)
    if DUO:
        gt = sum(DUR[kk] for kk in DUR if kk < k) + lt
        dp = f"{DUO}/{int(gt * DUO_FPS) + 1:05d}.png"
        if os.path.exists(dp):
            ov = Image.open(dp).convert("RGBA").resize((520, 450), Image.LANCZOS)
            img.alpha_composite(ov, (W - 510, H - 450))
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
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(RFPS), "-i", f"{FR}/s{k}/%04d.jpg",
           "-vf", f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5",
           "-frames:v", str(n), "-q:v", "2", f"{od}/%05d.jpg"]
    subprocess.run(cmd, check=True)


def audio():
    import wave
    sr = 48000; segs = []
    for k in sorted(DUR):
        tmp = f"{OUTF}/t{k}.raw"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{REPO}/vo/{k}.wav", "-af", f"atempo={TEMPO}", "-ar", str(sr), "-ac", "1", "-f", "s16le", tmp], check=True)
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


def video(name="042.mp4", only=None):
    global TOPG
    TOPG = make_topg()
    total = sum(DUR.values())
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"{OUTF}/mix.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-profile:v", "high",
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
