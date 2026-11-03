"""Cut each whole clip of a project's main video track down to its chosen moment(s), in the SAME project.

Usage: python aplicar_cortes.py "<proyecto>" <decisiones.json> [<decisiones.json> ...] [--prueba]
Each decisions file is a list of {"clip": "CAM1-0945", "cortes": [{"in": s, "out": s, "nota": ...}], "descartar": null|motivo}.
"clip" is matched with the start of the video file name (CAM1-0945_...MP4).
- Only segments that are still the WHOLE clip (source starts at 0 and lasts the whole file) are touched: anything the
  user already cut by hand stays as it is.
- First cut: trims that segment. More cuts: copies of the segment (and its video/extra materials) right after it.
- "descartar": the segment and its materials leave the project; listed in <decisiones dir>/descartados_aplicados.json.
- Times snap to the 30 fps grid and never pass the real file length; the track stays contiguous (no gaps).
Writes with copiar_proyecto.actualizar (whole project folder backed up to Ediciones/backups first). CapCut closed.
--prueba: only prints what it would do.
"""
import copy, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import actualizar, capcut_cerrado, cargar, uid

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PRUEBA = "--prueba" in sys.argv
nombre, files = args[0], args[1:]
dec = {}
for f in files:
    for x in json.load(open(f, encoding="utf-8")):
        dec[x["clip"]] = x
if not PRUEBA:
    capcut_cerrado()
d = cargar(nombre)
tracks = [t for t in d["tracks"] if t["type"] == "video"]
track = tracks[0]
mats, where = {}, {}
for cat, lst in d["materials"].items():
    if isinstance(lst, list):
        for m in lst:
            if isinstance(m, dict) and "id" in m:
                mats[m["id"]] = m
                where[m["id"]] = cat
US = 1_000_000


def q(t):
    """seconds -> microseconds on CapCut's 30 fps grid"""
    return int(round(round(t * 30) / 30 * US))


def copia(seg):
    s = copy.deepcopy(seg)
    s["id"] = uid()
    v = copy.deepcopy(mats[seg["material_id"]])
    v["id"] = uid()
    d["materials"][where[seg["material_id"]]].append(v)
    mats[v["id"]], where[v["id"]] = v, where[seg["material_id"]]
    s["material_id"] = v["id"]
    refs = []
    for r in seg.get("extra_material_refs", []):
        m = copy.deepcopy(mats[r])
        m["id"] = uid()
        d["materials"][where[r]].append(m)
        mats[m["id"]], where[m["id"]] = m, where[r]
        refs.append(m["id"])
    s["extra_material_refs"] = refs
    return s


nuevos, quitados, hechos, intactos, aplicados = [], [], 0, 0, set()
for seg in track["segments"]:
    v = mats[seg["material_id"]]
    clip = os.path.basename(v["path"]).split("_")[0]
    src = seg["source_timerange"]
    entero = src["start"] < 20_000 and abs(src["duration"] - v["duration"]) < 70_000
    x = dec.get(clip)
    if not x or not entero:
        intactos += 1
        nuevos.append(seg)
        continue
    aplicados.add(clip)
    if x.get("descartar") or not x.get("cortes"):
        quitados.append({"clip": clip, "path": v["path"], "motivo": x.get("descartar")})
        for r in [seg["material_id"]] + seg.get("extra_material_refs", []):
            lst = d["materials"][where[r]]
            lst[:] = [m for m in lst if m.get("id") != r]
        continue
    for k, c in enumerate(sorted(x["cortes"], key=lambda c: c["in"])):
        s = seg if k == 0 else copia(seg)
        a = max(0, q(c["in"]))
        b = min(q(c["out"]), v["duration"])
        sp = s.get("speed") or 1.0
        s["source_timerange"] = {"start": a, "duration": b - a}
        s["target_timerange"] = {"start": 0, "duration": int(round((b - a) / sp))}
        nuevos.append(s)
    hechos += 1

t = 0
for s in nuevos:
    s["target_timerange"]["start"] = t
    t += s["target_timerange"]["duration"]
track["segments"] = nuevos
d["duration"] = max([t] + [s["target_timerange"]["start"] + s["target_timerange"]["duration"]
                            for tt in d["tracks"] if tt is not track for s in tt["segments"]])
print(f"{nombre}: {hechos} clips cortados, {len(quitados)} quitados, {intactos} segmentos sin tocar; "
      f"{len(nuevos)} segmentos, {t / US / 60:.1f} min")
faltan = [c for c in dec if c not in aplicados]
if faltan:
    print("decisiones sin segmento entero en el proyecto (ya cortados a mano o no están):", " ".join(faltan[:40]))
if PRUEBA:
    # in-memory structural check of the result (same checks as validate_draft for this track)
    ids, errs = {}, []
    for cat, lst in d["materials"].items():
        if isinstance(lst, list):
            for m in lst:
                if isinstance(m, dict) and "id" in m:
                    errs += [f"id repetido {m['id']}"] if m["id"] in ids else []
                    ids[m["id"]] = m
    fin = 0
    for s in track["segments"]:
        tr, sr = s["target_timerange"], s["source_timerange"]
        if tr["start"] != fin: errs.append(f"hueco o solape en {tr['start']}")
        fin = tr["start"] + tr["duration"]
        if s["material_id"] not in ids: errs.append("material faltante")
        errs += [f"ref faltante {r}" for r in s["extra_material_refs"] if r not in ids]
        if sr["start"] + sr["duration"] > ids[s["material_id"]]["duration"]: errs.append("fuera del archivo")
        if sr["duration"] <= 0: errs.append("duracion <= 0")
    print("revision en memoria:", "sin errores" if not errs else errs[:10])
    sys.exit(0)
bk = actualizar(nombre, d)
print("respaldo:", bk)
out = os.path.join(os.path.dirname(os.path.abspath(files[0])), "descartados_aplicados.json")
prev = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else []
json.dump(prev + quitados, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("descartados en", out)
