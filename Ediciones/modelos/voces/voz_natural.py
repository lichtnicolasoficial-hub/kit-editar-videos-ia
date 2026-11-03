# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Resumen Marca Dia 3 (26-10), INSIDE his project (backup first, CapCut closed): every voice with ONE natural cleaning.
User: "¿como podemos mejorar mas la voz sin que suene muy robotica?" -> audicion_voz_natural -> "aplicalo" (option 2).
The voices sounded metallic because they were cleaned two or three times: RNNoise 85 % in the files, CapCut's noise
reduction (0.85) on all 18 and "Mejorar voz" on some. Now:
- each voice from its RAW cut: gentle denoise (afftdn 8 dB), mud cut at 300 Hz, presence at 3.5 kHz, a little air, 2.5:1
  compression, de-esser; every one at -10 LUFS into a look-ahead limiter at -1 dBTP (no clip needs its volume raised)
- same length and fades as the file it replaces (nothing moves in the timeline); new files in audio/cortes/natural/
  (new names, so CapCut does not reuse what it cached for the old ones)
- in the project: volume 1.0 and CapCut's noise reduction / "Mejorar voz" / loudness taken off those voices
Usage: python voz_natural.py [--escribir]
"""
import json, os, re, subprocess, sys
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
HERR = os.path.join(AQUI, "..", "..", "herramientas")
sys.path.insert(0, HERR)
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = "Resumen Marca Dia 3"
SR = 48000
CADENA = ("highpass=f=90,afftdn=nr=8:nf=-45:tn=1,equalizer=f=300:t=q:w=1.0:g=-3,equalizer=f=3500:t=q:w=1.2:g=3,"
          "treble=g=2:f=9000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,deesser=i=0.25")
OBJ = -10.0
# the level he chose by ear, put into the file instead of the clip volume: v5 = the "Mejorar voz" copy (-14.2) x 1.85;
# his WhatsApp "Dios" at 3.04 over its -18.7 LUFS
NIVEL = {"05_v5_fuerte.wav": -8.9, "22_dios_whatsapp.wav": -9.0}
OUT = os.path.join(AQUI, "audio", "cortes", "natural"); os.makedirs(OUT, exist_ok=True)
GOLPE = {k: v.get("golpe", []) for k, v in json.load(open(os.path.join(AQUI, "montaje_v7.json"), encoding="utf-8"))["_mapa"]["voces"].items()}
CORTES = json.load(open(os.path.join(AQUI, "audicion_luis", "cortes.json"), encoding="utf-8"))
FUERA = ("realtime_denoises", "vocal_beautifys", "loudnesses")

d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
IX = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}


def leer(p, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{a:.3f}", "-to", f"{b:.3f}"] if a is not None else []) + ["-i", p, "-map", "0:a:0",
                                                                                                        "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2)


def filtrar(x, filtro):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", filtro,
                                         "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).reshape(-1, 2)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode("utf-8", "replace")
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


def crudo(nombre, s):
    """The raw cut a voice file was made from (same start)."""
    m = re.match(r"\d+_(v\w+?)_0\.00\.wav$", nombre) or re.match(r"05_(v5)_fuerte\.wav$", nombre)
    if m:
        return leer(os.path.join(AQUI, "audio", "voces", f"{m.group(1)}.wav")), m.group(1)
    if nombre.startswith("19_L06") or nombre.startswith("21_L01"):
        c, a, b = CORTES["L06" if "L06" in nombre else "L01"]
        return leer("<ruta de tu archivo>", a, b), None
    if nombre.startswith("20_t55"):
        return leer(os.path.join(AQUI, "_v7_tmp", "t55.wav")), None
    if nombre.startswith("22_dios_whatsapp"):
        return leer("<ruta de tu archivo>"), None
    return None, None


hechos = []
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        k, m = IX[s["material_id"]]
        nombre = os.path.basename(m.get("path", ""))
        x0, vid = crudo(nombre, s)
        if x0 is None:
            continue
        n = len(leer(m["path"]))  # exactly as long as the file it replaces
        y = filtrar(x0, CADENA)
        largo = min(len(y), len(x0), SR * 2)  # any filter delay (afftdn: 25 ms), removed; short clips too
        c = np.correlate(y[:largo, 0], x0[:largo - 2400, 0], mode="valid")
        lag = int(np.argmax(c))
        y = y[lag:]
        L, _ = lufs(y)
        y = filtrar(y, f"volume={NIVEL.get(nombre, OBJ) - L:.2f}dB,alimiter=limit=0.89:attack=5:release=60:level=disabled")
        y = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n].copy()
        g = GOLPE.get(vid, [])
        fi, fo = int((0.12 if "inicio" in g else 0.04) * SR), int((0.22 if "final" in g else 0.10) * SR)
        y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]
        nuevo = os.path.join(OUT, nombre if nombre.endswith(".wav") else nombre + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", nuevo],
                       input=y.astype(np.float32).tobytes(), check=True)
        Lf, pk = lufs(y)
        quitados = [IX[r][0] for r in s.get("extra_material_refs", []) if IX[r][0] in FUERA]
        hechos.append(f"{s['target_timerange']['start'] / 1e6:6.2f} {nombre:26s} vol {s.get("volume", 1):.2f}  {Lf:5.1f} LUFS pico {pk:5.1f}"
                      f"  retraso {lag / SR * 1000:4.1f} ms  fuera: {', '.join(sorted(set(quitados))) or '-'}")
        m.update({"path": nuevo.replace("\\", "/"), "name": os.path.basename(nuevo), "unique_id": "", "wave_points": []})
        s["volume"] = s.get("volume", 1.0) if s.get("volume", 1.0) < 0.99 else 1.0  # where he turned a voice down, it stays down
        s["extra_material_refs"] = [r for r in s.get("extra_material_refs", []) if IX[r][0] not in FUERA]
print("\n".join(hechos)); print(len(hechos), "voces")
if "--escribir" not in sys.argv:
    sys.exit("prueba ok, el proyecto no se toco (los archivos nuevos ya estan en audio/cortes/natural)")
capcut_cerrado()
print("respaldo:", actualizar(NOMBRE, d))
subprocess.run([sys.executable, os.path.join(HERR, "validate_draft.py"), NOMBRE], cwd=HERR)
subprocess.run([sys.executable, os.path.join(HERR, "efectos_ajenos.py"), NOMBRE], cwd=HERR)
