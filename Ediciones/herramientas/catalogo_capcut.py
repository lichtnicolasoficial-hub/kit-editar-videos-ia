"""Catalogue every CapCut-library asset the user has used (and therefore has downloaded) across all projects.

Usage: python catalogo_capcut.py <out.json>
Sound effects / music from the CapCut library, video effects, filters, transitions and animations — with the
cache path and whether it still exists, plus one example project to clone the exact material from.
"""
import glob, json, os, sys
from collections import defaultdict

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
cat = defaultdict(dict)
for f in glob.glob(os.path.join(D, "*", "draft_content.json")):
    proj = os.path.basename(os.path.dirname(f))
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception:
        continue
    M = d.get("materials", {})
    for a in M.get("audios", []):
        if a.get("type") == "sound":
            k = a.get("name")
            e = cat["sonidos_capcut"].setdefault(k, {"path": a.get("path"), "existe": os.path.exists(a.get("path", "")),
                                                    "dur": round(a.get("duration", 0) / 1e6, 2), "categoria": a.get("category_name"),
                                                    "proyecto_ejemplo": proj, "usos": 0})
            e["usos"] += 1
    for key in ("video_effects", "effects", "transitions"):
        for m in M.get(key, []):
            name = m.get("name")
            if not name:
                continue
            k = f"{m.get('type')}:{name}"
            e = cat[key].setdefault(k, {"path": m.get("path"), "existe": bool(m.get("path")) and os.path.exists(m.get("path", "")),
                                        "proyecto_ejemplo": proj, "usos": 0})
            e["usos"] += 1
    for m in M.get("material_animations", []):
        for an in m.get("animations", []):
            k = f"{an.get('type')}:{an.get('name')} ({an.get('material_type')})"
            e = cat["animaciones"].setdefault(k, {"path": an.get("path"), "existe": bool(an.get("path")) and os.path.exists(an.get("path", "")),
                                                  "dur": round(an.get("duration", 0) / 1e6, 2), "proyecto_ejemplo": proj, "usos": 0})
            e["usos"] += 1
json.dump(cat, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in cat.items():
    print(f"\n== {k}: {len(v)}")
    for name, e in sorted(v.items(), key=lambda x: -x[1]["usos"]):
        print(f"   {'OK' if e['existe'] else '--'} x{e['usos']:<3} {name[:70]:70} {e.get('dur', '')}")
