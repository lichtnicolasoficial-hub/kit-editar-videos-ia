"""Visual sync between two cameras filming the same person: correlate their motion energy (gestures).

Usage: python sync_video.py ref.MOV other.MOV [max_offset_s]
Prints the offset with the same convention as sync.py (t_other = t_ref - offset), plus per-window checks.
"""
import shutil, subprocess, sys
import numpy as np

FFMPEG = shutil.which("ffmpeg")
FPS, W, H = 30, 48, 86


def motion(path):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)
    m = np.abs(np.diff(v, axis=0)).mean(axis=(1, 2))
    m = np.log(m + 0.5)
    m -= np.convolve(m, np.ones(FPS * 2) / (FPS * 2), mode="same")
    return (m - m.mean()) / (m.std() + 1e-9)


def best(a, b, maxlag):
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    lags = np.arange(-maxlag, maxlag + 1)
    vals = c[lags % n] / np.sqrt((a ** 2).sum() * (b ** 2).sum())
    order = np.argsort(vals)[::-1]
    out = []
    for i in order[:3]:
        lag = float(lags[i])
        if 0 < i < len(vals) - 1:  # parabolic interpolation -> sub-frame precision
            y0, y1, y2 = vals[i - 1], vals[i], vals[i + 1]
            den = y0 - 2 * y1 + y2
            if den != 0:
                lag += 0.5 * (y0 - y2) / den
        out.append((lag / FPS, vals[i]))
    return out


ref, oth = motion(sys.argv[1]), motion(sys.argv[2])
maxs = float(sys.argv[3]) if len(sys.argv) > 3 else 12
top = best(ref, oth, int(maxs * FPS))
print("movimiento: mejores desfases", ", ".join(f"{o:+.3f}s ({v:.3f})" for o, v in top))
# config.json convention is t_camB = t_mic + offset_b, i.e. the OPPOSITE sign of the correlation lag
print(f"offset_b para config.json (t_camB = t_mic + offset_b): {-top[0][0]:+.3f}")
L = min(len(ref), len(oth))
for w0 in np.linspace(0, L - 40 * FPS, 4).astype(int):
    res = best(ref[w0:w0 + 40 * FPS], oth, int((maxs + w0 / FPS) * FPS) + 40 * FPS)[0]
    print(f"   ventana {w0 / FPS:5.0f}-{w0 / FPS + 40:5.0f}s -> {res[0] + w0 / FPS:+.3f}s ({res[1]:.3f})")
