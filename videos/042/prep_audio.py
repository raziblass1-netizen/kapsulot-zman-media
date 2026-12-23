"""042: assemble vo/K.wav from trimmed parts (BOG + pitched BOGI), write vo/segs.json, yt3d/durs.json, yt3d/duo_tl.json."""
import os, json, subprocess, numpy as np, wave
HERE = os.path.dirname(os.path.abspath(__file__)); V = f"{HERE}/vo"
TEMPO = 1.12; SR = 24000; GAP = 0.22; DUO_FPS = 8
PLAN = {1: [("BOG", "1")], 2: [("BOG", "2")], 3: [("BOG", "3a"), ("BOGI", "3b")], 4: [("BOG", "4")], 5: [("BOG", "5")], 6: [("BOG", "6")], 7: [("BOG", "7a"), ("BOGI", "7b")], 8: [("BOG", "8")], 9: [("BOG", "9a"), ("BOGI", "9b"), ("BOG", "9c")]}
BOGI = {n for parts in PLAN.values() for who, n in parts if who == "BOGI"}
for parts in PLAN.values():
    for who, n in parts:
        src = f"{V}/parts/{n}.wav"; dst = f"{V}/parts/t_{n}.wav"
        af = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse"
        if n == "1": af += ",atempo=1.1"  # tighter hook
        if who == "BOGI": af += ",asetrate=24000*1.2,aresample=24000,atempo=0.8333"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "24000", "-ac", "1", dst], check=True)
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
segs = {}; durs = {}; full = {"BOG": [], "BOGI": []}; gsegs = []; t0 = 0.0
for k, parts in PLAN.items():
    out = []; segs[k] = []; t = 0.0
    for i, (who, n) in enumerate(parts):
        if i: out.append(np.zeros(int(GAP * SR), np.float32)); t += GAP
        a = load(f"{V}/parts/t_{n}.wav"); segs[k].append([who, t, t + len(a) / SR]); out.append(a); t += len(a) / SR
    y = np.concatenate(out)
    with wave.open(f"{V}/{k}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    lead = 0.0 if k == 1 else 0.15
    durs[k] = round(lead + len(y) / SR / TEMPO + 0.4, 2)
    for who, a, b in segs[k]:
        gsegs.append([who, t0 + lead + a / TEMPO, t0 + lead + b / TEMPO])
        seg = y[int(a * SR):int(b * SR)]
        full[who].append((t0 + lead + a / TEMPO, seg))
    t0 += durs[k]
T = round(t0, 2); n = int(T * DUO_FPS) + 2
env = {}
for who in ("BOG", "BOGI"):
    e = np.zeros(n)
    for st, seg in full[who]:
        hop = SR * TEMPO / DUO_FPS
        for j in range(int(len(seg) / hop)):
            r = np.sqrt(np.mean(seg[int(j * hop):int((j + 1) * hop)] ** 2))
            fi = int(st * DUO_FPS) + j
            if fi < n: e[fi] = r
    mx = np.percentile(e[e > 0], 95) if (e > 0).any() else 1
    env[who] = [float(min(0.75, v / mx * 0.7)) for v in e]
json.dump(segs, open(f"{V}/segs.json", "w"))
json.dump(durs, open(f"{HERE}/yt3d/durs.json", "w"))
json.dump({"T": T, "segs": gsegs, "env": env, "preview": [1, 20, 40]}, open(f"{HERE}/yt3d/duo_tl.json", "w"))
print(durs, T)
