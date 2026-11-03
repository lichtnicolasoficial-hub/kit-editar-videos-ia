"""Is a stretch of a clip clean enough for a held shot? Camera motion, sharpness and light, with a verdict.

Usage: python estabilidad.py <clip o ruta>:<inicio>:<duracion> [...] [--rutas rutas.json]
  clip = a file name stem found on D: (CAM1-1119, C6025, CAM2-5933...) or a full path.

Measures at 320x180, 15 fps:
  movimiento = phase-correlation shift between consecutive frames (px per frame): camera shake/pan, not people moving
  nitidez    = variance of the Laplacian (soft / out of focus when low)
  luz        = mean grey level (0-255)
Verdict for a HELD shot (>= ~0.8 s), from what the user removed in "Resumen Marca Dia 1" (23-10-2026):
  movida  if movimiento > 2.6 px or max > 8   (he removed C6022 at 11.7 px, C6033 at 3.3 px; kept 0.5-2.6)
  oscura  if luz < 40                          (CAM1 wide shots in dark rooms; he swapped most for CAM2)
  borrosa if nitidez < 120
Fast cuts of 0.3-0.5 s in energy/party montages may move: he kept them.
"""
import glob, json, subprocess, sys
import numpy as np
from scipy import ndimage

W, H = 320, 180
RUTAS = {}
if "--rutas" in sys.argv:
    RUTAS = json.load(open(sys.argv[sys.argv.index("--rutas") + 1], encoding="utf-8"))


def ruta(c):
    if "/" in c or "\\" in c:
        return c
    if c in RUTAS:
        return RUTAS[c]
    r = glob.glob(f"D:/Marca-D*/**/{c}*.MP4", recursive=True) + glob.glob(f"D:/Por organizar/{c}*.MP4")
    if not r:
        raise SystemExit(f"no encuentro {c} en D:")
    return r[0].replace("\\", "/")


def medir(c, a, d):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(d), "-i", ruta(c), "-vf",
                          f"fps=15,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    if len(f) < 2:
        raise SystemExit(f"{c} {a}: sin cuadros (¿pasa del final?)")
    win = np.outer(np.hanning(H), np.hanning(W))
    mov = []
    for x, y in zip(f, f[1:]):
        X, Y = np.fft.fft2(x * win), np.fft.fft2(y * win)
        r = np.fft.ifft2(X * np.conj(Y) / (np.abs(X * np.conj(Y)) + 1e-9)).real
        i, j = np.unravel_index(np.argmax(r), r.shape)
        mov.append(np.hypot(i - H if i > H // 2 else i, j - W if j > W // 2 else j))
    return float(np.mean(mov)), float(np.max(mov)), float(np.mean([ndimage.laplace(x).var() for x in f])), float(f.mean())


def veredicto(m, mx, nit, luz):
    malo = [n for n, cond in (("movida", m > 2.6 or mx > 8), ("oscura", luz < 40), ("borrosa", nit < 120)) if cond]
    return "OK" if not malo else " + ".join(malo)


if __name__ == "__main__":
    for arg in [a for a in sys.argv[1:] if ":" in a and not a.endswith(".json")]:
        c, a, d = arg.rsplit(":", 2)
        m, mx, nit, luz = medir(c, float(a), float(d))
        print(f"{c[-28:]:28} {float(a):7.1f} +{float(d):.1f}s  movimiento {m:4.1f} (max {mx:4.1f})  nitidez {nit:6.0f}  "
              f"luz {luz:5.1f}  -> {veredicto(m, mx, nit, luz)}")
