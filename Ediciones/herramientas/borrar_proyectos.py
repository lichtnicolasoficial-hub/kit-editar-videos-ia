"""Send CapCut projects to the Recycle Bin / Trash (recoverable) and remove them from CapCut's project list.

Usage: python borrar_proyectos.py "Nombre 1" "Nombre 2" ...   (CapCut must be closed)
The index root_meta_info.json is backed up first. Only exact folder names are touched; nothing is deleted permanently.
"""
import json, os, shutil, subprocess, sys, time

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
# errors="replace": tasklist responde en la página de códigos de la consola; con python -X utf8 fallaba (11-11-2026)
if "CapCut.exe" in __import__("plataforma").tasklist_capcut( capture_output=True, text=True,
                                  errors="replace").stdout:
    sys.exit("CapCut esta abierto: cierralo primero")
names = sys.argv[1:]
# 12-11-2026: un nombre vacío mandó a la Papelera TODA la carpeta com.lveditor.draft (os.path.join(DRAFTS, "") es la
# carpeta misma). Solo se aceptan nombres de una carpeta de proyecto, nunca vacíos, ".", ".." ni rutas.
malos = [n for n in names if not n.strip() or n.strip() in (".", "..") or any(c in n for c in "/\\:")
         or os.path.normcase(os.path.abspath(os.path.join(DRAFTS, n))) == os.path.normcase(os.path.abspath(DRAFTS))
         or os.path.dirname(os.path.abspath(os.path.join(DRAFTS, n))).lower() != os.path.abspath(DRAFTS).lower()]
if malos or not names:
    sys.exit(f"nombres no validos, no se toca nada: {malos or 'ninguno'}")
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
