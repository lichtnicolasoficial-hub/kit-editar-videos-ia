"""Find the time offset between two recordings of the same take by audio cross-correlation.

Usage: python sync.py ref.wav other.wav   (16 kHz mono PCM)
Prints the offset in seconds: positive = `other` started recording AFTER `ref`,
i.e. ref_time = other_time + offset.
"""
import sys, wave
import numpy as np


def load(path):
    with wave.open(path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    return x, sr


def envelope(x, sr, out_sr=1000):
    # Rectified, block-averaged signal: robust to the different mics' frequency response.
    hop = sr // out_sr
    n = len(x) // hop
    e = np.abs(x[: n * hop]).reshape(n, hop).mean(axis=1)
    e = e - e.mean()
    return e / (e.std() + 1e-9), out_sr


def xcorr_lag(a, b):
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    c = np.concatenate([c[-(len(b) - 1):], c[: len(a)]])
    lag = int(np.argmax(c)) - (len(b) - 1)
    peak = c.max() / np.sqrt((a ** 2).sum() * (b ** 2).sum())
    return lag, peak


ref, sr = load(sys.argv[1])
oth, sr2 = load(sys.argv[2])
assert sr == sr2

# Envelopes at 1 kHz give ~1 ms resolution, well under one video frame (33 ms at 30 fps).
ea, esr = envelope(ref, sr)
eb, _ = envelope(oth, sr)
lag, peak = xcorr_lag(ea, eb)
print(f"offset_s={lag / esr:.3f} peak={peak:.3f}")
# Reel 11 went out of sync because this lag was copied into config.json without flipping its sign.
print(f"offset_b para config.json (t_camB = t_mic + offset_b): {-lag / esr:+.3f}  <- confirmar con sync_video.py (imagen)")

# Sanity check: the same lag measured separately on the first and second half should agree.
h = len(ea) // 2
for name, (a, b) in {"1a mitad": (ea[:h], eb), "2a mitad": (ea[h:], eb)}.items():
    l2, p2 = xcorr_lag(a, b)
    base = 0 if name == "1a mitad" else h
    print(f"  {name}: offset_s={(l2 + base) / esr:.3f} peak={p2:.3f}")
