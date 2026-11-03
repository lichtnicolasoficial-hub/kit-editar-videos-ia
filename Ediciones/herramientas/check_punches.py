"""Compare the emphasis zooms in the plan with the keyframes present in the project."""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
plan = json.load(open(sys.argv[2], encoding="utf-8"))
segs = d["tracks"][0]["segments"]
for c in plan["timeline"]:
    if "punch_at" not in c["zoom"]:
        continue
    s = min(segs, key=lambda s: abs(s["target_timerange"]["start"] - c["t_start_us"]))
    if abs(s["target_timerange"]["start"] - c["t_start_us"]) > 40_000:
        s = None
    if s is None:
        print(f"clip {c['t_start_us']/1e6:.2f}s: NO ENCONTRADO en el proyecto"); continue
    kl = (s.get("common_keyframes") or [{}])[0].get("keyframe_list", [])
    src = s["source_timerange"]["start"]
    print(f"clip {c['t_start_us']/1e6:6.2f}s plan={c['zoom']} -> keyframes:",
          [(round((k["time_offset"] - src) / 1e6, 3), round(k["values"][0], 3)) for k in kl])
