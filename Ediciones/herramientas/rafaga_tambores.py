"""Drum hit on every cut of a fast burst (approved in "Molde 16x9 cine", 22-10-2026).

Takes real drum hits from a recording (the user's download), cuts each one on its own and lays it exactly on its cut
(10 ms crossfades); the last hit is the landing shot and keeps its natural tail with a fade-out. The wav starts ONE
FRAME before the first cut, because CapCut snaps segment starts to the 30 fps grid: put the segment at
(first cut - 1 frame) and every attack lands on its picture change.

Usage:
  python rafaga_tambores.py buscar <tambores.mp3> <espaciado_s>          phrases of 4 even hits ~ that spacing
  python rafaga_tambores.py armar <tambores.mp3> <salida.wav> --golpes 4.11,4.37,4.61,4.86 --cortes 0,0.2333,0.4667,0.7
        [--cola 0.9] [--fade 0.4] [--lufs -9.6]
  --golpes: rough hit times in the drum file (refined to the attack); --cortes: the burst's cuts from its first cut,
  the last one = the landing shot. --lufs: loudness of the first 1.2 s (approved: -9.6, +2 dB over a dry bass hit).
"""
import argparse, re, subprocess
import numpy as np

SR = 48000
PRE = 1 / 30      # one frame of pre-roll
XF = 0.010


def leer(p, af=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)
    return x.reshape(-1, ch) if ch > 1 else x


def agudos(p):
    return leer(p, "highpass=f=1500,highpass=f=1500", 1)


def ataque(hf, t):
    """Exact attack near t (s): steepest rise of the 2 ms high-band envelope."""
    w = int(0.002 * SR)
    a, b = int((t - 0.03) * SR), int((t + 0.03) * SR)
    e = 20 * np.log10(np.sqrt(np.convolve(hf[a - w:b + w] ** 2, np.ones(w) / w, "same"))[w:-w] + 1e-9)
    return (a + int(np.argmax(e[w:] - e[:-w]))) / SR - 0.002 + w / SR / 2


def onsets(hf):
    w = int(0.01 * SR)
    e = 20 * np.log10(np.sqrt(np.convolve(hf ** 2, np.ones(w) / w, "same"))[::w // 2] + 1e-9)
    sube = np.r_[0, e[2:] - e[:-2], 0]
    k = 16  # 80 ms
    return [(i * w / 2 / SR, e[i + 2] if i + 2 < len(e) else e[i]) for i in range(k, len(sube) - k)
            if sube[i] == sube[i - k:i + k].max() and sube[i] > 8]


def buscar(p, esp):
    hf = agudos(p)
    on = onsets(hf)
    print(f"{len(on)} golpes; frases de 4 golpes parejos a ~{esp:.3f} s:")
    for i in range(len(on) - 3):
        g = [on[i + j][0] for j in range(4)]
        d = np.diff(g)
        if all(abs(x - esp) < 0.15 * esp for x in d):
            print(f"  {', '.join(f'{x:.2f}' for x in g)}   (espacios {', '.join(f'{x:.3f}' for x in d)}; "
                  f"nivel {', '.join(f'{on[i + j][1]:.0f}' for j in range(4))} dB)")


def armar(fuente, golpes, cortes, cola, fade):
    """Hit k on cut k. Sample 0 = PRE before the first cut."""
    n = int(round((PRE + cortes[-1] + cola) * SR))
    y = np.zeros((n, 2), np.float32)
    xf = int(round(XF * SR))
    ult = len(golpes) - 1
    for k, g in enumerate(golpes):
        u0 = -PRE if k == 0 else cortes[k] - PRE - XF / 2
        u1 = cortes[-1] + cola if k == ult else cortes[k + 1] - PRE + XF / 2
        a, b = int(round((u0 + PRE) * SR)), min(n, int(round((u1 + PRE) * SR)))
        s0 = int(round((g + u0 - cortes[k]) * SR))
        z = fuente[s0:s0 + (b - a)].copy()
        if k:
            z[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))[:, None] ** 2
        if k < ult:
            z[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None] ** 2
        y[a:a + len(z)] += z
    f = int(fade * SR)
    y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[:, None]
    y[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))[:, None]
    return y


def lufs(x):
    x = np.pad(x[:int(1.2 * SR)], ((0, int(3 * SR) - len(x[:int(1.2 * SR)])), (0, 0)))
    out = subprocess.run(["ffmpeg", "-v", "info", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128",
                          "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode("utf-8", "replace")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def escribir(x, path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                          "alimiter=limit=0.891:attack=2:release=80:level=disabled:latency=1", "-f", "f32le", "-"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).reshape(-1, 2)
    y = np.pad(y, ((0, max(0, len(x) - len(y))), (0, 0)))[:len(x)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le",
                    path], input=y.astype(np.float32).tobytes(), check=True)
    return len(y) / SR


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["buscar", "armar"])
    ap.add_argument("tambores")
    ap.add_argument("extra")
    ap.add_argument("--golpes")
    ap.add_argument("--cortes")
    ap.add_argument("--cola", type=float, default=0.9)
    ap.add_argument("--fade", type=float, default=0.4)
    ap.add_argument("--lufs", type=float, default=-9.6)
    a = ap.parse_args()
    if a.modo == "buscar":
        buscar(a.tambores, float(a.extra))
    else:
        hf = agudos(a.tambores)
        golpes = [round(ataque(hf, float(g)), 4) for g in a.golpes.split(",")]
        cortes = [float(c) for c in a.cortes.split(",")]
        assert len(golpes) == len(cortes)
        y = armar(leer(a.tambores), golpes, cortes, a.cola, a.fade)
        y *= 10 ** ((a.lufs - lufs(y)) / 20)
        dur = escribir(y, a.extra)
        print(f"golpes {golpes} -> {a.extra} ({dur:.3f} s). En CapCut: inicio = primer corte - 1 cuadro (0,0333 s), volumen 1.0")
