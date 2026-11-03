"""Map a song for trailer editing: loudness every 0.5 s (as a bar chart), sections, breaks/drops, beat grid and hits.

Usage: python mapa_cancion.py <song> [out.png]
Prints sections (quiet / build / full), every drop (sudden fall) and every hit after a dip, plus the estimated tempo.
"""
import shutil, subprocess, sys
import numpy as np

FF = shutil.which("ffmpeg")
SR = 16000
song = sys.argv[1]
raw = subprocess.run([FF, "-v", "error", "-i", song, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
dur = len(x) / SR
# loudness per 0.5 s
step = SR // 2
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + step] ** 2)) + 1e-9) for i in range(0, len(x) - step + 1, step)])
top = db.max()
print(f"duracion {dur:.1f}s | pico {top:.1f} dB")
for i, v in enumerate(db):
    bar = "#" * max(0, int((v - (top - 30)) / 1.0))
    print(f"{i * 0.5:6.1f}s {v:6.1f} {bar}")
# onset envelope (10 ms) for hits and tempo
hop = SR // 100
frames = len(x) // hop
e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(frames)])
edb = 20 * np.log10(e + 1e-9)
flux = np.maximum(0, np.diff(edb, prepend=edb[0]))
# tempo from autocorrelation of flux (60-180 bpm)
f = flux - flux.mean()
ac = np.correlate(f, f, "full")[len(f) - 1:]
lags = np.arange(len(ac))
ok = (lags >= 100 * 60 / 180) & (lags <= 100 * 60 / 60)
lag = lags[ok][np.argmax(ac[ok])]
print(f"tempo estimado: {6000 / lag:.0f} bpm (pulso cada {lag / 100:.2f}s)")
# hits: onset > 9 dB within 50 ms, after a dip, loud enough
hits = []
for i in range(30, frames - 5):
    rise = edb[i:i + 5].max() - edb[i - 3:i].min()
    if rise > 9 and edb[i:i + 5].max() > top - 14 and (not hits or i / 100 - hits[-1][0] > 0.25):
        before = edb[max(0, i - 30):i].mean()
        hits.append((i / 100, round(rise, 1), round(edb[i:i + 5].max() - before, 1)))
print("golpes (t, subida, vs. 300 ms antes):")
print("  " + "  ".join(f"{t:.2f}({r},{b})" for t, r, b in hits))
# drops: 0.5 s window falls > 12 dB vs the previous second
drops = [i * 0.5 for i in range(2, len(db)) if db[i] < db[i - 2:i].mean() - 12]
print("caidas/silencios:", " ".join(f"{t:.1f}" for t in drops))
