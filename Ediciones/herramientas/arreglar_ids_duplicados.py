"""Fix materials that appear twice with the same id (CapCut copy-paste leftovers that validate_draft flags).
Made for the Marca short (17-10-2026): the narration material was listed twice and shared by two segments.

Usage: python arreglar_ids_duplicados.py "<proyecto>"
Writes into the SAME project (backup first in Ediciones\\backups, via actualizar). CapCut must be closed.
Each extra copy gets a new id and takes over one of the segments that shared the old id; copies that no segment needs are removed.
"""
import sys, uuid

from copiar_proyecto import actualizar, cargar, capcut_cerrado

nombre = sys.argv[1]
capcut_cerrado()
d = cargar(nombre)
segs = [s for t in d["tracks"] for s in t["segments"]]
cambios = []
for cat, lista in d["materials"].items():
    if not isinstance(lista, list): continue
    vistos, nueva = {}, []
    for m in lista:
        if not isinstance(m, dict) or "id" not in m:
            nueva.append(m); continue
        viejo = m["id"]
        if viejo not in vistos:
            vistos[viejo] = 1; nueva.append(m); continue
        vistos[viejo] += 1
        usan = [s for s in segs if s["material_id"] == viejo]
        if len(usan) >= vistos[viejo]:          # hay un segmento más que esta copia puede tomar
            m["id"] = str(uuid.uuid4()).upper()
            usan[vistos[viejo] - 1]["material_id"] = m["id"]
            nueva.append(m); cambios.append(f"{cat}: {viejo[:8]} -> copia {m['id'][:8]} para el segmento de {usan[vistos[viejo] - 1]['target_timerange']['start'] / 1e6:.3f} s")
        else:
            cambios.append(f"{cat}: copia sobrante de {viejo[:8]} quitada")
    d["materials"][cat] = nueva
if not cambios:
    sys.exit("no hay materiales con id repetido")
bk = actualizar(nombre, d)
print("\n".join(cambios)); print(f"{nombre}: {len(cambios)} id(s) repetido(s) arreglado(s) · respaldo {bk}")
