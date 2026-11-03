# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Cleaner voices than trailer/voces_mejora/mejorar_voces.py (26-10: "¿hay manera de limpiar más las voces?"): the same chain
(high-pass, mud cut + presence, compression, de-esser, -12 dBFS speech, look-ahead limiter) with RNNoise (ffmpeg arnndn,
model modelos/rnnoise/cb.rnnn) blended with the dry voice by --mix, instead of afftdn alone. Adobe Podcast at 100% sounded
robotic to the user on day 1 (rule: 40-60% blended), so the mix stays partial. Output keeps the exact length; the filter
delay is measured by cross-correlation and removed, so the voice does not move in time.
Usage: python limpiar_voces.py <carpeta_crudas> <salida> --mix 0.5 <archivo.wav> [...]
"""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELO = os.path.join(HERE, "modelos", "rnnoise", "cb.rnnn").replace("\\", "/").replace(":", "\\:")
args = sys.argv[1:]
MIX = float(args[args.index("--mix") + 1]) if "--mix" in args else 0.5
files = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--mix")]
SRC, OUT, FILES = files[0], files[1], files[2:]
SR, OBJ = 48000, -12.0
os.makedirs(OUT, exist_ok=True)


def leer(p, filtros=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", filtros] if filtros else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch)


def rms_act(x):
    m = x.mean(1)
    act = m[np.abs(m) > np.abs(m).max() * 0.05]
    return 20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-9)


def retraso(a, b, maxs=4800):
    """Samples by which b lags a (cross-correlation of the mono envelopes, up to 0.1 s)."""
    a, b = a.mean(1), b.mean(1)
    n = min(len(a), len(b), SR * 4)
    c = np.correlate(b[:n], a[:n - maxs], mode="valid")
    return int(np.argmax(c))


for f in FILES:
    p = os.path.join(SRC, f)
    x0 = leer(p)
    pre = 25 - rms_act(x0) - 12  # same input level for every voice, so the compressor threshold means the same for all
    # apad: arnndn returns NaN in the file's last frame (v2, 26-10) and the leveling spread it over the whole voice -> silent file
    cadena = ["apad=pad_dur=0.2", f"volume={pre:.1f}dB", "highpass=f=85:p=2", f"arnndn=m='{MODELO}':mix={MIX}", "afftdn=nr=6:nf=-50:tn=1",
              "equalizer=f=250:t=q:w=1.2:g=-2.5", "equalizer=f=3200:t=q:w=1.0:g=3.5", "equalizer=f=7000:t=q:w=1.0:g=1.5",
              "acompressor=threshold=-22dB:ratio=3:attack=6:release=120", "deesser=i=0.3"]
    x = leer(p, ",".join(cadena))
    ref = leer(p, f"volume={pre:.1f}dB,highpass=f=85:p=2")
    d = retraso(ref, x)
    x = x[d:]
    n = len(x0)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    if not np.isfinite(x).all():
        sys.exit(f"{f}: el filtro dejo {(~np.isfinite(x)).sum()} muestras invalidas")
    x *= 10 ** ((OBJ - rms_act(x)) / 20)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                          f"alimiter=limit={10 ** (-1 / 20):.4f}:attack=4:release=60:level=disabled:latency=1", "-f", "f32le", "-"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2)
    x = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n].copy()
    fi, fo = int(0.02 * SR), int(0.08 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]
    x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                    os.path.join(OUT, f)], input=x.astype(np.float32).tobytes(), check=True)
    print(f"{f:14s} mix {MIX:.2f}  retraso {d / SR * 1000:5.1f} ms  {rms_act(x0):6.1f} -> {rms_act(x):6.1f} dB", flush=True)
