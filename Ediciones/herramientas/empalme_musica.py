"""Find the least audible splice between two parts of a song (for trailers that jump inside the music).

Usage: python empalme_musica.py <song> <a0> <a1> <b0> <b1> [--fijo D]
Searches out-point a in [a0,a1] and in-point b in [b0,b1] (10 ms grid) where the audio around a and around b match
(log-spectrum 1 s before and 1 s after, so the beat phase, harmony and level line up), and prints the best pairs.
--fijo D: only pairs with b - a = D (+-0.02), when the jump time and the next anchor are both fixed.
"""
import shutil, subprocess, sys
import numpy as np

FF = shutil.which("ffmpeg")
SR, HOP, N, BANDS, W = 22050, 220, 2048, 48, 100  # 10 ms frames, 1 s windows
song = sys.argv[1]
a0, a1, b0, b1 = map(float, sys.argv[2:6])
fijo = float(sys.argv[sys.argv.index("--fijo") + 1]) if "--fijo" in sys.argv else None
raw = subprocess.run([FF, "-v", "error", "-i", song, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)


def feats(t0, t1):  # log band energies, frames from t0 to t1
    i0, i1 = int(t0 * SR / HOP), int(t1 * SR / HOP)
    win = np.hanning(N).astype(np.float32)
    edges = np.geomspace(40, 11000, BANDS + 1) * N / SR
    out = np.empty((i1 - i0, BANDS), np.float32)
    for k, i in enumerate(range(i0, i1)):
        s = x[i * HOP:i * HOP + N]
        if len(s) < N:
            s = np.pad(s, (0, N - len(s)))
        sp = np.abs(np.fft.rfft(s * win)) ** 2
        out[k] = [np.log10(sp[int(edges[j]):max(int(edges[j]) + 1, int(edges[j + 1]))].sum() + 1e-9) for j in range(BANDS)]
    return out


FA = feats(a0 - 1.0, a1 + 1.0)
FB = feats(b0 - 1.0, b1 + 1.0)
na, nb = int((a1 - a0) * 100), int((b1 - b0) * 100)
res = []
for i in range(na):
    wa = FA[i:i + 2 * W]
    for j in range(nb):
        a, b = a0 + i / 100, b0 + j / 100
        if fijo is not None and abs((b - a) - fijo) > 0.02:
            continue
        wb = FB[j:j + 2 * W]
        res.append((float(np.mean((wa - wb) ** 2)), a, b))
res.sort()
seen = []
for d, a, b in res:
    if all(abs(a - sa) > 0.15 for _, sa, _ in seen):
        seen.append((d, a, b))
    if len(seen) == 8:
        break
for d, a, b in seen:
    print(f"salir en {a:.2f} -> entrar en {b:.2f}  (b-a={b - a:.2f})  distancia {d:.3f}")
