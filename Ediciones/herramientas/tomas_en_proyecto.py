"""Swap shots and fill holes INSIDE a CapCut project the user is editing (his project stays the master).

Usage: python tomas_en_proyecto.py <spec.json> [--prueba | --simular <out.json>]
("proyecto" may also be the path of a draft_content.json: chains simulations)
spec.json:
{
  "proyecto": "Resumen Marca Dia 1",
  "rutas": "optional rutas.json {clip: path}",            (otherwise clips are searched on D:)
  "reemplazar": [ {"clip": "CAM1-0972", "t": 0.80,         (a shot of the main track: name + start, +-0.15 s)
                   "nuevas": [["C6057", 31.0, null]],      (clip, in-point s, frames or null = rest of the slot)
                   "zoom": [2.0, 0.52, 0.55]} ],           (optional: scale, centre u, v as fractions of the frame)
  "huecos":     [ {"t": 12.8, "tomas": [["CAM2-5933", 117.5, null]], "zoom": null} ],  (t = any time inside the hole;
                  optional "hasta": s, when the hole runs on into a black screen that must stay;
                  optional "desde": s, to leave the start of the hole empty;
                  optional "como": {"clip": "C6275", "t": 0.0}, his shot to clone instead of a speed-1 one, e.g. to keep
                  the slow motion of the shots around the hole)
  "rangos":     [ {"desde": 96.7, "hasta": 101.9333, "tomas": [["IMG_4838", 1.8, 7], ...]} ]  (all shots between two
                  shot borders -> a run of new shots, frames each; e.g. a fast recap on the beat)
}
- A replacement is a clone of the shot it replaces: same start, length, speed, grade, mute. A hole is filled with clones
  of one of his graded speed-1 shots. Cuts between new shots are on the 30 fps grid; the first new shot starts exactly
  where his previous shot ends and the last ends exactly where his next shot starts (no 1 us overlaps).
- Only the main video track changes. Writes with copiar_proyecto.actualizar (full backup in Ediciones/backups/), adds the
  new files to the media panel and then proves that audio and texts are identical to the backup.
- CapCut must be closed (checked). Measure held shots first with estabilidad.py.
Made from aplicar_tomas_v7.py / aplicar_v11.py of "Resumen Marca Dia 1" (23-10-2026).
"""
import copy, glob, json, os, subprocess, sys, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, actualizar, capcut_cerrado

FPS = 30
spec = json.load(open(sys.argv[1], encoding="utf-8"))
PRUEBA = "--prueba" in sys.argv
NOMBRE = spec["proyecto"]
RUTAS = json.load(open(spec["rutas"], encoding="utf-8")) if spec.get("rutas") else {}
ORIGEN = NOMBRE if os.path.isfile(NOMBRE) else os.path.join(D, NOMBRE, "draft_content.json")  # a draft file: simulation
d = json.load(open(ORIGEN, encoding="utf-8"))
V = next(t for t in d["tracks"] if t["type"] == "video")
st = lambda s: s["target_timerange"]["start"]
en = lambda s: s["target_timerange"]["start"] + s["target_timerange"]["duration"]
nid = lambda: str(uuid.uuid4()).upper()
grid = lambda us: round(round(us * FPS / 1e6) * 1e6 / FPS)
log = []


def indice():
    return {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v
            if isinstance(m, dict) and "id" in m}


def nombre(s):
    return os.path.basename(indice()[s["material_id"]][1].get("path", ""))


def ruta(c):
    if "/" in c or "\\" in c:
        return c.replace("\\", "/")
    if c in RUTAS:
        return RUTAS[c]
    r = glob.glob(f"D:/Marca-D*/**/{c}*.MP4", recursive=True) + glob.glob(f"D:/Por organizar/{c}*.MP4")
    assert r, f"no encuentro {c}"
    return r[0].replace("\\", "/")


MATS = {}


def material(path, base):
    if path not in MATS:
        if path == base["path"]:
            MATS[path] = (base["id"], base["duration"])
        else:
            p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json",
                                           path], capture_output=True, text=True).stdout)
            s0 = p["streams"][0]
            w, h = s0["width"], s0["height"]
            if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in s0.get("side_data_list", [])):
                w, h = h, w  # CapCut keeps the displayed size of rotated phone clips (Dia 30, 23-10-2026)
            m = copy.deepcopy(base)
            m.update({"id": nid(), "path": path, "material_name": os.path.basename(path),
                      "duration": int(float(p["format"]["duration"]) * 1e6), "width": w,
                      "height": h, "local_material_id": "", "unique_id": ""})
            d["materials"]["videos"].append(m)
            MATS[path] = (m["id"], m["duration"])
    return MATS[path]


def clon(base_seg, a, b, mid, src, zoom):
    c = copy.deepcopy(base_seg)
    c["id"], c["material_id"], c["common_keyframes"] = nid(), mid, []
    refs = []
    for r in base_seg["extra_material_refs"]:  # own copies of speed/grade/canvas materials
        k, m = indice()[r]
        m2 = copy.deepcopy(m)
        m2["id"] = nid()
        d["materials"][k].append(m2)
        refs.append(m2["id"])
    c["extra_material_refs"] = refs
    c["target_timerange"] = {"start": a, "duration": b - a}
    c["source_timerange"] = {"start": int(src * 1e6), "duration": int((b - a) * (c.get("speed") or 1.0))}
    zm, u, v = zoom if zoom else (1.0, 0.5, 0.5)
    c["clip"]["scale"] = {"x": zm, "y": zm}
    c["clip"]["transform"] = {"x": round(max(-(zm - 1), min(zm - 1, (0.5 - u) * 2 * zm)), 4),
                              "y": round(max(-(zm - 1), min(zm - 1, (v - 0.5) * 2 * zm)), 4)}
    V["segments"].append(c)
    return c


def llenar(base_seg, a, b, tomas, zoom, nota):
    base_mat = indice()[base_seg["material_id"]][1]
    cur = a
    for j, (clip, src, nf) in enumerate(tomas):
        fin = b if (nf is None or j == len(tomas) - 1) else grid(cur + nf * 1e6 / FPS)
        mid, mdur = material(ruta(clip), base_mat)
        assert int(src * 1e6) + (fin - cur) * (base_seg.get("speed") or 1.0) <= mdur + 2000, f"{clip} {src}: pasa del final"
        clon(base_seg, cur, fin, mid, src, zoom)
        log.append(f"  {cur / 1e6:7.3f}-{fin / 1e6:7.3f}  {clip} {src}   ({nota})")
        cur = fin


for r in spec.get("reemplazar", []):
    s = [x for x in V["segments"] if abs(st(x) / 1e6 - r["t"]) < 0.15 and r["clip"] in nombre(x)]
    assert len(s) == 1, f"reemplazar {r['clip']} en {r['t']}: {len(s)} coincidencias"
    s = s[0]
    V["segments"].remove(s)
    llenar(s, st(s), en(s), r["nuevas"], r.get("zoom"), f"en lugar de {r['clip']}")
for g in spec.get("rangos", []):  # every shot inside [desde, hasta] becomes a run of new shots (Dia 30: 30-cut recap)
    a, b = int(g["desde"] * 1e6), int(g["hasta"] * 1e6)
    dentro = sorted([x for x in V["segments"] if st(x) >= a - 20000 and en(x) <= b + 20000], key=st)
    assert dentro and abs(st(dentro[0]) - a) < 20000 and abs(en(dentro[-1]) - b) < 20000, \
        f"rango {g['desde']}-{g['hasta']}: no empieza y termina en bordes de planos"
    assert all(en(x) == st(y) for x, y in zip(dentro, dentro[1:])), f"rango {g['desde']}-{g['hasta']}: tiene huecos"
    for x in dentro:
        V["segments"].remove(x)
    llenar(dentro[0], st(dentro[0]), en(dentro[-1]), g["tomas"], g.get("zoom"), f"rango, en lugar de {len(dentro)} planos")
base_hueco = next(x for x in sorted(V["segments"], key=st) if (x.get("speed") or 1.0) == 1.0
                  and x["clip"]["scale"]["x"] == 1.0 and "negro" not in nombre(x) and "seedance" not in nombre(x))
for h in spec.get("huecos", []):
    ss = sorted(V["segments"], key=st)
    tu = int(h["t"] * 1e6)
    a = max((en(x) for x in ss if en(x) <= tu), default=0)
    b = min(st(x) for x in ss if st(x) >= tu)
    if "hasta" in h:  # a hole that runs into a black screen (a gap too): fill only up to here
        b = min(b, grid(h["hasta"] * 1e6))
    if "desde" in h:  # 16-11-2026: fill only from here (the start of the hole stays empty, e.g. a shot still missing)
        a = max(a, grid(h["desde"] * 1e6))
    assert b - a > 100000, f"no hay hueco en {h['t']}"
    base = base_hueco
    if "como" in h:  # his shot to clone (speed, grade, mute) instead of a speed-1 one
        cs = [x for x in ss if abs(st(x) / 1e6 - h["como"]["t"]) < 0.15 and h["como"]["clip"] in nombre(x)]
        assert len(cs) == 1, f"como {h['como']}: {len(cs)} coincidencias"
        base = cs[0]
    llenar(base, a, b, h["tomas"], h.get("zoom"), f"hueco, como {nombre(base)} a velocidad {base.get('speed') or 1.0}")

V["segments"].sort(key=st)
ss = V["segments"]
for x, y in zip(ss, ss[1:]):
    assert en(x) <= st(y), f"se pisan en {st(y) / 1e6:.3f}"
huecos = [(round(en(x) / 1e6, 3), round(st(y) / 1e6, 3)) for x, y in zip(ss, ss[1:]) if st(y) > en(x)]
print("\n".join(log))
print(f"pista principal: {len(ss)} planos, huecos que quedan: {huecos}, fin {en(ss[-1]) / 1e6:.2f} s")
if PRUEBA:
    print("prueba ok, nada escrito")
    sys.exit(0)
if "--simular" in sys.argv:  # CapCut open: write the result to a file to preview it (render_tramo.py <file>)
    out = sys.argv[sys.argv.index("--simular") + 1]
    json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    sys.exit(f"simulado en {out}, el proyecto no se tocó")

capcut_cerrado()
bk = actualizar(NOMBRE, d)
meta_p = os.path.join(D, NOMBRE, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
lista = next(x for x in meta["draft_materials"] if x.get("type") == 0)["value"]
ya = {e["file_Path"] for e in lista}
modelo = next(e for e in lista if e.get("metetype") == "video")
for m in d["materials"]["videos"]:
    if m.get("path") and m["path"] not in ya and os.path.exists(m["path"]):
        lista.append(dict(modelo, id=nid().lower(), file_Path=m["path"], extra_info=os.path.basename(m["path"]),
                          duration=m["duration"], width=m["width"], height=m["height"],
                          roughcut_time_range={"duration": m["duration"], "start": 0}))
        ya.add(m["path"])
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))


def firma(p):
    x = json.load(open(p, encoding="utf-8"))
    return [[(s["material_id"], st(s), s["target_timerange"]["duration"], s.get("volume")) for s in t["segments"]]
            for t in x["tracks"] if t["type"] != "video"]


igual = firma(os.path.join(bk, "draft_content.json")) == firma(os.path.join(D, NOMBRE, "draft_content.json"))
print(f"escrito en {NOMBRE} | respaldo: {bk} | audio y textos iguales: {igual}")
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate_draft.py"), NOMBRE],
                   capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-3] if r.stdout else r.stderr[-300:])
