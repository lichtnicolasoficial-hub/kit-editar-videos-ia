# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Resumen Marca Dia 3 (26-10), INSIDE his project (backup first, CapCut closed): the two clips he turned up until they clip.
User: "en el segundo 43 noto que la voz de Persona esta un poco saturada". He had set Persona's v5 to 2.67 (+8.5 dB) and his
WhatsApp "Dios" to 3.04 (+9.7 dB); the voices peak at -1 dBFS, so the mix clipped (72 000 samples in 10 s).
The gain goes into a new copy of each file with a limiter instead (his files stay), and the clip goes back to volume 1.0:
- v5: +4 dB into a look-ahead limiter at -1 dBTP (audicion_v5 option 2: about 2 dB over the other voices, no clipping)
- the WhatsApp "Dios": compressed and brought to the loudness he set (-9 LUFS) with the same limiter
Usage: python arreglar_saturacion.py [--escribir]
"""
import copy, json, os, re, subprocess, sys, uuid

AQUI = os.path.dirname(os.path.abspath(__file__))
HERR = os.path.join(AQUI, "..", "..", "herramientas")
sys.path.insert(0, HERR)
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = "Resumen Marca Dia 3"
LIM = "alimiter=limit=0.89:attack=5:release=60:level=disabled"
d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
nid = lambda: str(uuid.uuid4()).upper()


def medir(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


ARREGLOS = {"05_v5_0.00.wav": ("05_v5_fuerte.wav", f"volume=4dB,{LIM}"),
            "WhatsApp Audio": ("22_dios_whatsapp.wav", None)}  # None: loudness from his setting
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        k, m = IX[s["material_id"]]
        clave = next((c for c in ARREGLOS if c in os.path.basename(m.get("path", ""))), None)
        if not clave or s.get("volume", 1.0) <= 1.0:
            continue
        nombre, filtro = ARREGLOS[clave]
        L0, pk0 = medir(m["path"])
        vol_db = 20 * __import__("math").log10(s["volume"])
        if filtro is None:  # a compressor first, so the limiter only catches the last peaks
            filtro = f"highpass=f=80,acompressor=threshold=-26dB:ratio=4:attack=5:release=120,volume={L0 + vol_db - (-9):.1f}dB"
            pre = os.path.join(AQUI, "audio", "cortes", "_pre.wav")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m["path"], "-af", "highpass=f=80,acompressor=threshold=-26dB:ratio=4:attack=5:release=120",
                            "-ac", "2", "-ar", "48000", pre], check=True)
            L1, _ = medir(pre)
            filtro = f"highpass=f=80,acompressor=threshold=-26dB:ratio=4:attack=5:release=120,volume={-9 - L1:.1f}dB,{LIM}"
            os.remove(pre)
        out = os.path.join(AQUI, "audio", "cortes", nombre)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m["path"], "-af", filtro, "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
        L, pk = medir(out)
        if clave == "WhatsApp Audio" and L < -9.3:  # a short file gates differently: one correction to land on -9 LUFS
            filtro = filtro.replace(LIM, f"volume={-9 - L:.1f}dB,{LIM}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", m["path"], "-af", filtro, "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
            L, pk = medir(out)
        m2 = dict(copy.deepcopy(m), id=nid(), path=out.replace("\\", "/"), name=nombre, unique_id="", wave_points=[])
        d["materials"][k].append(m2); IX[m2["id"]] = (k, m2)
        print(f"{s['target_timerange']['start'] / 1e6:6.2f} {clave}: vol {s['volume']:.2f} ({L0 + vol_db:.1f} LUFS, pico {pk0 + vol_db:+.1f})"
              f" -> {nombre} a 1.0 ({L:.1f} LUFS, pico {pk:+.1f})")
        s["material_id"] = m2["id"]; s["volume"] = 1.0
if "--escribir" not in sys.argv:
    sys.exit("prueba ok, el proyecto no se toco")
capcut_cerrado()
bk = actualizar(NOMBRE, d)
print(f"escrito en {NOMBRE} | respaldo: {bk}")
subprocess.run([sys.executable, os.path.join(HERR, "validate_draft.py"), NOMBRE], cwd=HERR)
