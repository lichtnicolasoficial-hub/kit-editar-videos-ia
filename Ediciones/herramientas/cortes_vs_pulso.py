"""¿Los cortes caen en el pulso de la música? La rejilla de cada canción se lleva a la línea de tiempo según SU colocación
y se mide el desfase de cada corte en cuadros (30 fps).
Uso: python -I -X utf8 cortes_vs_pulso.py "<proyecto>"|<draft_content.json> [salida.json]
Rejilla (30-10-2026, video web de Persona): tempo por autocorrelación de ataques (107-143 BPM, afinado entre lags) en el
tramo que usa el video, y la FASE por el bombo (subidas de 35-120 Hz dobladas sobre el pulso). La fase por ataques
generales se iba a contratiempo en Don't You Worry Child y A Sky Full of Stars (hi-hats y bajo sincopado).
Fuera de 107-143 BPM ajustar LO_BPM / HI_BPM."""
import json, os, shutil, subprocess, sys
import numpy as np
D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
FF = shutil.which("ffmpeg")
LO_BPM, HI_BPM = 107, 143
arg = sys.argv[1]
d = json.load(open(arg if os.path.isfile(arg) else os.path.join(D, arg, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}


def audio(path, a, b, sr, af=None):
    return np.frombuffer(subprocess.run([FF, "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", path, "-ac", "1", "-ar", str(sr)]
                                        + (["-af", af] if af else []) + ["-f", "f32le", "-"], capture_output=True).stdout, np.float32)


def rejilla(path, a, b):
    """(periodo, fase en la fuente) del tramo a-b del archivo"""
    sr, hop, n = 22050, 110, 2048                                   # 5 ms
    x = audio(path, a, b, sr)
    fr = (len(x) - n) // hop
    spec = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::hop][:fr] * np.hanning(n).astype(np.float32), axis=1))
    flux = np.concatenate([[0], np.maximum(0, np.diff(np.log1p(spec * 10), axis=0)).sum(axis=1)])
    flux = np.maximum(flux - np.convolve(flux, np.ones(80) / 80, "same"), 0)
    fps = sr / hop
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    lo, hi = int(60 / HI_BPM * fps), int(60 / LO_BPM * fps)
    k = lo + int(np.argmax(ac[lo:hi]))
    y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]                        # afinado parabólico entre lags
    per = (k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) / fps
    lo_x = audio(path, a, b, 8000, "highpass=f=35,lowpass=f=120,lowpass=f=120")
    e = np.sqrt(np.convolve(lo_x ** 2, np.ones(80) / 80, "same"))[::8]          # cada 1 ms
    sube = np.maximum(np.diff(20 * np.log10(e + 1e-7), prepend=0), 0)
    fase = (np.arange(len(sube)) * 0.001) % per
    bins = np.arange(0, per, 0.004)
    prof = np.convolve([sube[(fase >= q) & (fase < q + 0.004)].sum() for q in bins], np.ones(3) / 3, "same")
    return per, a + bins[int(np.argmax(prof))]


musica, cortes = [], []
for t in d["tracks"]:
    for s in t["segments"]:
        k, m = IX[s["material_id"]]
        a, du = s["target_timerange"]["start"] / 1e6, s["target_timerange"]["duration"] / 1e6
        if t["type"] == "audio" and k == "audios" and m.get("duration", 0) > 60e6 and "Persona" not in m.get("name", "") and "Testimonio" not in m.get("name", ""):
            musica.append(dict(nombre=m["name"], path=m["path"], t0=a, t1=a + du, src=s["source_timerange"]["start"] / 1e6))
    if t["type"] == "video" and not cortes:
        cortes = sorted((s["target_timerange"]["start"] / 1e6, s["target_timerange"]["duration"] / 1e6, IX[s["material_id"]][1].get("material_name", ""))
                        for s in t["segments"])
grid = []
for m in sorted(musica, key=lambda m: m["t0"]):
    per, f0 = rejilla(m["path"], m["src"], m["src"] + (m["t1"] - m["t0"]))
    m["bpm"] = round(60 / per, 2)
    pulsos = f0 + per * np.arange(-2, (m["t1"] - m["t0"]) / per + 2)
    m["pulsos"] = [round(m["t0"] + p - m["src"], 4) for p in pulsos if m["t0"] - 0.05 <= m["t0"] + p - m["src"] <= m["t1"] + 0.05]
    grid += m["pulsos"]
    print(f"{m['nombre'][:45]:45} {m['t0']:6.2f}-{m['t1']:6.2f}  {60 / per:.2f} bpm  pulso {per:.4f}s  bombo en la fuente {f0:.3f}")
grid.sort()
filas = []
for i, (a, du, n) in enumerate(cortes):
    if i == 0:
        continue
    prev_du = cortes[i - 1][1]
    if du < 0.35 and prev_du < 0.35:                                # dentro de una ráfaga: no cuenta
        continue
    cand = [g for g in grid if abs(g - a) < 0.6]
    if not cand:
        filas.append((a, None, None, n)); continue
    t = min(cand, key=lambda g: abs(g - a))
    filas.append((a, round((a - t) * 30, 1), t, n))
ok = sum(1 for f in filas if f[1] is not None and abs(f[1]) <= 1.0)
cerca = sum(1 for f in filas if f[1] is not None and 1.0 < abs(f[1]) <= 2.0)
sin = sum(1 for f in filas if f[1] is None)
print(f"\n{len(filas)} cortes evaluados | en el pulso (<=1 cuadro) {ok} | a 1-2 cuadros {cerca} | corridos (>2) {len(filas) - ok - cerca - sin} | sin música {sin}")
for a, off, t, n in filas:
    marca = "" if off is None else ("ok" if abs(off) <= 1 else ("~" if abs(off) <= 2 else "CORRIDO"))
    print(f"  {a:7.3f}  {'sin musica' if off is None else f'{off:+5.1f} cuadros (pulso {t:7.3f})'}  {marca:7} {n[:55]}")
if len(sys.argv) > 2:
    json.dump(dict(musica=musica, cortes=cortes), open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
