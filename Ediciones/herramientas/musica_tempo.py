"""Tempo (BPM), energy and 'punch' of songs, to choose music by speed/impact. Usage: python musica_tempo.py <song> [...]

BPM from the autocorrelation of the onset envelope (60-180 BPM range, folded); energy = loudness LUFS-ish (RMS dB);
punch = how often there are strong transients (percussive hits per second); dynamic = loudness range of the song.
"""
import os, shutil, subprocess, sys
import numpy as np

FFMPEG = shutil.which("ffmpeg")
SR, HOP = 11025, 256


def analyse(path):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    n = (len(x) - 1024) // HOP
    fr = np.lib.stride_tricks.as_strided(x, shape=(n, 1024), strides=(x.strides[0] * HOP, x.strides[0])) * np.hanning(1024)
    mag = np.log1p(np.abs(np.fft.rfft(fr, axis=1)) * 20)
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
    fps = SR / HOP
    flux = flux - np.convolve(flux, np.ones(int(fps)) / int(fps), mode="same")
    flux = np.maximum(flux, 0)
    ac = np.correlate(flux[: int(fps * 90)], flux[: int(fps * 90)], mode="full")[int(fps * 90) - 1:]
    lags = np.arange(len(ac)) / fps
    lo, hi = int(fps * 60 / 180), int(fps * 60 / 60)
    best = lo + int(np.argmax(ac[lo:hi]))
    bpm = 60 / lags[best]
    rms = 20 * np.log10(np.sqrt((x[: len(x) // SR * SR].reshape(-1, SR) ** 2).mean(axis=1)) + 1e-9)
    thr = np.percentile(flux, 97)
    hits = (flux > thr).sum() / (len(x) / SR)
    return bpm, float(np.median(rms)), float(np.percentile(rms, 95) - np.percentile(rms, 10)), hits, len(x) / SR


for p in sys.argv[1:]:
    bpm, med, dyn, hits, dur = analyse(p)
    print(f"{os.path.basename(p)[:60]:60} {bpm:5.0f} BPM | nivel med {med:5.1f} dB | rango {dyn:4.1f} dB | golpes {hits:4.1f}/s | {dur/60:4.1f} min")
