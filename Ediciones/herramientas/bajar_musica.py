"""Lower the music of existing CapCut projects by N dB, keeping every edit the user made (in-place patch).

Usage: python bajar_musica.py <dB> "<project>" ["<project>" ...]
Music = audio segments whose material is a long track (> 40 s) and not the voice (*_voz.wav). Every copy of the
draft (root + Timelines/<main timeline>: draft_content.json, .bak, template-2.tmp) is backed up and patched.
"""
import json, os, shutil, subprocess, sys, time

DB = float(sys.argv[1])
FACTOR = 10 ** (-abs(DB) / 20)
D = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "User Data", "Projects", "com.lveditor.draft")
if "CapCut.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True).stdout:
    sys.exit("CapCut esta abierto: cierralo antes de modificar proyectos.")
BK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backups", time.strftime("%Y%m%d-%H%M%S") + "_musica")
for name in sys.argv[2:]:
    F = os.path.join(D, name)
    tl = json.load(open(os.path.join(F, "Timelines", "project.json"), encoding="utf-8"))["main_timeline_id"]
    copies = [os.path.join(d, f) for d in (F, os.path.join(F, "Timelines", tl))
              for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp") if os.path.exists(os.path.join(d, f))]
    for p in copies:
        dst = os.path.join(BK, name, os.path.relpath(p, F))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
    report = None
    for p in copies:
        d = json.load(open(p, encoding="utf-8"))
        mats = {m["id"]: m for m in d["materials"].get("audios", [])}
        changed = []
        for t in d["tracks"]:
            if t["type"] != "audio":
                continue
            for s in t["segments"]:
                m = mats.get(s["material_id"])
                if not m or m.get("name", "").endswith("_voz.wav") or m.get("duration", 0) < 40e6:
                    continue
                old = s.get("volume", 1.0)
                s["volume"] = round(old * FACTOR, 4)
                changed.append((m.get("name", "")[:40], round(old, 3), s["volume"]))
        with open(p, "w", encoding="utf-8", newline="") as f:
            json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        report = report or changed
    print(f"{name}: musica -{abs(DB)} dB en {len(report)} tramos " + ", ".join(f"{a}->{b}" for _, a, b in report)
          + f" | {report[0][0] if report else 'SIN MUSICA'} | {len(copies)} copias")
print("backup:", os.path.abspath(BK))
