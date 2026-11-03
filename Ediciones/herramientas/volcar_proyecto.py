"""Dump every track/segment of a CapCut project (timing, source, scale/position, volume, effects, animations, text).

Usage: python volcar_proyecto.py "<project>" [out.json]
Used to see exactly what the user changed by hand (compare with the generated plan or another dump).
"""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
M = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
rows = []
for ti, t in enumerate(d["tracks"]):
    for s in t["segments"]:
        k, m = M.get(s["material_id"], ("?", {}))
        tr, src = s["target_timerange"], s.get("source_timerange") or {}
        r = {"track": ti, "type": t["type"], "flag": t.get("flag"), "cat": k, "t": round(tr["start"] / 1e6, 3),
             "dur": round(tr["duration"] / 1e6, 3), "src": round(src.get("start", 0) / 1e6, 3) if src else None,
             "name": m.get("material_name") or m.get("name") or os.path.basename(m.get("path", "") or ""),
             "vol": round(s.get("volume", 1), 3), "speed": s.get("speed")}
        clip = s.get("clip") or {}
        if clip:
            r["scale"] = round(clip.get("scale", {}).get("x", 1), 4)
            r["pos"] = [round(clip.get("transform", {}).get("x", 0), 4), round(clip.get("transform", {}).get("y", 0), 4)]
            if clip.get("rotation"):
                r["rot"] = clip["rotation"]
            if clip.get("alpha", 1) != 1:
                r["alpha"] = clip["alpha"]
        if k == "texts":
            try:
                c = json.loads(m.get("content", "{}"))
                r["text"] = c.get("text")
                st = (c.get("styles") or [{}])[0]
                r["font"] = (st.get("font") or {}).get("path", "").split("/")[-1]
                r["size"] = st.get("size")
                r["color"] = (st.get("fill") or {}).get("content", {}).get("solid", {}).get("color")
            except Exception:
                pass
        if k in ("effects", "video_effects"):
            r["effect"] = m.get("name")
        extras = []
        for ref in s.get("extra_material_refs", []):
            if ref not in M:
                continue
            rk, rm = M[ref]
            if rk == "material_animations":
                for a in rm.get("animations") or []:
                    extras.append(f"anim:{a.get('name')}({a.get('type')},{round(a.get('duration', 0) / 1e6, 2)}s)")
            elif rk in ("audio_fades",):
                extras.append(f"fade:{round(rm.get('fade_in_duration', 0) / 1e6, 2)}/{round(rm.get('fade_out_duration', 0) / 1e6, 2)}")
            elif rk in ("effects", "video_effects", "filters", "transitions", "hsl", "color_curves", "adjusts"):
                nm = rm.get("name") or ""
                if rk == "hsl" and not any(v for kk, v in rm.items() if isinstance(v, (int, float)) and kk not in ("hsl_color_type",)):
                    continue
                if rk == "effects" and not nm:
                    continue
                extras.append(f"{rk}:{nm}")
        if extras:
            r["extras"] = extras
        kfs = s.get("common_keyframes") or []
        if kfs:
            r["keyframes"] = [(kf.get("property_type"), [round(p["values"][0], 3) for p in kf["keyframe_list"]]) for kf in kfs]
        rows.append(r)
print(f"canvas {d['canvas_config']} dur {d['duration'] / 1e6:.2f}s | tracks {[t['type'] for t in d['tracks']]}")
for r in rows:
    if r["cat"] == "texts":
        continue
    print({k: v for k, v in r.items() if v not in (None, [], "")})
texts = [r for r in rows if r["cat"] == "texts"]
print(f"TEXTOS ({len(texts)}):", " | ".join(f"{r['t']:.2f} {r.get('text')}" for r in texts))
if len(sys.argv) > 2:
    json.dump(rows, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
