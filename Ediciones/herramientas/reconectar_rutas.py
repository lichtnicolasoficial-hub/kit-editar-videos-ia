"""Point a CapCut project at files that were moved (no "missing media"): old path -> new path in every file of the project.

Usage: python reconectar_rutas.py "<proyecto>" <mover.csv.hecho.csv> [--prueba]
The csv is the log written by renombrar_evento.py aplicar (video_antes, video_despues, ...). Paths are compared with "/"
and also with "\\" separators. The whole project folder is backed up to Ediciones/backups first. CapCut must be closed.
"""
import csv, os, shutil, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, capcut_cerrado

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PRUEBA = "--prueba" in sys.argv
nombre, log = args[0], args[1]
pares = []
for row in list(csv.reader(open(log, encoding="utf-8-sig")))[1:]:
    for a, b in ((row[0], row[1]), (row[2], row[3]) if len(row) > 3 else ("", "")):
        if a and b:
            a, b = a.replace("\\", "/"), b.replace("\\", "/")
            pares += [(a, b), (a.replace("/", "\\\\"), b.replace("/", "\\\\")), (a.replace("/", "\\"), b.replace("/", "\\"))]
P = os.path.join(D, nombre)
if not PRUEBA:
    capcut_cerrado()
cambios = {}
for root, _, files in os.walk(P):
    for f in files:
        if not f.endswith((".json", ".bak", ".tmp")):
            continue
        p = os.path.join(root, f)
        try:
            txt = open(p, encoding="utf-8").read()
        except Exception:
            continue
        n = sum(txt.count(a) for a, _ in pares)
        if n:
            cambios[p] = (txt, n)
print(f"{nombre}: {sum(n for _, n in cambios.values())} rutas en {len(cambios)} archivos")
if PRUEBA or not cambios:
    sys.exit(0)
bk = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups",
                  f"{nombre}-{time.strftime('%Y%m%d-%H%M%S')}")
shutil.copytree(P, bk)
for p, (txt, _) in cambios.items():
    for a, b in pares:
        txt = txt.replace(a, b)
    open(p, "w", encoding="utf-8", newline="").write(txt)
print("respaldo:", bk)
