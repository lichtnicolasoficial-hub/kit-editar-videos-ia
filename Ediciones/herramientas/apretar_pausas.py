"""Dead air between takes of a CapCut project (silence, breaths, a hum before the first word), trimmed down to a
short pause. 2026-10-22, Persona "3 no negociables" v5: "sentimos mucho espacio de silencio entre toma... que quede
más corto".

Usage: python apretar_pausas.py "<project>" [--json recortes.json] [--png uniones.png] [--cola 0.06] [--cabeza 0.03]
Speech, per 30 ms frame of each clip's own voice file (source time):
  voiced     periodic (pitch 80-400 Hz) and loud (p95 - 30 dB), as restos_en_cortes.py
  sibilant   final/initial s, z, f: 4-8 kHz well above 1-3 kHz and loud enough (Persona draws her final -s out
             0.2-0.3 s: "días", "pesas", "Dios"); a breath is flat across the bands and does not count
  loud       p95 - 14 dB
A filler hum is NOT detected ("mmm" 0.38 s before "Si quieres"): it looks like an m/n ("nosotros") or a u/o
("Mueve", "algo"), all below 1 kHz, so every voiced frame counts as speech. Trim a filler by hand in the json.
Head: first speech frame - --cabeza s. Tail: last speech frame + --cola s (the vowel dies out inside it), and never
closer than 0.12 s to the last voiced frame (restos_en_cortes.py would call it CORTADA: the v3 "voz no sincronizada").
The last clip keeps its tail (closing hold). Only trims, and only >= 0.04 s. --json writes "recortes" for
retocar_proyecto.py ({"t", "inicio_src"?, "fin_src"?, "nota"}); --png draws every junction with the new cuts (red).
Check the result with restos_en_cortes.py (no chopped syllables).
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
NAME = sys.argv[1]


def arg(k, v):
    return type(v)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else v


COLA, CABEZA = arg("--cola", 0.05), arg("--cabeza", 0.03)
d = json.load(open(os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
SR, WIN, HOP = 16000, 480, 160
cache = {}


def voz(path):
    if path not in cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                             capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        n = (len(x) - WIN) // HOP
        fr = np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP][:n]
        db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
        p95 = float(np.percentile(db, 95))
        P = np.abs(np.fft.rfft(fr * np.hanning(WIN), axis=1)) ** 2
        f = np.fft.rfftfreq(WIN, 1 / SR)

        def band(a, b):
            return 10 * np.log10(P[:, (f >= a) & (f < b)].sum(axis=1) + 1e-12)
        mid, hi = band(1000, 3000), band(4000, 8000)
        fr0 = fr - fr.mean(axis=1, keepdims=True)
        ac = np.array([np.correlate(s, s, "full")[WIN - 1:] for s in fr0])
        per = ac[:, 40:200].max(axis=1) / (ac[:, 0] + 1e-12)
        sibilante = (hi - mid > 6) & (db > p95 - 24)
        sonora = (per > 0.55) & (db > p95 - 30)
        cache[path] = (x, sonora | sibilante | (db > p95 - 14), sonora)
    return cache[path]


segs = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"] if M[s["material_id"]].get("path", "").endswith("_voz.wav")]
segs.sort(key=lambda s: s["target_timerange"]["start"])
out, rows = [], []
for k, s in enumerate(segs):
    x, habla, sonora = voz(M[s["material_id"]]["path"])
    a = s["source_timerange"]["start"] / 1e6
    e = a + s["target_timerange"]["duration"] / 1e6
    ia, ie = int(round(a * 100)), int(round(e * 100))
    h = habla[ia:ie].copy()
    for i in range(1, len(h) - 1):  # a single frame is a click, not a word
        if h[i] and not h[i - 1] and not h[i + 1]:
            h[i] = False
    on = np.where(h)[0]
    if not len(on):
        continue
    n0 = max(a, (ia + on[0]) / 100 - CABEZA)
    n1 = e if k == len(segs) - 1 else min(e, (ia + on[-1] + 3) / 100 + COLA)  # +3: the 30 ms window
    vo = np.where(h & sonora[ia:ie])[0]  # a lone voiced click after the pause is not her word
    if len(vo):
        n1 = min(e, max(n1, (ia + vo[-1] + 13) / 100))
    cab, cola = n0 - a, e - n1
    rows.append((s, a, e, n0, n1))
    if cab >= 0.04 or cola >= 0.04:
        rc = {"t": round(s["target_timerange"]["start"] / 1e6, 3), "nota": f"pausa: -{cab:.2f}s al inicio, -{cola:.2f}s al final"}
        if cab >= 0.04:
            rc["inicio_src"] = round(n0, 3)
        if cola >= 0.04:
            rc["fin_src"] = round(n1, 3)
        out.append(rc)
quita = sum((n0 - a if n0 - a >= 0.04 else 0) + (e - n1 if e - n1 >= 0.04 else 0) for _, a, e, n0, n1 in rows)
print(f"== {NAME}: {len(segs)} clips, {len(out)} con aire que sobra, se quitan {quita:.2f}s")
for s, a, e, n0, n1 in rows:
    print(f"  clip en {s['target_timerange']['start'] / 1e6:6.2f}s  fuente {a:7.2f}-{e:7.2f}  "
          f"inicio -{n0 - a:4.2f}s  final -{e - n1:4.2f}s")
if "--json" in sys.argv:
    json.dump(out, open(arg("--json", ""), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if "--png" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    PRE, POST = 0.9, 0.5
    cols = 4
    nrow = int(np.ceil(len(rows) / cols))
    fig, axs = plt.subplots(nrow, cols, figsize=(5 * cols, 2.4 * nrow))
    for k, (s, a, e, n0, n1) in enumerate(rows):
        ax = axs.flat[k]
        x = voz(M[s["material_id"]]["path"])[0]
        prev = rows[k - 1] if k else None
        xa = voz(M[prev[0]["material_id"]]["path"])[0] if prev else np.zeros(SR)
        ea = int(prev[2] * SR) if prev else len(xa)
        y = np.concatenate([xa[max(0, ea - int(PRE * SR)):ea], x[int(a * SR):int(a * SR) + int(POST * SR)]])
        y = np.concatenate([np.zeros(int(PRE * SR) - min(ea, int(PRE * SR))), y])
        ax.specgram(y + 1e-7, NFFT=256, Fs=SR, noverlap=224, cmap="magma", vmin=-120, xextent=(-PRE, POST))
        ax.axvline(0, color="cyan", lw=1)
        if prev:
            ax.axvline(prev[4] - prev[2], color="red", lw=1.5)
        ax.axvline(n0 - a, color="red", lw=1.5)
        ax.set_ylim(0, 8000); ax.set_xlim(-PRE, POST)
        ax.set_title(f"{k}->{k + 1}  t={s['target_timerange']['start'] / 1e6:.2f}", fontsize=9)
        ax.set_xticks(np.arange(-PRE, POST + 0.01, 0.1)); ax.tick_params(labelsize=6)
    for ax in axs.flat[len(rows):]:
        ax.axis("off")
    plt.tight_layout(); plt.savefig(arg("--png", ""), dpi=72)
