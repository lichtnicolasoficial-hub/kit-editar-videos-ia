"""Robust sync check between two cameras: list the strongest candidate offsets with two different features.

Usage: python sync_diag.py ref.wav other.wav [max_offset_s]
Convention (same as sync.py): ref_time = other_time + offset  ->  t_other = t_ref - offset.
Features: (1) amplitude envelope, (2) onset strength (positive spectral flux), which is sharper and less fooled
by similar-sounding repeated takes. Each is checked on several separate windows of the take.
"""
import sys, wave
import numpy as np


def load(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768, w.getframerate()


def envelope(x, sr, fr=200):
    hop = sr // fr
    n = len(x) // hop
    e = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    e = np.log(e + 1e-4)
    return (e - e.mean()) / (e.std() + 1e-9), fr


def onset(x, sr, fr=200):
    hop, win = sr // fr, 512
    n = (len(x) - win) // hop
    frames = np.lib.stride_tricks.as_strided(x, shape=(n, win), strides=(x.strides[0] * hop, x.strides[0])) * np.hanning(win)
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux -= np.convolve(flux, np.ones(fr) / fr, mode="same")  # remove slow trend
    return (flux - flux.mean()) / (flux.std() + 1e-9), fr


def xcorr(a, b, maxlag):
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    lags = np.arange(-maxlag, maxlag + 1)
    vals = c[lags % n] / np.sqrt((a ** 2).sum() * (b ** 2).sum())
    return lags, vals


ref, sr = load(sys.argv[1])
oth, _ = load(sys.argv[2])
maxs = float(sys.argv[3]) if len(sys.argv) > 3 else 12
for name, feat in (("envolvente", envelope), ("ataques (onsets)", onset)):
    fa, fr = feat(ref, sr)
    fb, _ = feat(oth, sr)
    lags, vals = xcorr(fa, fb, int(maxs * fr))
    order = np.argsort(vals)[::-1]
    top, used = [], []
    for i in order:
        if all(abs(lags[i] - u) > fr * 0.3 for u in used):
            top.append((lags[i] / fr, vals[i])); used.append(lags[i])
        if len(top) == 4:
            break
    print(f"== {name}: mejores desfases " + ", ".join(f"{o:+.3f}s ({v:.3f})" for o, v in top))
    # same feature on 4 separate windows of 40 s
    L = min(len(fa), len(fb))
    for w0 in np.linspace(0, L - 40 * fr, 4).astype(int):
        seg_a = fa[w0: w0 + 40 * fr]
        lg, vv = xcorr(seg_a, fb, int((maxs + w0 / fr) * fr) + 40 * fr)
        # restrict to lags that keep the window inside the take
        k = np.argmax(vv)
        print(f"     ventana {w0 / fr:5.0f}-{w0 / fr + 40:5.0f}s -> {(lg[k] + w0) / fr:+.3f}s ({vv[k]:.3f})")
