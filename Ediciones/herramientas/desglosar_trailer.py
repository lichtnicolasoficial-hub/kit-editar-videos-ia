"""Desglose de un trailer de referencia: cortes cuadro a cuadro (umbral adaptativo), flashes y negros, duración de planos por tramo,
energía de la música por medio segundo, pulso, y cuántos cortes caen en un golpe. Hoja con 3 cuadros por plano (entrada, medio, salida).
Uso: python desglosar_trailer.py <video> <carpeta>   -> <nombre>.json, <nombre>_hN.jpg y resumen en pantalla."""
import sys, os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
v, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); nom = os.path.splitext(os.path.basename(v))[0]
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", v], capture_output=True, text=True).stdout)
w, h, dur = pr["streams"][0]["width"], pr["streams"][0]["height"], float(pr["format"]["duration"]); FPS = 30
W, H = (96, round(96 * h / w / 2) * 2) if w > h else (round(170 * w / h / 2) * 2, 170)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8)
x = x[: len(x) // (W * H * 3) * (W * H * 3)].reshape(-1, H, W, 3); n = len(x); f = x.astype(np.float32)
luz = f.mean((1, 2, 3)) / 255; d = np.r_[0, np.abs(np.diff(f, axis=0)).mean((1, 2, 3))]
hist = np.stack([np.histogramdd(q.reshape(-1, 3), bins=(6, 6, 6), range=((0, 256),) * 3)[0].ravel() for q in x]).astype(np.float32); hist /= hist.sum(1, keepdims=True)
dh = np.r_[0, np.abs(np.diff(hist, axis=0)).sum(1) / 2]
cor = [0]
for i in range(1, n):
    a, b = max(0, i - 6), min(n, i + 7); vec = np.r_[d[a:i], d[i + 1:b]]; med = np.median(vec)
    if d[i] > max(14, 2.6 * med + 5) and d[i] >= d[max(0, i - 1):i + 2].max() and dh[i] > 0.18 and i - cor[-1] >= 2: cor.append(i)
pl = [(a, b) for a, b in zip(cor, cor[1:] + [n])]
sr = 22050; s = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
hop = 110; S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(s, 1024)[::hop] * np.hanning(1024), axis=1)); o = np.maximum(0, np.diff(np.log1p(30 * S), axis=0)).sum(1); to = (np.arange(len(o)) * hop + 512) / sr
g = 12; pk = [i for i in range(g, len(o) - g) if o[i] == o[i - g:i + g + 1].max() and o[i] > np.median(o[max(0, i - 200):i + 200]) * 1.9]; gol = to[pk]
env = o - np.convolve(o, np.ones(200) / 200, "same"); ac = np.correlate(env, env, "full")[len(env) - 1:]; lags = np.arange(len(ac)) * hop / sr; m = (lags > 0.33) & (lags < 1.0); pulso = lags[m][ac[m].argmax()]
ct = np.array([c / FPS for c in cor[1:]]); dist = np.array([np.abs(gol - c).min() if len(gol) else 9 for c in ct])
azar = np.mean([np.abs(gol - t).min() < 0.05 for t in np.linspace(0.5, dur - 0.5, 500)]) if len(gol) else 0
db = lambda y: 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-6) if len(y) else -99
L = np.array([(b - a) / FPS for a, b in pl])
print(f"{nom} {w}x{h} {dur:.1f}s | {len(pl)} planos | mediana {np.median(L):.2f}s media {L.mean():.2f} min {L.min():.2f} max {L.max():.2f} | {len(pl) / dur * 60:.0f} cortes/min | pulso {pulso:.3f}s ({60 / pulso:.0f} bpm) | cortes en golpe (<50 ms) {np.mean(dist < 0.05) * 100:.0f}% (azar {azar * 100:.0f}%)")
print("luz media %.2f | negros (<0.04): %s" % (luz.mean(), [f"{a / FPS:.2f}-{b / FPS:.2f}" for a, b in [(r[0], r[-1] + 1) for r in np.split(np.where(luz < 0.04)[0], np.where(np.diff(np.where(luz < 0.04)[0]) > 1)[0] + 1) if len(r) > 1]]))
print("por 5 s:", " ".join(f"{t}:{sum(1 for c in ct if t <= c < t + 5)}c" for t in range(0, int(dur) + 1, 5)))
print("vol 0,5s:", " ".join(f"{i / 2:g}:{db(s[int(i * sr / 2):int((i + 1) * sr / 2)]):.0f}" for i in range(int(dur * 2))))
print("cortes:", " ".join(f"{c / FPS:.2f}" for c in cor))
json.dump({"video": nom, "dur": dur, "planos": [[a / FPS, b / FPS] for a, b in pl], "golpes": gol.tolist(), "pulso": float(pulso)}, open(os.path.join(out, nom + ".json"), "w"))
F = ImageFont.truetype(__import__("plataforma").FUENTE, 15); TW, TH = (250, round(250 * h / w)) if w > h else (round(250 * w / h), 250)
def cu(i):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, i / FPS + 0.004):.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={TW}:{TH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (TW, TH), r) if len(r) == TW * TH * 3 else Image.new("RGB", (TW, TH), "#400")
cel = []
for k, (a, b) in enumerate(pl):
    idx = [a] if b - a <= 3 else [a + 1, b - 2] if b - a < 14 else [a + 1, (a + b) // 2, b - 2] if b - a < 60 else list(np.linspace(a + 1, b - 2, min(8, 3 + (b - a) // 30)).astype(int))
    for j, i in enumerate(idx):
        im = cu(i); q = ImageDraw.Draw(im); q.text((4, 3), (f"#{k + 1} " if j == 0 else "") + f"{i / FPS:.2f}", font=F, fill="yellow" if j == 0 else "white", stroke_width=2, stroke_fill="black")
        if j == 0: q.rectangle((0, 0, 3, TH), fill="yellow")
        cel.append(im)
C = 7 if w > h else 12; R = 11 if w > h else 6; G = C * R
for p in range(0, len(cel), G):
    ch = cel[p:p + G]; sh = Image.new("RGB", (C * TW, ((len(ch) + C - 1) // C) * TH))
    for i, im in enumerate(ch): sh.paste(im, ((i % C) * TW, (i // C) * TH))
    sh.save(os.path.join(out, f"{nom}_h{p // G + 1}.jpg"), quality=86)
