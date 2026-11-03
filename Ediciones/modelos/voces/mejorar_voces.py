# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Clearer, louder speech for the trailer voices (no Adobe here): high-pass, gentle denoise (camera-mic clips only),
mud cut + presence, compression, same active RMS for all, look-ahead limited. Output keeps the exact length of each file,
so a file can replace the original without touching the CapCut project.

Usage: python mejorar_voces.py <carpeta_cortes> <salida> <archivo.wav[@vol]> [...] [--sin-filtros] [--ref <carpeta>]
vol = the linear volume the user gave that segment in CapCut: the file is levelled so that, WITH that volume, the voice
ends at max(-12 dBFS, the level the user had chosen) and never above -1 dBFS (his volume settings stay meaningful).
"""
import os, subprocess, sys
import numpy as np

SIN_FILTROS = "--sin-filtros" in sys.argv  # input already cleaned (Adobe Podcast): only compression, level and limiter
REF = sys.argv[sys.argv.index("--ref") + 1] if "--ref" in sys.argv else None  # level the user heard when he set his volumes
args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--ref"]
SRC, OUT, FILES = args[0], args[1], args[2:]
SR, OBJ = 48000, -12.0  # target RMS of the speech (dBFS), the other voices sat at -14
os.makedirs(OUT, exist_ok=True)


def leer(p, filtros=None):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", filtros] if filtros else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)


def rms_act(x):
    m = x.mean(1)
    act = m[np.abs(m) > np.abs(m).max() * 0.05]
    return 20 * np.log10(np.sqrt((act ** 2).mean()) + 1e-9)


for arg in FILES:
    f, vol = (arg.split("@") + ["1"])[:2]
    vdb = 20 * np.log10(float(vol))
    p = os.path.join(SRC, f)
    x0 = leer(p)
    oido = rms_act(leer(os.path.join(REF, f))) if REF else rms_act(x0)
    final = max(OBJ, oido + vdb) if vdb > 0.01 else OBJ
    consola = "C0003" in f  # desk feed: already clean, only the level and presence
    pre = 25 - rms_act(x0) - 12  # bring speech near -12 before the compressor so its threshold means the same for all
    cadena = [f"volume={pre:.1f}dB", "highpass=f=85:p=2"]
    if SIN_FILTROS:
        cadena = [f"volume={pre:.1f}dB", "acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120"]
    elif not consola:
        cadena.append("afftdn=nr=10:nf=-45:tn=1")
    cadena += [] if SIN_FILTROS else ["equalizer=f=250:t=q:w=1.2:g=-2.5", "equalizer=f=3200:t=q:w=1.0:g=3.5",
               "equalizer=f=7000:t=q:w=1.0:g=1.5", "acompressor=threshold=-22dB:ratio=3:attack=6:release=120",
               "deesser=i=0.3"]
    x = leer(p, ",".join(cadena))
    if not consola and not SIN_FILTROS:
        x = x[1196:]  # afftdn's FFT window delays the voice 24.9 ms; measured by cross-correlation with the original
    n = len(x0)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    x *= 10 ** ((final - vdb - rms_act(x)) / 20)
    # look-ahead limiter at -1 dBFS; latency=1 compensates its delay, so the voice does not move in time
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                          f"alimiter=limit={10 ** ((-1 - vdb) / 20):.4f}:attack=4:release=60:level=disabled:latency=1", "-f", "f32le", "-"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2)
    x = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n].copy()
    fi, fo = int(0.02 * SR), int(0.08 * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]
    x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                    os.path.join(OUT, f)], input=x.astype(np.float32).tobytes(), check=True)
    print(f"{f:32s} vol {vdb:+4.1f} dB  archivo {rms_act(x0):6.1f} -> {rms_act(x):6.1f}  final con tu volumen {rms_act(x) + vdb:6.1f}  pico final {20*np.log10(np.abs(x).max()) + vdb:5.1f}")
