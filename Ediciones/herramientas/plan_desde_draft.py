"""A plan.json rebuilt from a CapCut project as it is now (hand edits, retocar_proyecto.py), so preview_mixtos.py can show it:
clips with their slow zoom, collage photos, subtitles with their fonts/sizes/scale/line breaks, music steps.
Usage: python plan_desde_draft.py "<project>" <workdir> [<out name>=plan_draft.json]
(the workdir's plan.json lends its colour grade values)
"""
import json, os, sys
from PIL import Image
import texto_capcut as TC

NAME, W = sys.argv[1], os.path.abspath(sys.argv[2])
OUT = os.path.join(W, sys.argv[3] if len(sys.argv) > 3 else "plan_draft.json")
D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
base = json.load(open(os.path.join(W, "plan.json"), encoding="utf-8")) if os.path.exists(os.path.join(W, "plan.json")) else {}
ESTILO = {p.split("/")[0]: k for k, (p, _, _) in TC.ESTILOS.items()}  # CapCut font id -> Persona style


def tt(s):
    return s["target_timerange"]["start"] / 1e6, (s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / 1e6


plan = {"total_us": d["duration"], "timeline": [], "imagenes": [], "subtitles": [], "emphasis": [],
        "estilo_subs": dict(base.get("estilo_subs") or {}), "sombra_subtitulos": base.get("sombra_subtitulos") or {"alpha": 0.65},
        "color": base.get("color"), "sin_color": base.get("sin_color")}
for s in d["tracks"][0]["segments"]:
    m = M[s["material_id"]]
    kf = next((k["keyframe_list"] for k in s.get("common_keyframes") or [] if k["property_type"] == "KFTypeScaleX"), None)
    z = {"from": kf[0]["values"][0], "to": kf[-1]["values"][0]} if kf else {"from": s["clip"]["scale"]["x"], "to": s["clip"]["scale"]["x"]}
    plan["timeline"].append({"src_start_s": s["source_timerange"]["start"] / 1e6, "t_dur_us": s["target_timerange"]["duration"],
                             "path": m["path"], "zoom": z})
plan["cam_A"] = plan["timeline"][0]["path"]
for ti, t in enumerate(d["tracks"]):
    if t["type"] == "video" and ti:
        for s in t["segments"]:
            m = M[s["material_id"]]
            if m.get("type") != "photo":
                continue
            a, b = tt(s)
            w, h = Image.open(m["path"]).size
            plan["imagenes"].append({"path": m["path"], "t": a, "dur": b - a, "x": s["clip"]["transform"]["x"],
                                     "y": s["clip"]["transform"]["y"], "escala": s["clip"]["scale"]["x"], "w": w, "h": h, "nivel": ti})
    elif t["type"] == "text":
        for s in t["segments"]:
            c = json.loads(M[s["material_id"]]["content"])
            a, b = tt(s)
            runs = []
            for st in sorted(c["styles"], key=lambda x: x["range"][0]):
                fid = st["font"]["path"].replace("\\", "/").split("/effect/")[-1].split("/")[0]
                runs.append({"a": st["range"][0], "b": st["range"][1], "estilo": ESTILO.get(fid, "light"), "size": st["size"]})
            plan["subtitles"].append({"text": c["text"], "start": a, "end": b, "runs": runs, "escala": s["clip"]["scale"]["x"],
                                      "y": s["clip"]["transform"]["y"]})
plan["subtitles"].sort(key=lambda x: x["start"])
mus = [(s, M[s["material_id"]]) for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
       if not M[s["material_id"]].get("name", "").endswith("_voz.wav")]
if mus:
    plan["music"] = mus[0][1]["path"]
    plan["music_segments"] = [{"t_start": tt(s)[0], "t_end": tt(s)[1], "src_start": s["source_timerange"]["start"] / 1e6,
                               "volume": s.get("volume", 1.0)} for s, _ in mus]
json.dump(plan, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(OUT, "| clips", len(plan["timeline"]), "| imagenes", len(plan["imagenes"]), "| subtitulos", len(plan["subtitles"]),
      "| musica", os.path.basename(plan.get("music") or "-"))
