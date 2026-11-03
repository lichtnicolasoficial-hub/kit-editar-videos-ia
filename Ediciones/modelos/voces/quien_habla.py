# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Persona or Persona? Crude speaker check with numpy only (no speaker-ID library here): median pitch + MFCC mean/std of the
voiced frames, compared with references (Persona alone on stage C0003 10327-10377 s; Persona's solo talk phrases #16-#36)."""
import glob, json, subprocess, sys
import numpy as np

SR = 16000
C0003 = "<ruta de tu archivo>"
FR = "<ruta de tu archivo>"


def leer(p, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", p, "-map", "0:a:0",
                                                                                                 "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)


def mel_fb(n=40, nfft=512):
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(60), mel(7600), n + 2))
    bins = np.floor((nfft + 1) * pts / SR).astype(int)
    fb = np.zeros((n, nfft // 2 + 1))
    for i in range(n):
        a, c, b = bins[i], bins[i + 1], bins[i + 2]
        fb[i, a:c] = (np.arange(a, c) - a) / max(1, c - a)
        fb[i, c:b] = (b - np.arange(c, b)) / max(1, b - c)
    return fb


FB = mel_fb()
DCT = np.cos(np.pi / 40 * (np.arange(40)[None, :] + 0.5) * np.arange(1, 14)[:, None])


def rasgos(x):
    w, hop = 400, 160
    fr = np.lib.stride_tricks.sliding_window_view(x, w)[::hop] * np.hamming(w)
    e = (fr ** 2).mean(1)
    voz = e > np.percentile(e, 60)
    sp = np.abs(np.fft.rfft(fr, 512)) ** 2
    mf = (DCT @ np.log(FB @ sp.T + 1e-9)).T[voz]
    f0 = []
    for f in fr[voz][::3]:
        ac = np.correlate(f, f, "full")[w - 1:]
        lo, hi = SR // 300, SR // 70
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.4 * ac[0]:
            f0.append(SR / k)
    return np.concatenate([mf.mean(0), mf.std(0)]), (np.median(f0) if f0 else 0)


def ref_luis():
    return [rasgos(leer(C0003, a, a + 10)) for a in range(10327, 10377, 10)]


def ref_nico():
    return [rasgos(leer(p)) for n in range(16, 37) for p in glob.glob(FR + f"{n} Persona*.wav")]


if __name__ == "__main__":
    L, N = ref_luis(), ref_nico()
    allv = np.array([v for v, _ in L + N]); mu, sd = allv.mean(0), allv.std(0) + 1e-6
    cL = np.mean([(v - mu) / sd for v, _ in L], 0); cN = np.mean([(v - mu) / sd for v, _ in N], 0)
    pL, pN = np.median([p for _, p in L]), np.median([p for _, p in N])
    print(f"tono Persona {pL:.0f} Hz | Persona {pN:.0f} Hz")
    def juzgar(v, p):
        z = (v - mu) / sd
        dl, dn = np.linalg.norm(z - cL), np.linalg.norm(z - cN)
        return dl, dn, p
    for v, p in L: print("ref Persona  ", "dL %.1f dN %.1f f0 %.0f" % juzgar(v, p))
    for v, p in N[:6]: print("ref Persona  ", "dL %.1f dN %.1f f0 %.0f" % juzgar(v, p))
    for n in sys.argv[1:]:
        for p in glob.glob(FR + f"{n} *.wav"):
            dl, dn, f0 = juzgar(*rasgos(leer(p)))
            print(f"#{n:3} {'LUIS' if dl < dn else 'persona'}  dL {dl:.1f} dN {dn:.1f} f0 {f0:.0f}  {p.split('/')[-1][3:70]}")
