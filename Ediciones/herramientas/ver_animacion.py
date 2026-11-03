"""Show how CapCut stores given animations (and the segment they belong to). Usage: ver_animacion.py "<name>" ["<name>" ...]"""
import glob, json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
wanted = set(sys.argv[1:])
found = set()
for f in glob.glob(os.path.join(D, "*", "draft_content.json")):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    mats = {m["id"]: m for m in d["materials"].get("material_animations", [])}
    for t in d["tracks"]:
        for s in t["segments"]:
            for r in s.get("extra_material_refs", []):
                m = mats.get(r)
                if not m:
                    continue
                for an in m.get("animations", []):
                    if an.get("name") in wanted and an["name"] not in found:
                        found.add(an["name"])
                        print(f"== {an['name']}  ({os.path.basename(os.path.dirname(f))}, pista {t['type']}, "
                              f"segmento {s['target_timerange']['duration']/1e6:.2f}s)")
                        print("   material:", json.dumps({k: v for k, v in m.items() if k != "animations"}, ensure_ascii=False))
                        print("   animacion:", json.dumps(an, ensure_ascii=False))
print("faltan:", wanted - found)
