"""Report sound activity inside the gaps of a Whisper transcript. Usage: gaps.py audio.wav transcript.json"""
import json, sys, wave
import numpy as np

with wave.open(sys.argv[1]) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs = json.load(open(sys.argv[2], encoding="utf-8"))["segments"]

hop = sr // 50  # 20 ms frames
n = len(x) // hop
rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
db = 20 * np.log10(rms)
active = db > -42


def regions(a, b):
    i0, i1 = int(a * 50), int(b * 50)
    out, start = [], None
    for i in range(i0, min(i1, n)):
        if active[i] and start is None:
            start = i
        if not active[i] and start is not None:
            if i - start >= 5:
                out.append((start / 50, i / 50))
            start = None
    if start is not None and i1 - start >= 5:
        out.append((start / 50, i1 / 50))
    return out


bounds = [(0.0, 0.0)] + [(s["start"], s["end"]) for s in segs] + [(len(x) / sr, len(x) / sr)]
for (a0, a1), (b0, b1) in zip(bounds, bounds[1:]):
    if b0 - a1 < 1.0:
        continue
    r = regions(a1 + 0.1, b0 - 0.1)
    tot = sum(e - s for s, e in r)
    print(f"{a1:7.2f}-{b0:7.2f}s  sonido: {tot:5.1f}s  " + ", ".join(f"{s:.1f}-{e:.1f}" for s, e in r))
