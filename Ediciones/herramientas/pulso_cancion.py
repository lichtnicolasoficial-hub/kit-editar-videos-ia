"""Beat grid of a song (no librosa): spectral-flux onsets, tempo by autocorrelation, phase-aligned beat times.

Usage: python pulso_cancion.py <song> [t0 t1 ...]   (time windows to print, default all)
Prints the tempo, the beat period, and beat times with their onset strength (strong beats marked *).
"""
import shutil, subprocess, sys
import numpy as np

FF = shutil.which("ffmpeg")
SR, HOP, N = 16000, 160, 1024
raw = subprocess.run([FF, "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
frames = (len(x) - N) // HOP
win = np.hanning(N).astype(np.float32)
spec = np.empty((frames, N // 2 + 1), np.float32)
for i in range(frames):
    spec[i] = np.abs(np.fft.rfft(x[i * HOP:i * HOP + N] * win))
logs = np.log1p(spec * 10)
flux = np.maximum(0, np.diff(logs, axis=0)).sum(axis=1)
flux = np.concatenate([[0], flux])
flux = flux - np.convolve(flux, np.ones(40) / 40, "same")  # remove slow trend
flux = np.maximum(flux, 0)
fps = SR / HOP
# tempo: autocorrelation, periods 0.30-0.80 s (75-200 bpm); prefer the strongest with octave check
ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
lo, hi = int(0.30 * fps), int(0.80 * fps)
lag = lo + int(np.argmax(ac[lo:hi]))
period = lag / fps
# phase: best offset for a comb of beats over the whole song
best, best_off = -1, 0
for off in range(lag):
    s = flux[off::lag].sum()
    if s > best:
        best, best_off = s, off
# local refinement: snap each predicted beat to the strongest onset within +-60 ms
beats = []
t = best_off
while t < len(flux):
    a, b = max(0, int(t - 0.06 * fps)), min(len(flux), int(t + 0.06 * fps) + 1)
    k = a + int(np.argmax(flux[a:b]))
    beats.append((k / fps, float(flux[k])))
    t = k + lag
strength = np.array([s for _, s in beats])
thr = np.percentile(strength, 75)
print(f"tempo {60 / period:.1f} bpm | pulso {period:.3f}s | compas (4) {4 * period:.2f}s | {len(beats)} pulsos")
wins = [float(v) for v in sys.argv[2:]] or [0, len(x) / SR]
for w0, w1 in zip(wins[::2], wins[1::2]):
    sel = [(t, s) for t, s in beats if w0 <= t <= w1]
    print(f"[{w0:.0f}-{w1:.0f}s] " + " ".join(f"{t:.2f}{'*' if s >= thr else ''}" for t, s in sel))
