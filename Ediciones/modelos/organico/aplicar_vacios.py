# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Corta los silencios de "1028" (video + audio + capa de ajuste) en el MISMO proyecto, con respaldo.
Usage: python aplicar_vacios.py "<proyecto>" cortes_vacios.json [--prueba]
Cada tramo `keep` clona el segmento de video y el de audio (con sus materiales extra); la capa de ajuste se acorta.
"""
import copy, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herramientas"))
from copiar_proyecto import actualizar, capcut_cerrado, cargar, uid

nombre, spec = sys.argv[1], sys.argv[2]
PRUEBA = "--prueba" in sys.argv
keep = json.load(open(spec, encoding="utf-8"))["keep"]
if not PRUEBA:
    capcut_cerrado()
d = cargar(nombre)
US = 1_000_000
mats, where = {}, {}
for cat, lst in d["materials"].items():
    if isinstance(lst, list):
        for m in lst:
            if isinstance(m, dict) and "id" in m:
                mats[m["id"]], where[m["id"]] = m, cat


def q(t):
    return int(round(round(t * 30) / 30 * US))


def clonar_mat(mid):
    m = copy.deepcopy(mats[mid])
    m["id"] = uid()
    d["materials"][where[mid]].append(m)
    mats[m["id"]], where[m["id"]] = m, where[mid]
    return m["id"]


def copia(seg):
    s = copy.deepcopy(seg)
    s["id"] = uid()
    s["material_id"] = clonar_mat(seg["material_id"])
    s["extra_material_refs"] = [clonar_mat(r) for r in seg.get("extra_material_refs", [])]
    return s


total = 0
for t in d["tracks"]:
    if t["type"] not in ("video", "audio", "adjust"):
        continue
    assert len(t["segments"]) == 1, f"pista {t['type']} ya no tiene un solo segmento: se editó a mano"
    seg = t["segments"][0]
    if t["type"] == "adjust":
        continue
    assert seg["source_timerange"]["start"] == 0 and seg["source_timerange"]["duration"] == 151666666
    nuevos, pos = [], 0
    for k, (a, b) in enumerate(keep):
        s = seg if k == 0 else copia(seg)
        a, b = q(a), min(q(b), mats[seg["material_id"]]["duration"])
        s["source_timerange"] = {"start": a, "duration": b - a}
        s["target_timerange"] = {"start": pos, "duration": b - a}
        pos += b - a
        nuevos.append(s)
    t["segments"] = nuevos
    total = pos
for t in d["tracks"]:
    if t["type"] == "adjust":
        t["segments"][0]["target_timerange"]["duration"] = total
d["duration"] = total
print(f"{len(keep)} tramos, {total / US:.2f} s (antes 151.67 s)")
if PRUEBA:
    sys.exit(0)
print("respaldo:", actualizar(nombre, d))
