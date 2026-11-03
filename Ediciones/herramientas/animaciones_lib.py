"""Save the full definition of every CapCut animation found in the user's projects -> estilo/animaciones.json.

The generator copies these verbatim into new projects (they point to effect files already in CapCut's cache).
"""
import glob, json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
lib = {}
for f in glob.glob(os.path.join(D, "*", "draft_content.json")):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    for m in d["materials"].get("material_animations", []):
        for an in m.get("animations", []):
            if an.get("name") and an["name"] not in lib and os.path.exists(an.get("path", "")):
                lib[an["name"]] = an
json.dump(lib, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(lib)} animaciones:", ", ".join(f"{k} ({v['type']}, {v['material_type']})" for k, v in lib.items()))
