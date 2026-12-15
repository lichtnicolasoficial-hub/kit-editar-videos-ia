"""15-12-2026: junta las líneas de los textos de dos renglones (interlineado). Montserrat trae mucho aire entre renglones y
en los anuncios 3:4 se notaba separado. Pone line_spacing (CapCut: 0,02 = normal) a todo texto con salto de línea.
Uso: python juntar_lineas.py "<proyecto>" [...]  [--valor -0.13]   (CapCut cerrado; respaldo automático con copiar_proyecto.actualizar)"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copiar_proyecto as CP

args = sys.argv[1:]
valor = -0.13
if "--valor" in args:
    i = args.index("--valor"); valor = float(args[i + 1]); del args[i:i + 2]
CP.capcut_cerrado()
for nombre in args:
    d = json.load(open(os.path.join(CP.D, nombre, "draft_content.json"), encoding="utf-8"))
    n = 0
    for m in d["materials"]["texts"]:
        c = m["content"]
        txt = json.loads(c)["text"] if isinstance(c, str) else c["text"]
        if "\n" in txt:
            m["line_spacing"] = valor; n += 1
    print(nombre, n, "textos de dos renglones ->", valor, "| respaldo:", CP.actualizar(nombre, d))
