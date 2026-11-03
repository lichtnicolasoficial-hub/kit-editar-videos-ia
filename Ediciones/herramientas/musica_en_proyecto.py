"""Add music pieces INSIDE a CapCut project the user is editing (his project stays the master), next to his own music.

Usage: python musica_en_proyecto.py <spec.json> [--prueba | --simular <out.json>]
("proyecto" may also be the path of a draft_content.json: chains simulations)
spec.json:
{
  "proyecto": "Dia 30 de 30 v7",
  "molde": "Eye Of The Tiger",          (part of the file name of one of HIS music pieces: its track and its segment
                                          are cloned, so the new pieces look like his: same track, same kind of material)
  "piezas": [ {"path": ".../Clocks.mp3", "t": 54.4667, "src": 11.636, "dur": 1.4, "vol": 0.377,
               "fade_in": 0.15, "fade_out": 0.3} ]
}
- Times go to the 30 fps grid. A piece may not overlap another one on that track (checked).
- Writes with copiar_proyecto.actualizar (full backup in Ediciones/backups/), adds the song to the media panel and then
  proves that video, texts and every audio segment that was there are identical to the backup.
- CapCut must be closed (checked). Level the pieces first against his voice (voice 8-10 dB over the music).
Made for "Dia 30 de 30 v7" (24-10-2026): Clocks under the lesson, stopping on its black screens.
"""
import copy, json, os, subprocess, sys, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, actualizar, capcut_cerrado

FPS = 30
spec = json.load(open(sys.argv[1], encoding="utf-8"))
PRUEBA = "--prueba" in sys.argv
NOMBRE = spec["proyecto"]
ORIGEN = NOMBRE if os.path.isfile(NOMBRE) else os.path.join(D, NOMBRE, "draft_content.json")  # a draft file: simulation
d = json.load(open(ORIGEN, encoding="utf-8"))
st = lambda s: s["target_timerange"]["start"]
en = lambda s: s["target_timerange"]["start"] + s["target_timerange"]["duration"]
nid = lambda: str(uuid.uuid4()).upper()
grid = lambda sec: round(round(sec * FPS) * 1e6 / FPS)


def indice():
    return {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v
            if isinstance(m, dict) and "id" in m}


I = indice()
pista, molde = next((t, s) for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
                    if spec["molde"] in I[s["material_id"]][1].get("path", ""))
mat_molde = I[molde["material_id"]][1]
MATS, log, nuevos = {}, [], []


def material(path):
    if path not in MATS:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                   capture_output=True, text=True).stdout.strip())
        m = copy.deepcopy(mat_molde)
        m.update({"id": nid(), "path": path, "name": os.path.basename(path), "duration": int(dur * 1e6),
                  "music_id": str(uuid.uuid4()), "local_material_id": str(uuid.uuid4()), "unique_id": "", "wave_points": []})
        d["materials"]["audios"].append(m)
        MATS[path] = m
    return MATS[path]


for p in spec["piezas"]:
    a, b = grid(p["t"]), grid(p["t"] + p["dur"])
    m = material(p["path"])
    assert int(p["src"] * 1e6) + (b - a) <= m["duration"], f"{p['t']}: pasa del final de la canción"
    c = copy.deepcopy(molde)
    c.update({"id": nid(), "material_id": m["id"], "volume": p["vol"], "last_nonzero_volume": p["vol"],
              "target_timerange": {"start": a, "duration": b - a},
              "source_timerange": {"start": int(p["src"] * 1e6), "duration": b - a}})
    refs = []
    for r in molde["extra_material_refs"]:  # own copies of speed/fades/beats... ; fades set per piece
        k, x = I[r]
        if k == "vocal_beautifys" and x.get("production_path"):  # his "Mejorar voz" copy is the molde's sound (efectos_ajenos.py)
            continue
        x2 = copy.deepcopy(x)
        x2["id"] = nid()
        if k == "audio_fades":
            x2["fade_in_duration"] = int(p.get("fade_in", 0) * 1e6)
            x2["fade_out_duration"] = int(p.get("fade_out", 0) * 1e6)
        d["materials"][k].append(x2)
        refs.append(x2["id"])
    c["extra_material_refs"] = refs
    pista["segments"].append(c)
    nuevos.append(c["id"])
    log.append(f"  {a / 1e6:7.3f}-{b / 1e6:7.3f}  {os.path.basename(p['path'])[:40]}  src {p['src']:.3f}  vol {p['vol']}  "
               f"fundidos {p.get('fade_in', 0)}/{p.get('fade_out', 0)}")
pista["segments"].sort(key=st)
ss = pista["segments"]
for x, y in zip(ss, ss[1:]):
    assert en(x) <= st(y), f"se pisan en {st(y) / 1e6:.3f}"
print("\n".join(log))
print(f"pista de música: {len(ss)} pedazos")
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
for lista in (x["value"] for x in meta["draft_materials"] if isinstance(x.get("value"), list)):
    modelo = next((e for e in lista if e.get("file_Path") == mat_molde["path"]), None)
    if modelo:
        ya = {e["file_Path"] for e in lista}
        for m in MATS.values():
            if m["path"] not in ya:
                lista.append(dict(modelo, id=m["local_material_id"], file_Path=m["path"], extra_info=m["name"],
                                  duration=m["duration"], roughcut_time_range={"duration": m["duration"], "start": 0}))
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))


def firma(path):
    x = json.load(open(path, encoding="utf-8"))
    return [[(s["material_id"], st(s), s["target_timerange"]["duration"], s.get("volume"))
             for s in t["segments"] if s["id"] not in nuevos] for t in x["tracks"]]


igual = firma(os.path.join(bk, "draft_content.json")) == firma(os.path.join(D, NOMBRE, "draft_content.json"))
print(f"escrito en {NOMBRE} | respaldo: {bk} | todo lo demás igual: {igual}")
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate_draft.py"), NOMBRE],
                   capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-3] if r.stdout else r.stderr[-300:])
