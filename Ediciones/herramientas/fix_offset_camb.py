"""Re-sync camera B in an existing CapCut project by shifting its clips' source times (keeps any edits made in CapCut).

Usage: python fix_offset_camb.py "<project>" <camB file name> <delta_seconds> <backup_dir>
delta = correct offset_b - offset_b used when the project was generated. Only segments whose material is camera B
move (their source window and their zoom keyframes, which CapCut stores in source time). All six copies of the
content (root + Timelines) are patched after a backup.
"""
import json, os, shutil, sys, time

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
F = os.path.join(D, sys.argv[1])
cam, delta = sys.argv[2], int(round(float(sys.argv[3]) * 1e6))
backup = os.path.join(sys.argv[4], f"backup_{sys.argv[1].replace(' ', '_')}_{time.strftime('%H%M%S')}")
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
        vids = {m["id"]: m for m in dc["materials"]["videos"]}
        moved, problems = 0, []
        for t in dc["tracks"]:
            if t["type"] != "video":
                continue
            for s in t["segments"]:
                m = vids.get(s["material_id"])
                if not m or m.get("material_name") != cam:
                    continue
                src = s["source_timerange"]
                src["start"] += delta
                if src["start"] < 0 or src["start"] + src["duration"] > m["duration"]:
                    problems.append(s["target_timerange"]["start"] / 1e6)
                for kf in s.get("common_keyframes") or []:
                    for k in kf["keyframe_list"]:
                        k["time_offset"] += delta
                moved += 1
        if problems:
            sys.exit(f"{rel}: clips fuera del archivo en {problems} -> no se guardo nada")
        with open(p, "w", encoding="utf-8", newline="") as fh:
            json.dump(dc, fh, ensure_ascii=False, separators=(",", ":"))
        print(f"{rel}: {moved} clips de {cam} movidos {delta / 1e6:+.3f}s")
print("backup en:", backup)
