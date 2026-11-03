"""Copy a CapCut project to a new one and add video clips and audio clips at given times (the original is never modified).

Usage: python agregar_clips.py <spec.json>
spec: {"origen": "1016 v3", "nuevo": "1016 v4",   # "nuevo" equal to "origen" (or left out) = write into the SAME project
                                                    # (backup first in Ediciones\backups) - user rule since 17-10-2026
       "videos": [{"path": "...mp4", "t": 0.0, "dur": 4.0, "src": 0.0, "reemplazar": false}],  # main video track, muted,
                                                    # no colour grade; "reemplazar": true removes main-track clips it overlaps
       "audios": [{"path": "...wav", "t": 0.0, "dur": 4.0, "src": 0.0, "vol": 1.0, "pista": "abuela"}]}  # each on a new
                                                    # audio track; audios with the same "pista" share one
Made for the Marca short (16-10-2026): AI clips per shot on top of the user's narration project. Video segments are cloned
from the reel template (build_draft's TEMPLATE) without its zoom keyframes or colour grade (generated animation keeps its
own look); audio segments are cloned from the project's own audio. Clips fill the canvas (cover). CapCut must be closed.
"""
import copy, json, os, shutil, subprocess, sys, time, uuid

from copiar_proyecto import D, actualizar, cargar, capcut_cerrado, copiar, uid

TEMPLATE = "1004 (2)"
FPS = 30


def us(t):  # seconds -> microseconds on the 30 fps grid, as CapCut keeps segment bounds
    return round(round(t * FPS) * 1e6 / FPS)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                          "-of", "json", path], capture_output=True, text=True).stdout
    j = json.loads(out)
    st = next((s for s in j.get("streams", []) if s.get("width")), {})
    return int(float(j["format"]["duration"]) * 1e6), st.get("width"), st.get("height")


def indice(p):
    return {m["id"]: (c, m) for c, l in p["materials"].items() if isinstance(l, list)
            for m in l if isinstance(m, dict) and "id" in m}


spec = json.load(open(sys.argv[1], encoding="utf-8"))
spec.setdefault("nuevo", spec["origen"])
MISMO = spec["nuevo"] == spec["origen"]
capcut_cerrado()
d = cargar(spec["origen"])
MAT = d["materials"]
tpl = cargar(TEMPLATE)
T_IDX, D_IDX = indice(tpl), indice(d)
T_VSEG = tpl["tracks"][0]["segments"][0]
nuevos_medios = []  # (path, local id) for draft_meta_info


def add_mat(cat, m):
    MAT.setdefault(cat, []).append(m)
    return m["id"]


def clonar_refs(seg, idx, drop):
    refs = []
    for r in seg.get("extra_material_refs", []):
        cat, m = idx[r]
        if cat in drop:
            continue
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        if cat == "material_animations":
            nm["animations"] = []
        refs.append(add_mat(cat, nm))
    return refs


def pista(kind, base):
    t = copy.deepcopy({k: v for k, v in base.items() if k != "segments"})
    t.update({"id": uid(), "segments": []})
    d["tracks"].append(t)
    return t


# ---------------------------------------------------------------- video: the project's empty main track if it has one
cw, ch = d["canvas_config"]["width"], d["canvas_config"]["height"]
if spec.get("videos"):
    vt = next((t for t in d["tracks"] if t["type"] == "video" and t.get("flag", 0) == 0), None)
    if vt is None:
        vt = {k: v for k, v in tpl["tracks"][0].items() if k != "segments"}
        vt.update({"id": uid(), "segments": []})
        d["tracks"].insert(0, vt)  # main track first; existing segments keep their own render index
    for v in spec["videos"]:
        dur_src, w, h = probe(v["path"])
        lid = str(uuid.uuid4())
        vm = copy.deepcopy(T_IDX[T_VSEG["material_id"]][1])
        vm.update({"id": uid(), "path": v["path"].replace("\\", "/"), "material_name": os.path.basename(v["path"]),
                   "duration": dur_src, "width": w, "height": h, "local_material_id": lid, "has_sound_separated": False})
        add_mat("videos", vm)
        nuevos_medios.append((v["path"], lid, dur_src, w, h, "video"))
        fit = min(cw / w, ch / h)
        cover = round(max(cw / (w * fit), ch / (h * fit)), 4)
        t0, t1 = us(v["t"]), us(v["t"] + v["dur"])
        t1 = min(t1, t0 + round(int((dur_src - int(v.get("src", 0) * 1e6)) * FPS / 1e6) * 1e6 / FPS))  # never past the file
        if v.get("reemplazar"):
            vt["segments"] = [s for s in vt["segments"] if s["target_timerange"]["start"] >= t1
                              or s["target_timerange"]["start"] + s["target_timerange"]["duration"] <= t0]
        seg = copy.deepcopy(T_VSEG)
        seg.update({"id": uid(), "material_id": vm["id"], "volume": 0.0, "last_nonzero_volume": 1.0,
                    "source_timerange": {"start": int(v.get("src", 0) * 1e6), "duration": t1 - t0},
                    "target_timerange": {"start": t0, "duration": t1 - t0},
                    "extra_material_refs": clonar_refs(T_VSEG, T_IDX, ("loudnesses", "audio_fades", "effects", "hsl",
                                                                        "color_curves")),
                    "common_keyframes": [], "render_index": 0, "track_render_index": d["tracks"].index(vt)})
        seg["clip"].update({"scale": {"x": cover, "y": cover}, "transform": {"x": 0.0, "y": 0.0}, "rotation": 0.0})
        vt["segments"].append(seg)
        vt["segments"].sort(key=lambda s: s["target_timerange"]["start"])

# ---------------------------------------------------------------- audio: shape cloned from the project's own audio
if spec.get("audios"):
    a_track0 = next(t for t in d["tracks"] if t["type"] == "audio" and t["segments"])
    a_seg0 = a_track0["segments"][0]
    a_mat0 = D_IDX[a_seg0["material_id"]][1]
    por_pista = {}
    for a in spec["audios"]:
        dur_src, _, _ = probe(a["path"])
        lid = str(uuid.uuid4())
        am = copy.deepcopy(a_mat0)
        am.update({"id": uid(), "path": a["path"].replace("\\", "/"), "name": os.path.basename(a["path"]),
                   "duration": dur_src})  # local_material_id stays as in the project's own audio (empty for imports)
        add_mat("audios", am)
        nuevos_medios.append((a["path"], lid, dur_src, 0, 0, "music"))
        clave = a.get("pista")  # audios with the same "pista" share one new track (e.g. one per character)
        if clave and clave in por_pista:
            at = por_pista[clave]
        else:
            at = pista("audio", a_track0)
            if clave:
                por_pista[clave] = at
        t0, t1 = us(a["t"]), us(a["t"] + a["dur"])
        t1 = min(t1, t0 + round(int((dur_src - int(a.get("src", 0) * 1e6)) * FPS / 1e6) * 1e6 / FPS))  # never past the file
        seg = copy.deepcopy(a_seg0)
        seg.update({"id": uid(), "material_id": am["id"], "volume": a.get("vol", 1.0), "last_nonzero_volume": 1.0,
                    "source_timerange": {"start": int(a.get("src", 0) * 1e6), "duration": t1 - t0},
                    "target_timerange": {"start": t0, "duration": t1 - t0},
                    "extra_material_refs": clonar_refs(a_seg0, D_IDX, ("audio_fades",)),
                    "track_render_index": d["tracks"].index(at)})
        at["segments"].append(seg)
        at["segments"].sort(key=lambda s: s["target_timerange"]["start"])

d["duration"] = max(d["duration"], max((s["target_timerange"]["start"] + s["target_timerange"]["duration"]
                                        for t in d["tracks"] for s in t["segments"]), default=0))
if MISMO:
    print("respaldo:", actualizar(spec["origen"], d))
else:
    copiar(spec["origen"], spec["nuevo"], d)

# ---------------------------------------------------------------- media panel: list the new files as imported media
meta_p = os.path.join(D, spec["nuevo"], "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
NOW = int(time.time() * 1e6)
for grp in meta.get("draft_materials", []):
    if grp.get("type") == 0:
        for path, lid, dur, w, h, kind in nuevos_medios:
            grp["value"].append({"ai_group_type": "", "create_time": int(os.path.getmtime(path)), "duration": dur,
                                 "enter_from": 0, "extra_info": os.path.basename(path),
                                 "file_Path": path.replace("\\", "/"), "height": h or 0, "id": lid,
                                 "import_time": NOW // 1_000_000, "import_time_ms": NOW, "item_source": 1,
                                 "material_color_tag": "", "md5": "", "metetype": kind,
                                 "roughcut_time_range": {"duration": dur, "start": 0},
                                 "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": w or 0})
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"listo: {spec['nuevo']} ({len(spec.get('videos', []))} videos, {len(spec.get('audios', []))} audios)")
