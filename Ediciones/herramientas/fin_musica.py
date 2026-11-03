"""Where does the MUSIC really end? Live recordings finish with applause, which is loud but noise-like.

Usage: python fin_musica.py <song> [seconds_to_inspect]
Prints loudness and spectral flatness per second for the tail (flatness ~0 = tonal music, high = applause/noise)
and the estimated end of the music.
"""
import shutil, subprocess, sys
import numpy as np

FFMPEG = shutil.which("ffmpeg")
song = sys.argv[1]
tail = float(sys.argv[2]) if len(sys.argv) > 2 else 90
raw = subprocess.run([FFMPEG, "-v", "error", "-i", song, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
sr = 16000
dur = len(x) / sr
start = max(0, int((dur - tail) * sr))
res = []
for t0 in range(start, len(x) - sr, sr):
    seg = x[t0:t0 + sr]
    db = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2 + 1e-12
    band = spec[50:4000]  # ~50 Hz - 4 kHz
    flat = float(np.exp(np.mean(np.log(band))) / np.mean(band))
    res.append((t0 / sr, db, flat))
for t, db, fl in res:
    tag = "APLAUSO/RUIDO" if fl > 0.25 and db > -45 else ("silencio" if db < -50 else "musica")
    print(f"{t:6.1f}s {db:6.1f} dB  planitud {fl:.2f}  {tag}")
music_secs = [t for t, db, fl in res if fl <= 0.25 and db > -45]
print(f"\nduracion total {dur:.1f}s | ultima musica en ~{(music_secs[-1] + 1) if music_secs else dur:.1f}s")
