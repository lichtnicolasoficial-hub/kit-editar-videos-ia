"""Find sound in an edit that is not one of its words: leftovers of a cut take, "eh", breaths, someone off camera.

Usage: python revisar_corte.py <workdir> [min_s]
Needs <workdir>/_kept.wav (cut voice, written by plan_edit.py) and palabras.json (words heard in the cut, written by
verify_cut.py). Prints every stretch of sound >= min_s (default 0.15 s) that no heard word covers, with the words
around it, so each one can be transcribed alone (transcribir_tramo.py on _kept.wav) and cut if it doesn't belong.
"""
import json, os, sys, wave
import numpy as np

W = sys.argv[1]
MIN = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
with wave.open(os.path.join(W, "_kept.wav")) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = sr // 100
n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
thr = max(np.percentile(db, 95) - 28, -50)
words = json.load(open(os.path.join(W, "palabras.json"), encoding="utf-8"))["words"]
covered = np.zeros(n, bool)
for wd in words:
    covered[max(0, int((wd["s"] - 0.10) * 100)): int((wd["e"] + 0.15) * 100)] = True
loose = (db > thr) & ~covered
out, i = [], 0
while i < n:
    if loose[i]:
        j = i
        while j < n and (loose[j] or (j + 5 < n and loose[j:j + 5].any())):
            j += 1
        if (j - i) / 100 >= MIN:
            out.append((i / 100, j / 100, float(db[i:j].max())))
        i = j
    else:
        i += 1
for a, b, pk in out:
    before = " ".join(w["w"] for w in words if a - 2.0 <= w["e"] <= a + 0.05)
    after = " ".join(w["w"] for w in words if b - 0.05 <= w["s"] <= b + 2.0)
    print(f"{a:6.2f}-{b:6.2f}s ({b - a:.2f}s, pico {pk:.0f} dB)  ...{before[-40:]} [ ?? ] {after[:40]}...")
print(f"{len(out)} tramos de sonido sin palabra (umbral {thr:.0f} dB)")
