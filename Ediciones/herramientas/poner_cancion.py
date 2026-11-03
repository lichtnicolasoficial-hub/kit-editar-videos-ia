"""Lay one continuous song (or sound bed) under a project's whole timeline, in the SAME project (backup first).

Usage: python poner_cancion.py "<proyecto>" <archivo> <desde_s> [--dur s] [--vol 1.0] [--fade-in 0.15] [--fade-out 0.8]
                               [--silenciar] [--plantilla "<proyecto con audio>"] [--prueba]
The piece of <archivo> from <desde_s> goes on a new audio track from 0 to the end of the timeline (or --dur s).
--silenciar: every video segment's volume to 0 (last_nonzero_volume kept, so un-muting in CapCut brings it back).
The audio segment, its track and its extra materials (fades, speed, beats...) are cloned from the first audio segment
of --plantilla (default "Molde 16x9 cine", music placed by the user in CapCut), with new ids.
Made for "Historia Manos Cantando v3" (22-10-2026): the Marca song (C6215 room sound, -16 LUFS) under 7 cut shots.
CapCut must be closed. --prueba: checks in memory and prints, writes nothing.
"""
import copy, json, os, subprocess, sys, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import actualizar, capcut_cerrado, cargar, uid


def opt(nombre, defecto):
    return float(sys.argv[sys.argv.index(nombre) + 1]) if nombre in sys.argv else defecto


args, i = [], 1
while i < len(sys.argv):
    if sys.argv[i] in ("--dur", "--vol", "--fade-in", "--fade-out", "--plantilla"):
        i += 2
        continue
    if not sys.argv[i].startswith("--"):
        args.append(sys.argv[i])
    i += 1
proyecto, archivo, desde = args[0], os.path.abspath(args[1]).replace("\\", "/"), float(args[2])
plantilla = sys.argv[sys.argv.index("--plantilla") + 1] if "--plantilla" in sys.argv else "Molde 16x9 cine"
PRUEBA = "--prueba" in sys.argv
if not PRUEBA:
    capcut_cerrado()
US = 1_000_000

d = cargar(proyecto)
p = cargar(plantilla)
pidx = {m["id"]: (c, m) for c, l in p["materials"].items() if isinstance(l, list)
        for m in l if isinstance(m, dict) and "id" in m}
ptrack = next(t for t in p["tracks"] if t["type"] == "audio" and t["segments"])
pseg = ptrack["segments"][0]

dur_file = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     archivo], capture_output=True, text=True).stdout) * US)
a = int(round(desde * US))
dur = int(round(opt("--dur", d["duration"] / US) * US))
if a + dur > dur_file:
    sys.exit(f"el archivo dura {dur_file / US:.2f} s: no alcanza para {desde} + {dur / US:.2f} s")

am = copy.deepcopy(pidx[pseg["material_id"]][1])
am.update({"id": uid(), "unique_id": uuid.uuid4().hex, "name": os.path.basename(archivo), "path": archivo,
           "duration": dur_file, "wave_points": []})
d["materials"].setdefault("audios", []).append(am)
refs = []
for r in pseg.get("extra_material_refs", []):
    cat, m = pidx[r]
    nm = copy.deepcopy(m)
    nm["id"] = uid()
    if cat == "audio_fades":
        nm.update({"fade_in_duration": int(opt("--fade-in", 0.15) * US),
                   "fade_out_duration": int(opt("--fade-out", 0.8) * US)})
    d["materials"].setdefault(cat, []).append(nm)
    refs.append(nm["id"])
seg = copy.deepcopy(pseg)
seg.update({"id": uid(), "material_id": am["id"], "extra_material_refs": refs, "volume": opt("--vol", 1.0),
            "last_nonzero_volume": 1.0, "common_keyframes": [], "keyframe_refs": [],
            "source_timerange": {"start": a, "duration": dur}, "target_timerange": {"start": 0, "duration": dur}})
track = {k: copy.deepcopy(v) for k, v in ptrack.items() if k != "segments"}
track.update({"id": uid(), "segments": [seg]})
d["tracks"].append(track)

mudos = 0
if "--silenciar" in sys.argv:
    for t in d["tracks"]:
        if t["type"] == "video":
            for s in t["segments"]:
                if s.get("volume", 1.0) > 0:
                    s["last_nonzero_volume"] = s.get("volume", 1.0)
                s["volume"] = 0.0
                mudos += 1
d["duration"] = max(d["duration"], dur)

print(f"{proyecto}: {os.path.basename(archivo)} {desde:.2f}-{desde + dur / US:.2f} s en 0-{dur / US:.2f} s, "
      f"vol {seg['volume']}, {mudos} videos silenciados")
if PRUEBA:
    ids = [m["id"] for l in d["materials"].values() if isinstance(l, list) for m in l if isinstance(m, dict)]
    faltan = [r for r in [seg["material_id"]] + refs if r not in ids]
    print("revision en memoria:", (["ids repetidos"] if len(ids) != len(set(ids)) else []) + faltan or "sin errores")
    sys.exit(0)
print("respaldo:", actualizar(proyecto, d))
