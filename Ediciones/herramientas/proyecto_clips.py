"""New CapCut project with a list of clips (whole, or a range of each) one after another on the main track.

Usage: python proyecto_clips.py "<origen>" "<nuevo>" <lista.json> [--prueba]
lista.json: [{"path": "D:/.../clip.MP4", "in": 3.0, "out": 7.5}, {"path": "..."} (whole clip), ...] in timeline order.
The new project takes the settings of "<origen>" (canvas, fps, import settings of its first video segment) but none of
its clips: every segment is a copy of that first segment with a new video material and new extra materials. Clips keep
their own audio (volume 1.0) and are fitted to the canvas (scale 1.0, as CapCut imports). The files are listed in the
media panel. Uses copiar_proyecto.copiar (root_meta_info backed up). CapCut must be closed. --prueba: checks only.
"""
import copy, json, os, subprocess, sys, time, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, capcut_cerrado, cargar, copiar, uid

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PRUEBA = "--prueba" in sys.argv
origen, nuevo, lista = args[0], args[1], json.load(open(args[2], encoding="utf-8"))
if not PRUEBA:
    capcut_cerrado()
if os.path.exists(os.path.join(D, nuevo)):
    sys.exit(f"ya existe un proyecto llamado {nuevo}")
src = cargar(origen)
idx = {m["id"]: (c, m) for c, l in src["materials"].items() if isinstance(l, list)
       for m in l if isinstance(m, dict) and "id" in m}
vtrack = next(t for t in src["tracks"] if t["type"] == "video" and t["segments"])
base = vtrack["segments"][0]
bv = idx[base["material_id"]][1]
US, FPS = 1_000_000, 30

d = copy.deepcopy(src)
for c, l in d["materials"].items():
    if isinstance(l, list):
        l.clear()
for k, l in (d.get("keyframes") or {}).items():
    if isinstance(l, list):
        l.clear()
track = {k: copy.deepcopy(v) for k, v in vtrack.items() if k != "segments"}
track.update({"id": uid(), "segments": []})
d["tracks"] = [track]


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration:stream=codec_type,width,height:stream_side_data=rotation",
                                   "-of", "json", path], capture_output=True, text=True).stdout)
    v = next(s for s in j["streams"] if s.get("codec_type") == "video")
    rot = next((abs(int(sd.get("rotation", 0))) for sd in v.get("side_data_list", []) if "rotation" in sd), 0)
    w, h = (v["height"], v["width"]) if rot in (90, 270) else (v["width"], v["height"])
    return int(float(j["format"]["duration"]) * US), w, h, any(s.get("codec_type") == "audio" for s in j["streams"])


medios, vistos, t = [], {}, 0
for c in lista:
    dur_src, w, h, audio = probe(c["path"])
    a = int(round(round(c.get("in", 0) * FPS) / FPS * US))
    b = min(int(round(round(c["out"] * FPS) / FPS * US)), dur_src) if "out" in c else dur_src
    lid = vistos.get(c["path"]) or str(uuid.uuid4())
    vm = copy.deepcopy(bv)
    vm.update({"id": uid(), "path": c["path"].replace("\\", "/"), "material_name": os.path.basename(c["path"]),
               "duration": dur_src, "width": w, "height": h, "has_audio": audio, "local_material_id": lid,
               "unique_id": uuid.uuid4().hex})
    d["materials"]["videos"].append(vm)
    refs = []
    for r in base.get("extra_material_refs", []):
        cat, m = idx[r]
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        if cat == "material_animations":
            nm["animations"] = []
        d["materials"][cat].append(nm)
        refs.append(nm["id"])
    s = copy.deepcopy(base)
    s.update({"id": uid(), "material_id": vm["id"], "extra_material_refs": refs, "common_keyframes": [],
              "keyframe_refs": [], "volume": 1.0, "last_nonzero_volume": 1.0,
              "source_timerange": {"start": a, "duration": b - a}, "target_timerange": {"start": t, "duration": b - a}})
    s["clip"].update({"scale": {"x": 1.0, "y": 1.0}, "transform": {"x": 0.0, "y": 0.0}, "rotation": 0.0})
    track["segments"].append(s)
    if c["path"] not in vistos:
        vistos[c["path"]] = lid
        medios.append((c["path"], lid, dur_src, w, h))
    t += b - a
d["duration"] = t
print(f"{nuevo}: {len(track['segments'])} segmentos, {len(medios)} archivos, {t / US / 60:.1f} min")
if PRUEBA:
    ids, errs, prev = set(), [], 0
    for cat, l in d["materials"].items():
        if isinstance(l, list):
            for m in l:
                errs += [f"id repetido {m['id']}"] if m["id"] in ids else []
                ids.add(m["id"])
    for s in track["segments"]:
        errs += [f"hueco en {s['target_timerange']['start']}"] if s["target_timerange"]["start"] != prev else []
        errs += [f"ref faltante en {s['id']}" for r in [s["material_id"]] + s["extra_material_refs"] if r not in ids]
        prev = s["target_timerange"]["start"] + s["target_timerange"]["duration"]
    print("revision en memoria:", errs[:10] or "sin errores")
    sys.exit(0)
copiar(origen, nuevo, d)
meta_p = os.path.join(D, nuevo, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
NOW = int(time.time() * US)
for grp in meta.get("draft_materials", []):
    if grp.get("type") == 0:
        grp["value"] = [{"ai_group_type": "", "create_time": int(os.path.getmtime(p)), "duration": du, "enter_from": 0,
                         "extra_info": os.path.basename(p), "file_Path": p.replace("\\", "/"), "height": h, "id": lid,
                         "import_time": NOW // US, "import_time_ms": NOW, "item_source": 1, "material_color_tag": "",
                         "md5": "", "metetype": "video", "roughcut_time_range": {"duration": du, "start": 0},
                         "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": w}
                        for p, lid, du, w, h in medios]
    elif isinstance(grp.get("value"), list):
        grp["value"] = []
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print("listo:", nuevo)
