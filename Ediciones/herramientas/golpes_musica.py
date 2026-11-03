"""Candidate "golpes" of a song for musica_modo "golpe": a big hit that comes right after a break (a short
silence or a sharp dip), the moment that should land on the CTA keyword.

Usage: python golpes_musica.py <song> [<song> ...]
For each song prints its duration, where the music really ends, and the hits after a break, strongest first:
time of the hit onset (10 ms precision), how deep the break before it was, and how loud the hit is.
"""
import os, shutil, subprocess, sys
import numpy as np

FF = shutil.which("ffmpeg")
SR, HOP = 16000, 160  # 10 ms frames


def load(path):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


for path in sys.argv[1:]:
    x = load(path)
    n = len(x) // HOP
    db = 20 * np.log10(np.sqrt((x[: n * HOP].reshape(n, HOP) ** 2).mean(axis=1)) + 1e-9)
    loud = np.convolve(db, np.ones(5) / 5, mode="same")  # 50 ms
    ref = np.percentile(db, 90)
    active = np.where(db > ref - 30)[0]
    end = (active[-1] + 1) / 100 if len(active) else n / 100
    hits = []
    for i in range(150, n - 30):
        before = loud[max(0, i - 40): i - 3]  # 0.4 s before the onset
        after = loud[i: i + 30]                # 0.3 s after it
        if len(before) < 10:
            continue
        dip = np.median(loud[max(0, i - 300): i - 40]) - before.min()  # how far the music fell before the hit
        rise = after.max() - before.min()
        if dip >= 12 and rise >= 18 and after.max() >= ref - 6 and db[i] - db[i - 1] >= 4:
            if hits and i - hits[-1][0] < 100:
                if rise > hits[-1][2]:
                    hits[-1] = (i, dip, rise, after.max())
                continue
            hits.append((i, dip, rise, after.max()))
    print(f"== {os.path.basename(path)} | dura {n / 100:.1f}s | la musica termina en {end:.1f}s | nivel ref {ref:.1f} dB")
    for i, dip, rise, pk in sorted(hits, key=lambda h: -(h[1] + h[2]))[:6]:
        print(f"   golpe en {i / 100:7.2f}s  (corte previo -{dip:.0f} dB, sube +{rise:.0f} dB, pico {pk:.1f} dB)")
    if not hits:
        print("   sin golpes tras un corte: usar musica_modo 'final'")
