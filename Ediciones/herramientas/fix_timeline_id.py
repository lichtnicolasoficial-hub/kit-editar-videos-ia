"""Make draft_content.id equal the main timeline id (what CapCut expects). Usage: fix_timeline_id.py "<project>" """
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
F = os.path.join(D, sys.argv[1])
tl = json.load(open(os.path.join(F, "Timelines", "project.json"), encoding="utf-8"))["main_timeline_id"]
for d in (F, os.path.join(F, "Timelines", tl)):
    for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
        p = os.path.join(d, f)
        dc = json.load(open(p, encoding="utf-8"))
        old = dc["id"]
        dc["id"] = tl
        with open(p, "w", encoding="utf-8", newline="") as fh:
            json.dump(dc, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"{os.path.relpath(p, F)}: {old} -> {tl}")
