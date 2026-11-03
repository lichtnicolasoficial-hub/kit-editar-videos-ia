# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Resumen Marca Dia 3 (27-10), INSIDE his project (backup first, CapCut closed): the entrepreneur alone at night
(Cinema Studio 2.5 still 077bef7f animated with Kling 3.0 std, job f2c662b1, 7.5 credits) in the black he left for
"SACRIFICIO" ("animala y ponla donde esta el espacio sacrificio, el de trabajo puedes dejarlo ahi").
It fills the whole black, from the end of the haka (ESFUERZO) to the start of his ice shot, which stays where he put it.
The clip goes in cold and almost without color (the old belief the dad leaves behind: "dejar de sacrificarme"), cloned
from his ice shot so it keeps his grade.
Usage: python poner_sacrificio.py <second of the clip to start from> [--escribir]
"""
import copy, json, os, subprocess, sys, uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
MAQ = os.path.dirname(AQUI)
HERR = os.path.join(AQUI, "..", "..", "herramientas")
sys.path.insert(0, HERR)
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = "Resumen Marca Dia 3"
ORIGEN = os.path.join(AQUI, "emprendedor_noche_kling.mp4")
CLIP = os.path.join(MAQ, "_capcut", "sacrificio_emprendedor_kling.mp4").replace("\\", "/")
COLOR = "eq=saturation=0.45:brightness=-0.03,colorbalance=rs=-0.05:rm=-0.03:bs=0.06:bm=0.04"  # same look as the preview
DESDE = float(sys.argv[1])
nid = lambda: str(uuid.uuid4()).upper()
dur = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                     capture_output=True, text=True).stdout)

if not os.path.exists(CLIP):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ORIGEN, "-vf", f"scale=1920:1080:flags=lanczos,{COLOR}", "-an",
                    "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", CLIP], check=True)
largo = dur(CLIP)

d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
st = lambda s: s["target_timerange"]["start"]
en = lambda s: s["target_timerange"]["start"] + s["target_timerange"]["duration"]
ruta = lambda s: IX[s["material_id"]][1].get("path", "")
V = d["tracks"][0]["segments"]
haka = next(s for s in V if "6403" in ruta(s))
hielo = next(s for s in V if "6388" in ruta(s))
sacr = next(s for t in d["tracks"] if t["type"] == "text" for s in t["segments"]
            if json.loads(IX[s["material_id"]][1]["content"])["text"] == "SACRIFICIO")
ini, fin = en(haka), st(hielo)
assert not any(st(s) < fin and en(s) > ini for s in V), "el espacio ya no esta en negro"
assert abs(st(sacr) - ini) < 34_000, "SACRIFICIO ya no empieza donde termina la haka"
assert DESDE >= 0 and DESDE + (fin - ini) / 1e6 <= largo, f"el clip dura {largo:.2f} s"

m = dict(copy.deepcopy(IX[hielo["material_id"]][1]), id=nid(), path=CLIP, material_name=os.path.basename(CLIP),
         duration=int(largo * 1e6), width=1920, height=1080, local_material_id="", unique_id="")
d["materials"]["videos"].append(m)
seg = copy.deepcopy(hielo)
refs = []
for r in hielo.get("extra_material_refs", []):  # own copies of his grade, speed, etc., not shared with the ice shot
    k, mm = IX[r]
    m2 = dict(copy.deepcopy(mm), id=nid())
    d["materials"][k].append(m2)
    refs.append(m2["id"])
seg.update(id=nid(), material_id=m["id"], extra_material_refs=refs, common_keyframes=[], speed=1.0, volume=0.0,
           target_timerange={"start": ini, "duration": fin - ini},
           source_timerange={"start": int(DESDE * 1e6), "duration": fin - ini})
seg["clip"]["scale"] = {"x": 1.0, "y": 1.0}
seg["clip"]["transform"] = {"x": 0.0, "y": 0.0}
V.append(seg)
V.sort(key=st)
print(f"{ini / 1e6:.2f}-{fin / 1e6:.2f}: emprendedor de noche desde {DESDE:.2f} s del clip ({largo:.2f} s); "
      f"SACRIFICIO {st(sacr) / 1e6:.2f}-{en(sacr) / 1e6:.2f}; su hielo sigue en {fin / 1e6:.2f}")
if "--escribir" not in sys.argv:
    sys.exit("prueba ok, el proyecto no se toco")
capcut_cerrado()
bk = actualizar(NOMBRE, d)
meta_p = os.path.join(D, NOMBRE, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
lst = next(x for x in meta["draft_materials"] if x.get("type") == 0)["value"]
if CLIP not in {e["file_Path"] for e in lst}:  # so it shows in his media panel too
    modelo = next(e for e in lst if e.get("metetype") == "video")
    lst.append(dict(modelo, id=nid().lower(), file_Path=CLIP, extra_info=os.path.basename(CLIP), duration=m["duration"],
                    width=1920, height=1080, roughcut_time_range={"duration": m["duration"], "start": 0}))
    json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"escrito en {NOMBRE} | respaldo: {bk}")
subprocess.run([sys.executable, os.path.join(HERR, "validate_draft.py"), NOMBRE], cwd=HERR)
