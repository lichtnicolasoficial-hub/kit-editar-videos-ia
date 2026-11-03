"""Shift EVERYTHING in a CapCut project later by N seconds: every segment of every track (video, audio, text,
effects) and the timeline markers. Made for the Marca short (17-10-2026): 5 s of black with the campfire before shot 1.

Usage: python correr_proyecto.py "<proyecto>" <segundos>
Writes into the SAME project (backup first in Ediciones\\backups, via actualizar). CapCut must be closed.
Keyframes are relative to their segment, so they move with it.
"""
import sys
from collections import Counter

from copiar_proyecto import actualizar, cargar, capcut_cerrado

FPS = 30
nombre, seg = sys.argv[1], float(sys.argv[2])
dt = round(round(seg * FPS) * 1e6 / FPS)  # on the 30 fps grid, as CapCut keeps segment bounds
capcut_cerrado()
d = cargar(nombre)
n = Counter()
for t in d["tracks"]:
    for s in t["segments"]:
        s["target_timerange"]["start"] += dt
        n[t["type"]] += 1
marcas = (d.get("time_marks") or {}).get("mark_items") or []
for m in marcas:
    m["time_range"]["start"] += dt
d["duration"] += dt
bk = actualizar(nombre, d)
print(f"{nombre}: todo corrido {dt / 1e6:+.3f} s · segmentos {dict(n)} · marcadores {len(marcas)} · "
      f"duración {d['duration'] / 1e6:.2f} s · respaldo {bk}")
