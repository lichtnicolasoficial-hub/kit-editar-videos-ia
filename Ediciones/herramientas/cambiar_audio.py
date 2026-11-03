"""Point every audio material whose file is <viejo> to a new file, keeping all segments, cuts and times.
Made for the Marca short (17-10-2026): swap the WhatsApp narration for its loudness-normalized copy (same timing).

Usage: python cambiar_audio.py "<proyecto>" "<nombre del archivo viejo>" "<ruta del archivo nuevo>"
Writes into the SAME project (backup first in Ediciones\\backups, via actualizar). CapCut must be closed.
The new file must have the same timing as the old one (only level or format changes).
"""
import os, subprocess, sys

from copiar_proyecto import actualizar, cargar, capcut_cerrado

nombre, viejo, nuevo = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
capcut_cerrado()
dur = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", nuevo],
                               capture_output=True, text=True).stdout) * 1e6)
d = cargar(nombre)
cambiados = 0
for a in d["materials"].get("audios", []):
    if os.path.basename(a.get("path", "")) == viejo:
        if abs(a.get("duration", dur) - dur) > 200000:
            sys.exit(f"duración distinta: {a.get('duration', 0) / 1e6:.2f} s contra {dur / 1e6:.2f} s; no cambio nada")
        a["path"] = nuevo.replace("\\", "/")
        a["name"] = os.path.basename(nuevo)
        a["duration"] = dur
        cambiados += 1
if not cambiados:
    sys.exit(f"no hay audios con el archivo {viejo}")
bk = actualizar(nombre, d)
print(f"{nombre}: {cambiados} material(es) de audio apuntan a {os.path.basename(nuevo)} · respaldo {bk}")
