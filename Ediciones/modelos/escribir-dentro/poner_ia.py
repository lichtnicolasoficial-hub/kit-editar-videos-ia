# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Resumen Marca Dia 3 (26-10), INSIDE his project (backup first, CapCut closed): the real Higgsfield move "inside -> outside"
in place of the local stand-in that gancho_fuerte.py put in the house slot ("aplicalo y hazle la transicion con ia").
Seedance 2.5 (job f100de2d, 4 s at 24 fps, 64 credits) from C6264 @8.8 (his circle) to the IMG_4930 facade. Constant
speed so that the glass of the window (frame 57 = 2.375 s of the clip) passes on the song downbeat where "DIA 3", his
impact and his woosh already are, and the clip ends on its last frame (the facade) when the slot ends.
Usage: python poner_ia.py [--escribir]
"""
import json, os, shutil, subprocess, sys, uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
MAQ = os.path.dirname(AQUI)
HERR = os.path.join(AQUI, "..", "..", "herramientas")
sys.path.insert(0, HERR)
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = "Resumen Marca Dia 3"
ORIGEN = os.path.join(AQUI, "ia", "IA_adentro_afuera_seedance.mp4")
IA = os.path.join(MAQ, "_capcut", "ia_adentro_afuera_seedance.mp4").replace("\\", "/")
CRUCE, FIN = 2.375, 4.0  # clip seconds: the glass, and the last whole frame before its end (4.04)
nid = lambda: str(uuid.uuid4()).upper()

d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
st = lambda s: s["target_timerange"]["start"]
en = lambda s: s["target_timerange"]["start"] + s["target_timerange"]["duration"]
seg = next(s for s in d["tracks"][0]["segments"] if "ia_provisional_adentro_afuera" in IX[s["material_id"]][1].get("path", ""))
dia3 = next(s for t in d["tracks"] if t["type"] == "text" for s in t["segments"]
            if json.loads(IX[s["material_id"]][1]["content"])["text"].replace(" ", "") == "DÍA3")
golpe = (st(dia3) - st(seg)) / 1e6           # slot second of the downbeat
largo = seg["target_timerange"]["duration"] / 1e6
vel = (FIN - CRUCE) / (largo - golpe)
desde = CRUCE - golpe * vel
assert desde > 0 and abs(desde + largo * vel - FIN) < 1e-6
if not os.path.exists(IA):
    shutil.copy(ORIGEN, IA)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", IA], capture_output=True, text=True).stdout)
viejo = IX[seg["material_id"]][1]
m = dict(viejo, id=nid(), path=IA, material_name=os.path.basename(IA), duration=int(dur * 1e6), width=1920, height=1080,
         local_material_id="", unique_id="")
d["materials"]["videos"].append(m)
seg["material_id"] = m["id"]
seg["speed"] = round(vel, 4)
seg["source_timerange"] = {"start": int(desde * 1e6), "duration": int(seg["target_timerange"]["duration"] * vel)}
for r in seg["extra_material_refs"]:
    if IX[r][0] == "speeds":
        IX[r][1]["speed"] = round(vel, 4)
print(f"{st(seg) / 1e6:.2f}-{en(seg) / 1e6:.2f}: Seedance desde {desde:.3f} s a velocidad {vel:.3f}; el vidrio pasa en "
      f"{st(dia3) / 1e6:.2f} (DIA 3) y termina en la fachada ({desde + largo * vel:.2f} de {dur:.2f} s)")
if "--escribir" not in sys.argv:
    sys.exit("prueba ok, el proyecto no se toco")
capcut_cerrado()
bk = actualizar(NOMBRE, d)
meta_p = os.path.join(D, NOMBRE, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
lst = next(x for x in meta["draft_materials"] if x.get("type") == 0)["value"]
if IA not in {e["file_Path"] for e in lst}:
    modelo = next(e for e in lst if e.get("metetype") == "video")
    lst.append(dict(modelo, id=nid().lower(), file_Path=IA, extra_info=os.path.basename(IA), duration=m["duration"], width=1920, height=1080,
                    roughcut_time_range={"duration": m["duration"], "start": 0}))
    json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"escrito en {NOMBRE} | respaldo: {bk}")
subprocess.run([sys.executable, os.path.join(HERR, "validate_draft.py"), NOMBRE], cwd=HERR)
