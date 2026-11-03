"""Remove every audio segment whose file name contains <texto> (and the tracks left empty). Made for the Marca short
(17-10-2026): replace the temp sound stems of the score when the edit changes.

Usage: python quitar_audios.py "<proyecto>" "<texto en el nombre del archivo>"
Writes into the SAME project (backup first in Ediciones\\backups, via actualizar). CapCut must be closed.
Video, text and the rest of the audio are left untouched.
"""
import os, sys

from copiar_proyecto import actualizar, cargar, capcut_cerrado

nombre, texto = sys.argv[1], sys.argv[2].lower()
capcut_cerrado()
d = cargar(nombre)
auds = {a["id"]: a for a in d["materials"].get("audios", [])}
quitados, ids = 0, set()
for t in d["tracks"]:
    if t["type"] != "audio": continue
    quedan = []
    for s in t["segments"]:
        a = auds.get(s["material_id"], {})
        if texto in os.path.basename(a.get("path", "")).lower():
            quitados += 1; ids.add(s["material_id"])
        else:
            quedan.append(s)
    t["segments"] = quedan
d["tracks"] = [t for t in d["tracks"] if t["type"] != "audio" or t["segments"]]
usados = {s["material_id"] for t in d["tracks"] for s in t["segments"]}
d["materials"]["audios"] = [a for a in d["materials"].get("audios", []) if a["id"] not in ids or a["id"] in usados]
if not quitados:
    sys.exit(f"no hay audios con '{texto}' en el nombre")
bk = actualizar(nombre, d)
print(f"{nombre}: {quitados} segmento(s) de audio quitados ('{texto}') · respaldo {bk}")
