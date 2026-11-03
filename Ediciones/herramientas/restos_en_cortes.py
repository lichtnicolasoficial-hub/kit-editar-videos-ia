"""Voice chopped by the cuts of a CapCut project, found by pitch (voicing), not by loudness: breaths are fine,
syllables are not. Typical case (Persona, 2026-10-14): the end of a clip keeps the first syllable of the next attempt
("cuan-") and the next clip says "cuando eso cambia" -> "cuan- cuando", which feels out of sync.

Usage: python restos_en_cortes.py "<project>" [--json recortes.json]
Per clip end, in the clip's own voice file (source time):
  RESTO    a short voiced burst (<= 0.6 s) touching the cut after a pause >= 0.10 s: another attempt starting.
           Fix: end the clip inside that pause (0.10 s after the previous word, or the pause's middle).
  CORTADA  the last word is still sounding at the cut and dies within 0.35 s after it: fix by letting it ring out.
  SIGUE    voice continues past the cut (cut mid-sentence on purpose / hand edit): listed only.
--json writes the fixes as "recortes" for retocar_proyecto.py ({"t", "fin_src", "nota"}).
"""
import json, os, subprocess, sys
import numpy as np

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
NAME = sys.argv[1]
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
        cache[path] = (x, db, float(np.percentile(db, 95)))
    return cache[path]


def sonoro(x, db, p95, i):
    """Voiced 30 ms frame: loud enough and periodic (pitch 80-400 Hz)."""
    if i < 0 or i >= len(db) or db[i] < p95 - 30:
        return False
    s = x[i * HOP:i * HOP + WIN]
    s = s - s.mean()
    ac = np.correlate(s, s, "full")[WIN - 1:]
    return ac[40:200].max() / (ac[0] + 1e-12) > 0.55


segs = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"] if M[s["material_id"]].get("path", "").endswith("_voz.wav")]
segs.sort(key=lambda s: s["target_timerange"]["start"])
out = []
for k, s in enumerate(segs[:-1]):  # the last clip ends the video: handled by the closing
    x, db, p95 = voz(M[s["material_id"]]["path"])
    a = s["source_timerange"]["start"] / 1e6
    e = a + s["target_timerange"]["duration"] / 1e6
    t0 = s["target_timerange"]["start"] / 1e6
    ie = int(round(e * 100)) - 1
    v = {i: sonoro(x, db, p95, i) for i in range(ie - 70, ie + 45)}
    if not any(v[i] for i in range(ie - 11, ie + 1)):
        continue  # the clip ends in silence or breath: fine
    r0 = ie  # voiced run touching the cut, walking back (gaps of one frame allowed)
    while r0 - 1 in v and (v[r0 - 1] or v.get(r0 - 2)):
        r0 -= 1
    p0 = r0  # the pause before it
    while p0 - 1 in v and not v[p0 - 1] and r0 - p0 < 60:
        p0 -= 1
    burst, pausa = (ie - r0 + 1) / 100, (r0 - p0) / 100
    after = 0  # how long the voice goes on after the cut
    while ie + after + 1 in v and (v[ie + after + 1] or v.get(ie + after + 2)):
        after += 1
    if burst <= 0.6 and pausa >= 0.10:
        fin = (p0 + min(10, (r0 - p0) // 2)) / 100
        out.append({"t": round(t0, 3), "fin_src": round(fin, 2), "tipo": "RESTO",
                    "nota": f"resto de otro intento ({burst:.2f}s de voz tras {pausa:.2f}s de pausa)"})
    elif after <= 35 and ie + after + 12 in v and not any(v[i] for i in range(ie + after + 2, ie + after + 12)):
        fin = (ie + after + 8) / 100
        out.append({"t": round(t0, 3), "fin_src": round(fin, 2), "tipo": "CORTADA",
                    "nota": f"la ultima palabra se cortaba ({after / 100:.2f}s antes de apagarse)"})
    else:
        out.append({"t": round(t0, 3), "fin_src": None, "tipo": "SIGUE",
                    "nota": f"la voz sigue {after / 100:.2f}s+ despues del corte"})
print(f"== {NAME}: {len(segs)} clips | {sum(o['tipo'] == 'RESTO' for o in out)} restos, "
      f"{sum(o['tipo'] == 'CORTADA' for o in out)} palabras cortadas, {sum(o['tipo'] == 'SIGUE' for o in out)} siguen")
for o in out:
    fix = f"-> terminar en {o['fin_src']:.2f}s de la fuente" if o["fin_src"] else ""
    print(f"  clip en {o['t']:6.2f}s  {o['tipo']:8} {o['nota']} {fix}")
if "--json" in sys.argv:
    json.dump([o for o in out if o["fin_src"]], open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
