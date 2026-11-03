"""Remove coloured highlights from an existing CapCut project, leaving everything else untouched.

Usage: python quitar_color.py "<project name>" <backup_dir>
Works on the project's CURRENT files (so edits made in CapCut are kept): every text whose styles were split to
colour a word goes back to a single white style. All copies of the content are patched (root + Timelines).
"""
import json, os, shutil, sys, time

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
F = os.path.join(D, sys.argv[1])
backup = os.path.join(sys.argv[2], f"backup_{sys.argv[1].replace(' ', '_')}_{time.strftime('%H%M%S')}")
WHITE = [1, 1, 1]


def is_white(st):
    c = (((st.get("fill") or {}).get("content") or {}).get("solid") or {}).get("color")
    return c is None or all(abs(x - 1) < 0.01 for x in c)


tl = json.load(open(os.path.join(F, "Timelines", "project.json"), encoding="utf-8"))["main_timeline_id"]
for d in (F, os.path.join(F, "Timelines", tl)):
    for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
        p = os.path.join(d, f)
        if not os.path.exists(p):
            continue
        rel = os.path.relpath(p, F)
        os.makedirs(os.path.dirname(os.path.join(backup, rel)), exist_ok=True)
        shutil.copy2(p, os.path.join(backup, rel))
        dc = json.load(open(p, encoding="utf-8"))
        fixed = 0
        for m in dc["materials"].get("texts", []):
            c = json.loads(m.get("content") or "{}")
            styles = c.get("styles", [])
            if styles and not all(is_white(s) for s in styles):
                base = next((s for s in styles if is_white(s)), styles[0])
                base = json.loads(json.dumps(base))
                base["fill"] = {"content": {"render_type": "solid", "solid": {"color": WHITE}}}
                base["range"] = [0, len(c.get("text", ""))]
                c["styles"] = [base]
                m["content"] = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
                m["text_color"] = "#FFFFFF"
                fixed += 1
        with open(p, "w", encoding="utf-8", newline="") as fh:
            json.dump(dc, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"{rel}: {fixed} textos vueltos a blanco")
print("backup en:", backup)
