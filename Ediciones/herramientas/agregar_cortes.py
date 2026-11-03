"""Append chosen moments of NEW files at the end of a project's main video track, in the SAME project.

Usage: python agregar_cortes.py "<proyecto>" <lista.json> [--prueba]
lista.json: [{"path": "D:/.../C5970.MP4", "in": 3.0, "out": 6.5, "nota": "..."}, ...] in the order they must appear.
Each new segment is a copy of the track's LAST segment (same import settings as the user's own clips: volume, scale,
colour flags) with a new video material for its file; extra materials are copied with new ids. Segments go one after
another from the current end of the track (no gaps), times on the 30 fps grid, never past the file. The files are also
listed in the media panel (draft_meta_info), like agregar_clips.py. Whole project backed up first (copiar_proyecto.
actualizar). CapCut must be closed. --prueba: checks in memory and prints, writes nothing.
"""
import copy, json, os, subprocess, sys, time, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, actualizar, capcut_cerrado, cargar, uid

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PRUEBA = "--prueba" in sys.argv
nombre, lista = args[0], json.load(open(args[1], encoding="utf-8"))
if not PRUEBA:
    capcut_cerrado()
d = cargar(nombre)
idx = {m["id"]: (c, m) for c, l in d["materials"].items() if isinstance(l, list)
       for m in l if isinstance(m, dict) and "id" in m}
track = next(t for t in d["tracks"] if t["type"] == "video")
base = track["segments"][-1]
bv = idx[base["material_id"]][1]
cw, ch = d["canvas_config"]["width"], d["canvas_config"]["height"]
US, FPS = 1_000_000, 30
fin = max(s["target_timerange"]["start"] + s["target_timerange"]["duration"] for s in track["segments"])


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration:stream=codec_type,width,height:stream_side_data=rotation",
                                   "-of", "json", path], capture_output=True, text=True).stdout)
    v = next(s for s in j["streams"] if s.get("codec_type") == "video")
    rot = next((abs(int(sd.get("rotation", 0))) for sd in v.get("side_data_list", []) if "rotation" in sd), 0)
    w, h = (v["height"], v["width"]) if rot in (90, 270) else (v["width"], v["height"])
    return int(float(j["format"]["duration"]) * US), w, h, any(s.get("codec_type") == "audio" for s in j["streams"])


medios, t = [], fin
for c in lista:
    dur_src, w, h, audio = probe(c["path"])
    a = int(round(round(c["in"] * FPS) / FPS * US))
    b = min(int(round(round(c["out"] * FPS) / FPS * US)), dur_src)
    lid = str(uuid.uuid4())
    v = copy.deepcopy(bv)
    v.update({"id": uid(), "path": c["path"].replace("\\", "/"), "material_name": os.path.basename(c["path"]),
              "duration": dur_src, "width": w, "height": h, "has_audio": audio, "local_material_id": lid,
              "unique_id": uuid.uuid4().hex})
    d["materials"]["videos"].append(v)
    s = copy.deepcopy(base)
    refs = []
    for r in base.get("extra_material_refs", []):
        cat, m = idx[r]
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        d["materials"][cat].append(nm)
        refs.append(nm["id"])
    fit = min(cw / w, ch / h)
    cover = round(max(cw / (w * fit), ch / (h * fit)), 4)
    # cuts go at normal speed even when the copied last segment is in slow motion (source = target duration)
    for r in refs:
        cat, m = next((c, m) for c, l in d["materials"].items() if isinstance(l, list)
                      for m in l if isinstance(m, dict) and m.get("id") == r)
        if cat == "speeds":
            m["speed"] = 1.0
    s.update({"id": uid(), "material_id": v["id"], "extra_material_refs": refs, "common_keyframes": [], "speed": 1.0,
              "source_timerange": {"start": a, "duration": b - a}, "target_timerange": {"start": t, "duration": b - a}})
    s["clip"].update({"scale": {"x": cover, "y": cover}, "transform": {"x": 0.0, "y": 0.0}, "rotation": 0.0})
    track["segments"].append(s)
    medios.append((c["path"], lid, dur_src, w, h))
    t += b - a
d["duration"] = max(d["duration"], t)
print(f"{nombre}: +{len(lista)} cortes desde {fin / US / 60:.2f} min hasta {t / US / 60:.2f} min "
      f"({(t - fin) / US:.1f} s nuevos); {len(track['segments'])} segmentos")
if PRUEBA:
    ids, errs, prev = set(), [], 0
    for cat, l in d["materials"].items():
        if isinstance(l, list):
            for m in l:
                if isinstance(m, dict) and "id" in m:
                    errs += [f"id repetido {m['id']}"] if m["id"] in ids else []
                    ids.add(m["id"])
    for s in track["segments"]:
        if s["target_timerange"]["start"] != prev:
            errs.append(f"hueco/solape en {s['target_timerange']['start']}")
        prev = s["target_timerange"]["start"] + s["target_timerange"]["duration"]
    print("revision en memoria:", errs[:10] or "sin errores")
    sys.exit(0)
print("respaldo:", actualizar(nombre, d))
meta_p = os.path.join(D, nombre, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
NOW = int(time.time() * US)
for grp in meta.get("draft_materials", []):
    if grp.get("type") == 0:
        ya = {x.get("file_Path") for x in grp["value"]}
        for path, lid, dur, w, h in medios:
            p = path.replace("\\", "/")
            if p in ya:
                continue
            ya.add(p)
            grp["value"].append({"ai_group_type": "", "create_time": int(os.path.getmtime(path)), "duration": dur,
                                 "enter_from": 0, "extra_info": os.path.basename(path), "file_Path": p,
                                 "height": h, "id": lid, "import_time": NOW // US, "import_time_ms": NOW,
                                 "item_source": 1, "material_color_tag": "", "md5": "", "metetype": "video",
                                 "roughcut_time_range": {"duration": dur, "start": 0},
                                 "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": w})
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print("listo")
