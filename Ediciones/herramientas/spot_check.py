"""Spot-check a generated project: first coloured subtitle, the hook title and one emphasis zoom."""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
texts = {m["id"]: m for m in d["materials"]["texts"]}
shown = 0
for t in (x for x in d["tracks"] if x["type"] == "text"):
    for s in t["segments"]:
        c = json.loads(texts[s["material_id"]]["content"])
        if len(c["styles"]) > 1 and shown < 2:
            print(f"t={s['target_timerange']['start']/1e6:.2f} escala={s['clip']['scale']['x']:.2f} y={s['clip']['transform']['y']}")
            print("  texto:", c["text"])
            print("  rangos:", [(st["range"], st["fill"]["content"]["solid"]["color"]) for st in c["styles"]])
            shown += 1
v = d["tracks"][0]["segments"]
for s in v:
    kl = (s.get("common_keyframes") or [{}])[0].get("keyframe_list", [])
    if len(kl) >= 3:
        src = s["source_timerange"]["start"]
        print(f"zoom con enfasis en clip t={s['target_timerange']['start']/1e6:.2f}s:",
              [(round((k['time_offset'] - src) / 1e6, 3), k['values'][0]) for k in kl], "| escala clip", s["clip"]["scale"])
        break
