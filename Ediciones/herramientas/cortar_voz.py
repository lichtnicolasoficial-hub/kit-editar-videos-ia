"""Voice-only edit of a CapCut project the user made (a voice note, a voiceover): copy "<proyecto>" to "<nuevo>" and
replace its single voice segment with the kept takes, back to back from 0 (repeats and false starts left out).

Usage: python cortar_voz.py <cortes.json>   (CapCut closed)
cortes.json: {"proyecto": "1016", "nuevo": "1016 v2", "keep": [[src_ini, src_fin, "texto"], ...]}
- keep times are seconds in the source audio; cut them on real silence (the last syllable fully decayed).
- every kept piece is a copy of the user's segment (same volume/effects) with its own copies of the extra materials
  (speed, beats, channel mapping, vocal separation) -- CapCut expects one set per segment.
- the copy/registration is copiar_proyecto.copiar (new timeline id, root_meta_info backed up first).
"""
import copy, json, sys
import copiar_proyecto as CP

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
CP.capcut_cerrado()
FPS = 30


def fr(t):  # seconds -> microseconds on the 30 fps grid
    return round(round(t * FPS) * 1e6 / FPS)


d = CP.cargar(SPEC["proyecto"])
pistas = [t for t in d["tracks"] if t["type"] == "audio" and t["segments"]]
if len(pistas) != 1 or len(pistas[0]["segments"]) != 1:
    sys.exit("se esperaba una sola pista de audio con un solo segmento (la voz sin cortar)")
pista = pistas[0]
base = pista["segments"][0]
M = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
segs, cursor = [], 0
for a, b, *_ in SPEC["keep"]:
    s = copy.deepcopy(base)
    s["id"] = CP.uid()
    refs = []
    for r in base.get("extra_material_refs", []):
        k, m = M[r]
        m2 = copy.deepcopy(m)
        m2["id"] = CP.uid()
        d["materials"][k].append(m2)
        refs.append(m2["id"])
    s["extra_material_refs"] = refs
    ini, dur = fr(a), fr(b) - fr(a)
    s["source_timerange"] = {"start": ini, "duration": dur}
    s["target_timerange"] = {"start": cursor, "duration": dur}
    cursor += dur
    segs.append(s)
for r in base.get("extra_material_refs", []):  # the original segment's own materials go with it
    k, m = M[r]
    d["materials"][k] = [x for x in d["materials"][k] if x["id"] != r]
pista["segments"] = segs
d["duration"] = cursor
CP.copiar(SPEC["proyecto"], SPEC["nuevo"], d)
print(f"OK {SPEC['nuevo']}: {len(segs)} tramos de voz, {d['duration'] / 1e6:.2f}s (antes {base['target_timerange']['duration'] / 1e6:.2f}s)")
