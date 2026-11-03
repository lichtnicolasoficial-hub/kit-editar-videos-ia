"""Send CapCut projects to the Recycle Bin / Trash (recoverable) and remove them from CapCut's project list.

Usage: python borrar_proyectos.py "Nombre 1" "Nombre 2" ...   (CapCut must be closed)
The index root_meta_info.json is backed up first. Only exact folder names are touched; nothing is deleted permanently.
"""
import json, os, shutil, subprocess, sys, time

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
if "CapCut.exe" in __import__("plataforma").tasklist_capcut( capture_output=True, text=True).stdout:
    sys.exit("CapCut esta abierto: cierralo primero")
names = sys.argv[1:]
missing = [n for n in names if not os.path.isdir(os.path.join(DRAFTS, n))]
if missing:
    sys.exit(f"no existen: {missing}")

root_p = os.path.join(DRAFTS, "root_meta_info.json")
backup = os.path.join(DRAFTS, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
shutil.copy(root_p, backup)
root = json.load(open(root_p, encoding="utf-8"))
before = len(root["all_draft_store"])
root["all_draft_store"] = [e for e in root["all_draft_store"] if os.path.basename(e.get("draft_fold_path", "")) not in set(names)]
with open(root_p, "w", encoding="utf-8", newline="") as f:
    json.dump(root, f, ensure_ascii=False, separators=(",", ":"))
print(f"indice: {before} -> {len(root['all_draft_store'])} entradas (backup {os.path.basename(backup)})")

__import__("plataforma").a_papelera([os.path.join(DRAFTS, n) for n in names])
left = [n for n in names if os.path.isdir(os.path.join(DRAFTS, n))]
print(f"a la papelera: {len(names) - len(left)} de {len(names)}" + (f" | no se movieron: {left}" if left else ""))
