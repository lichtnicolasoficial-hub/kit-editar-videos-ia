"""Audio segments that would play ANOTHER clip's sound: CapCut's "Mejorar voz" (vocal_beautifys) keeps a processed copy of
the clip it was applied to (production_path ..._<start>_<duration>.wav in the project's Resources/audioAlg) and plays that
copy instead of the file. A segment cloned from one of his clips carries the original's copy along: on 26-10 the day 3
testimonial and Persona's "somos libres" (cloned from Persona's v6d) played 0.87 s of Persona's "mas..." and then nothing.
Finds them (the copy's duration is not the clip's, or the copy is shared by segments of different files) and removes that
effect from them, so they play their own file (he can turn "Mejorar voz" on again in CapCut, which processes it right).
Usage: python efectos_ajenos.py "<proyecto>" [--escribir]
"""
import json, os, re, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = sys.argv[1]
d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
usos = defaultdict(set)  # processed copy -> materials (files) of the segments that use it
for t in d["tracks"]:
    for s in t["segments"]:
        for r in s.get("extra_material_refs", []):
            k, m = IX[r]
            if k == "vocal_beautifys" and m.get("production_path"):
                usos[os.path.basename(m["production_path"])].add(s["material_id"])
malos = []
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        for r in list(s.get("extra_material_refs", [])):
            k, m = IX[r]
            if k != "vocal_beautifys" or not m.get("production_path"):
                continue
            copia = os.path.basename(m["production_path"])
            dur = re.search(r"_(\d+)\.wav$", copia)
            # the copy's name ends in the duration of the clip it belongs to: the owner keeps it, the clones lose it
            ajeno = abs(int(dur.group(1)) - s["source_timerange"]["duration"]) > 2000 if dur else len(usos[copia]) > 1
            if ajeno:
                s["extra_material_refs"].remove(r)
                malos.append(f"{s['target_timerange']['start'] / 1e6:6.2f} {os.path.basename(IX[s['material_id']][1].get('path', ''))}: "
                             f"'Mejorar voz' de otro clip ({copia}) -> quitado")
print("\n".join(malos) or "ninguno")
if malos and "--escribir" in sys.argv:
    capcut_cerrado()
    print("respaldo:", actualizar(NOMBRE, d))
