"""Stadium sound for the Reels. Every sound is synthesised here (numpy) - no samples, no licences.
mix(narr, cues) -> stereo mix, stems;  master(mix, wav) -> two-pass gain + limiter to -14 LUFS, true peak <= -1.5 dBTP.
cues: list of (seconds, kind, gain_db), kind in KICK / WHISTLE / ROAR / GROAN."""
import re, subprocess
import numpy as np
SR = 44100
db = lambda x: 10 ** (x / 20)
rms_db = lambda x: 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)

def _filt(x, pts):
    """Zero-phase EQ by FFT; pts = [(Hz, dB), ...] interpolated on log frequency."""
    f = np.fft.rfftfreq(len(x), 1 / SR); fx, g = zip(*pts)
    return np.fft.irfft(np.fft.rfft(x) * db(np.interp(np.log(f + 1), np.log(np.array(fx) + 1), g)), len(x))

def _slow(n, r, hz):
    """Smooth random curve, roughly -1..1, changing about hz times a second."""
    m = max(4, int(n / SR * hz) + 3)
    return np.interp(np.linspace(0, m - 1, n), np.arange(m), r.uniform(-1, 1, m))

NOISE = [(0, -60), (120, -30), (300, -4), (700, 0), (1500, -5), (3500, -14), (8000, -28), (16000, -50)]
AH = [(0, -50), (150, -14), (450, -2), (750, 0), (1150, -2), (1900, -14), (2600, -10), (3600, -20), (8000, -45)]

def _voices(n, r, count, pitch, wobble=0.06, syll=3.0):
    """Many detuned singing/shouting voices; pitch(t01, base) lets a roar glide."""
    out = np.zeros(n); u = np.linspace(0, 1, n)
    for _ in range(count):
        f0 = pitch(u, r.uniform(120, 330)) * (1 + wobble * _slow(n, r, 4))
        saw = 2 * ((np.cumsum(f0) / SR + r.random()) % 1) - 1
        out += saw * np.clip(0.55 + 0.6 * _slow(n, r, syll), 0, 1)
    return _filt(out / np.sqrt(count), AH)

def _norm(x): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)

def crowd(n, seed=1, voices=22):
    """Stereo bed, RMS 1. Its end is blended into its start so the Reel loops without a jump."""
    r = np.random.default_rng(seed); f = SR; m = n + f; ch = []
    mid = _norm(_filt(r.standard_normal(m), NOISE)) + 0.8 * _norm(_voices(m, r, voices, lambda u, b: b))
    for _ in range(2):
        x = (mid + 0.6 * _norm(_filt(r.standard_normal(m), NOISE))) * (1 + 0.22 * _slow(m, r, 0.6))
        w = np.linspace(0, np.pi / 2, f); y = x[:n].copy()
        y[:f] = y[:f] * np.sin(w) + x[n:n + f] * np.cos(w); ch.append(_norm(y))
    return np.stack(ch, 1)

def roar(sec=3.6, seed=2):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR
    env = np.minimum(1, t / 0.10) * np.exp(-np.maximum(0, t - 1.3) / 0.9) * np.minimum(1, (sec - t) / 0.3)
    v = _norm(_voices(n, r, 40, lambda u, b: b * (1.15 + 0.35 * np.minimum(1, u * 6) - 0.15 * u), 0.05, 2))
    side = [_norm(_filt(r.standard_normal(n), [(a, g + (4 if a > 1000 else 0)) for a, g in NOISE])) for _ in range(2)]
    return np.stack([(v + 0.8 * s) * env / 1.3 for s in side], 1)

def groan(sec=1.6, seed=3):
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR
    v = _norm(_voices(n, r, 28, lambda u, b: b * (1.0 - 0.35 * u), 0.03, 1))
    env = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.35) / 0.4) * np.minimum(1, (sec - t) / 0.2)
    return np.repeat((v * env)[:, None], 2, 1)

def whistle(sec=0.34, seed=4):
    """Pea whistle: two close tones + ~28 Hz trill + breath noise."""
    n = int(sec * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR
    trill = np.sin(2 * np.pi * 28 * t); ph = 2 * np.pi * np.cumsum(2750 + 90 * trill) / SR
    x = np.sin(ph) + 0.55 * np.sin(ph * 1.075) + 0.15 * np.sin(2 * ph)
    x = x * (0.72 + 0.28 * trill) + 0.25 * _norm(_filt(r.standard_normal(n), [(0, -60), (1500, -30), (2800, 0), (5000, -10), (12000, -40)]))
    return np.repeat((x * np.minimum(1, t / 0.012) * np.minimum(1, (sec - t) / 0.05))[:, None], 2, 1) * 0.7

def kick(seed=5):
    """Ball strike: falling 190->75 Hz body (heard on phones through its 2nd harmonic) + leather slap."""
    n = int(0.22 * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(75 + 115 * np.exp(-t / 0.03)) / SR
    body = np.tanh(2.2 * np.sin(ph) + 0.7 * np.sin(2 * ph)) * np.exp(-t / 0.05)
    slap = _norm(_filt(r.standard_normal(n), [(0, -60), (400, -8), (1400, 0), (3500, -6), (9000, -30)])) * np.exp(-t / 0.009)
    return np.repeat(((body + 0.8 * slap) * np.minimum(1, t / 0.001) * np.minimum(1, (0.22 - t) / 0.02))[:, None], 2, 1)

KINDS = {"KICK": kick, "WHISTLE": whistle, "ROAR": roar, "GROAN": groan}

def speech_env(narr, attack=0.03, release=0.22, hold=0.12):
    """0..1 'someone is talking', computed on 10 ms blocks, opened 40 ms early."""
    b = SR // 100; m = len(narr) // b + 1
    p = np.pad(narr, (0, m * b - len(narr))).reshape(m, b); lv = np.sqrt((p ** 2).mean(1))
    on = lv > np.percentile(lv[lv > 0.003], 70) * db(-20); h = int(hold * 100)
    on = np.array([on[max(0, i - h):i + 5].any() for i in range(m)], float)
    y = np.zeros(m); c = 0.0
    for i, v in enumerate(on): c += (v - c) * (1 - np.exp(-0.01 / (attack if v > c else release))); y[i] = c
    return np.interp(np.arange(len(narr)) / b, np.arange(m), y)

def mix(narr, cues=(), bed_db=-15, bed_duck=7, fx_duck=15, seed=1):
    """bed_db / cue gain are relative to the narration's speech level; *_duck = dB removed while he speaks."""
    n = len(narr); quiet = not np.any(np.abs(narr) > 0.003)          # no narration: crowd and effects only
    e = np.zeros(n) if quiet else speech_env(narr); ref = 0.1 if quiet else np.sqrt(np.mean(narr[e > 0.9] ** 2))
    bed = crowd(n, seed) * ref * db(bed_db) * db(-bed_duck * e)[:, None]; fx = np.zeros((n, 2))
    for i, (t, kind, g) in enumerate(cues):
        s = KINDS[kind]() if kind in ("KICK", "WHISTLE") else KINDS[kind](seed=10 + i)
        o = int(t * SR); s = s[:max(0, n - o)]
        duck = 0 if kind == "KICK" else fx_duck   # a kick is 0.2 s: ducking would only smear it
        fx[o:o + len(s)] += s * ref * db(g) * db(-duck * e[o:o + len(s)])[:, None]
    voice = np.repeat(narr[:, None], 2, 1)
    return voice + bed + fx, dict(voice=voice, bed=bed, fx=fx, env=e)

def _ff(args, data=None):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], input=data, capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode()[-600:])
    return p
RAW = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]

def load_mono(path): return np.frombuffer(_ff(["-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]).stdout, np.float32).reshape(-1, 2).mean(1).astype(float)

def measure(path_or_array):
    a = path_or_array; src = (["-i", a], None) if isinstance(a, str) else (RAW, a.astype(np.float32).tobytes())
    s = _ff([*src[0], "-vn", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], src[1]).stderr.decode()
    g = lambda k: float(re.findall(k + r":\s+(-?[\d.]+)", s)[-1])
    return dict(I=g("I"), LRA=g("LRA"), TP=g("Peak"))

def master(x, wav, target=-14.0, ceiling=-2.5):
    """Pass 1 measures; pass 2 applies gain + a 4x-oversampled limiter, then corrects what the limiter took.
    ceiling is below -1.5 because AAC encoding raises peaks again."""
    gain = target - measure(x)["I"]; data = x.astype(np.float32).tobytes()
    for _ in range(4):
        _ff([*RAW, "-af", f"volume={gain}dB,aresample={SR * 4},alimiter=limit={db(ceiling)}:attack=3:release=60:level=0:latency=1,aresample={SR}",
             "-c:a", "pcm_s16le", wav], data)
        m = measure(wav)
        if abs(target - m["I"]) < 0.05: break
        gain += target - m["I"]
    return dict(gain=round(gain, 2), **m)

def remux(video, wav, out):
    _ff(["-i", video, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
