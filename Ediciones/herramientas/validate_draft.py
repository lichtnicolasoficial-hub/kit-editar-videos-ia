"""Structural checks on a generated CapCut project. Usage: python validate_draft.py "<project name>" """
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
F = os.path.join(D, sys.argv[1])
d = json.load(open(os.path.join(F, "draft_content.json"), encoding="utf-8"))

mats, dups = {}, 0
for cat, lst in d["materials"].items():
    if isinstance(lst, list):
        for m in lst:
            if isinstance(m, dict) and "id" in m:
                dups += m["id"] in mats
                mats[m["id"]] = (cat, m)

errs, seg_ids = [], set()
for ti, track in enumerate(d["tracks"]):
    prev_end = -1
    for s in track["segments"]:
        if s["id"] in seg_ids:
            errs.append(f"segmento duplicado {s['id']}")
        seg_ids.add(s["id"])
        if s["material_id"] not in mats:
            errs.append(f"pista {ti}: material faltante")
        for ref in s.get("extra_material_refs", []):
            if ref not in mats:
                errs.append(f"pista {ti}: referencia faltante {ref}")
        start, dur = s["target_timerange"]["start"], s["target_timerange"]["duration"]
        if dur <= 0:
            errs.append(f"pista {ti}: duracion <= 0")
        if start < prev_end:
            errs.append(f"pista {ti}: solapamiento en {start / 1e6:.2f}s")
        prev_end = start + dur
        src = s.get("source_timerange")
        if src:
            mat = mats[s["material_id"]][1]
            if src["start"] < 0 or src["start"] + src["duration"] > mat["duration"]:
                errs.append(f"pista {ti}: fuera del archivo {mat.get('name') or mat.get('material_name')} {src}")
            if not os.path.exists(mat["path"]):
                errs.append(f"no existe {mat['path']}")

# the main track: the video one, or the voice when the project is audio only (cortar_voz.py on a voice note)
video = d["tracks"][0]["segments"] or next((t["segments"] for t in d["tracks"] if t["segments"]), [])
holes = [b["target_timerange"]["start"] for a, b in zip(video, video[1:])
         if a["target_timerange"]["start"] + a["target_timerange"]["duration"] != b["target_timerange"]["start"]]
end = video[-1]["target_timerange"]["start"] + video[-1]["target_timerange"]["duration"] if video else 0
print(f"materiales: {len(mats)} | ids duplicados: {dups} | huecos en video: {holes[:5]} | fin video {end} vs duracion {d['duration']}")
# 03-12-2026 (reel promo del Vlog 1): CapCut ABRE la copia de Timelines\<main_timeline_id>\. Un script que escribió solo
# la de arriba hizo que el proyecto abriera sin el color, los velos ni el cierre; este control lo habría visto.
_pj = os.path.join(F, "Timelines", "project.json")
if os.path.isfile(_pj):
    _tl = json.load(open(_pj, encoding="utf-8"))["main_timeline_id"]
    _copia = os.path.join(F, "Timelines", _tl, "draft_content.json")
    if d.get("id") != _tl:
        errs.append(f"draft_content.id ({d.get('id')}) distinto de main_timeline_id ({_tl}): no abre")
    if not os.path.isfile(_copia):
        errs.append(f"falta la copia que abre CapCut: Timelines\\{_tl}\\draft_content.json")
    elif json.load(open(_copia, encoding="utf-8")) != d:
        errs.append(f"la copia que abre CapCut (Timelines\\{_tl}\\draft_content.json) es DISTINTA de draft_content.json")
print("ERRORES:", errs[:20] if errs else "ninguno")

root = json.load(open(os.path.join(D, "root_meta_info.json"), encoding="utf-8"))
print("indice: primero =", root["all_draft_store"][0]["draft_name"], "| proyectos:", len(root["all_draft_store"]), "| draft_ids:", root["draft_ids"])
for f in ("draft_meta_info.json", os.path.join("Timelines", "project.json"), "timeline_layout.json"):
    json.load(open(os.path.join(F, f), encoding="utf-8"))
print("auxiliares OK | Timelines:", os.listdir(os.path.join(F, "Timelines")))
__import__("plataforma").espejo_mac(F)
