"""Subtitles from a SCRIPT (exact text) laid on the voices as they are cut in the project, even with several voice files.
Made for the Marca short (17-10-2026): narration + one wav per line of the boy and the grandmother, in "1016 v5".

Usage: python subtitulos_guion.py "<proyecto>" <guion.json> [--prueba]   (CapCut closed unless --prueba)
guion.json: {"lineas": ["texto exacto", ...],
             "voces": [{"archivo": "<basename of the audio in the project>", "palabras": "<words json>"}, ...]}
  words json: {"palabras": [{"w", "ini", "fin"}]} (transcribir_json) or transcribe.py output ({"segments": [{"words": [{"w", "s", "e"}]}]}).
- Each voice segment maps its own file: source -> timeline (speed included); words cut out of the edit do not appear.
- The script is aligned word by word with what is heard (difflib), so the text is the script's (spelling, "Marca",
  punctuation) and the timing is the voice's. A line with less than half of its words heard is left out and reported.
- Word starts that Whisper puts in silence (e.g. 0.00 at the head of a clip) are moved to where the voice really starts.
- Style: the user's landscape captions ("0919 (2)": scale 1.75, lower part), or "estilo" in guion.json ({"size", "scale", "y"}:
  same font and shadow, other size/place). Lines measured in the worst case, max 84 % of the width, two lines at most,
  never ending a line on a short function word.
- Writes into the SAME project (backup in Ediciones\\backups via actualizar) as a text track named "subtitulos";
  an older "subtitulos" track is replaced.
"""
import copy, difflib, json, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import ImageFont
import copiar_proyecto as CP

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PRUEBA = "--prueba" in sys.argv
ARGS = [a for a in sys.argv[1:] if a != "--prueba"]
NOMBRE, GUION = ARGS[0], ARGS[1]
if not PRUEBA:
    CP.capcut_cerrado()
FPS = 30
g = json.load(open(GUION, encoding="utf-8"))
d = CP.cargar(NOMBRE)
W, H = d["canvas_config"]["width"], d["canvas_config"]["height"]

# ---------------------------------------------------------------- style (same as subtitulos_voz.py)
TPL = "0919 (2)" if W > H else "1004 (2)"
tpl = CP.cargar(TPL)
IDX = {m["id"]: (c, m) for c, l in tpl["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
t_track = next(t for t in tpl["tracks"] if t["type"] == "text")
t_seg = next((s for s in t_track["segments"] if round(s["clip"]["scale"]["x"], 2) == 1.75 and round(s["clip"]["transform"]["y"], 3) == -0.453),
             t_track["segments"][0]) if W > H else t_track["segments"][0]
t_mat = IDX[t_seg["material_id"]][1]
style0 = json.loads(t_mat["content"])["styles"][0]
EST = g.get("estilo", {})   # p. ej. {"size": 5, "scale": 1.2, "y": -0.517}: la pista de frases completas del corto Marca (cine), misma fuente y sombra
if "size" in EST: style0["size"] = EST["size"]
t_seg = copy.deepcopy(t_seg)
if "scale" in EST: t_seg["clip"]["scale"] = {"x": EST["scale"], "y": EST["scale"]}
if "y" in EST: t_seg["clip"]["transform"]["y"] = EST["y"]
size, scale = style0.get("size", 10), t_seg["clip"]["scale"]["x"]
fnt = ImageFont.truetype(style0["font"]["path"], 1000)
a_, d_ = fnt.getmetrics()
em = 6.19 / 1080 * max(W, H) * size * scale / ((a_ + d_) / 1000)
MAX_W = 0.84 * W
def ancho(txt): return fnt.getlength(txt) / 1000 * em

# ---------------------------------------------------------------- heard words on the timeline
def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))

def cargar_palabras(p):
    x = json.load(open(p, encoding="utf-8"))
    if "palabras" in x: return [(w["w"].strip(), w["ini"], w["fin"]) for w in x["palabras"]]
    return [(w["w"].strip(), w["s"], w["e"]) for s in x["segments"] for w in s.get("words", [])]

def energia(ruta):
    """dB cada 10 ms del archivo (para corregir comienzos de palabra puestos en silencio)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); n = len(x) // 160
    return 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160).astype(float) ** 2).mean(1)) + 1e-9)

mats = {m["id"]: m for m in d["materials"].get("audios", [])}
oidas = []   # (texto, inicio_tl_us, fin_tl_us)
for v in g["voces"]:
    segs = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
            if os.path.basename(mats.get(s["material_id"], {}).get("path", "")) == v["archivo"]]
    if not segs: continue
    ruta = mats[segs[0]["material_id"]]["path"]
    db = energia(ruta); umbral = max(db.max() - 38, -50)
    pal = []
    for w, a, b in cargar_palabras(v["palabras"]):
        i, j = int(a * 100), max(int(a * 100) + 1, int(b * 100))
        k = next((k for k in range(i, min(j, len(db))) if db[k] > umbral), i)   # primer cuadro con voz dentro de la palabra
        pal.append((w, min(k / 100, b - 0.05) if k > i else a, b))
    for s in segs:
        src, dur = s["source_timerange"]["start"] / 1e6, s["source_timerange"]["duration"] / 1e6
        ini, vel = s["target_timerange"]["start"] / 1e6, s.get("speed", 1.0) or 1.0
        for w, a, b in pal:
            if src <= (a + b) / 2 < src + dur:
                oidas.append((w, (ini + (max(a, src) - src) / vel) * 1e6, (ini + (min(b, src + dur) - src) / vel) * 1e6))
oidas.sort(key=lambda x: x[1])

# ---------------------------------------------------------------- align the script with what is heard
guion = [(li, tok) for li, linea in enumerate(g["lineas"]) for tok in linea.split()]
A = [norm(t) for _, t in guion]; B = [norm(w) for w, _, _ in oidas]
tiempos = [None] * len(guion)
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if op in ("equal", "replace") and j2 > j1:
        for k in range(i1, i2):   # en un "replace" de distinto largo, reparto proporcional
            j = j1 + (k - i1) * (j2 - j1) // (i2 - i1)
            tiempos[k] = (oidas[j][1], oidas[j][2])
lineas = []
for li, linea in enumerate(g["lineas"]):
    ks = [k for k, (l, _) in enumerate(guion) if l == li]
    t = [tiempos[k] for k in ks if tiempos[k]]
    if len(t) < max(1, len(ks) / 2):
        print(f"  fuera (no se oye en el montaje): {linea!r}"); continue
    lineas.append([linea, min(x[0] for x in t), max(x[1] for x in t)])
for a, b in zip(lineas, lineas[1:]):   # el alineado es monótono; por si dos líneas se pisan, la anterior termina donde empieza la otra
    if a[2] > b[1]: a[2] = b[1]

# ---------------------------------------------------------------- lines on screen
FUNCION = set("y e o u ni de del la el los las un una unos unas que en a al con por para tu tus mi mis su sus se te me lo le les no es sin como si muy más".split())
def limpia(w): return re.sub(r"[^\wáéíóúñü]", "", w.lower())
def partir(txt):
    if ancho(txt) <= MAX_W: return txt
    ws, mejor = txt.split(), None
    for k in range(1, len(ws)):
        l1, l2 = " ".join(ws[:k]), " ".join(ws[k:])
        if max(ancho(l1), ancho(l2)) > MAX_W: continue
        pena = abs(ancho(l1) - ancho(l2)) + (MAX_W if limpia(ws[k - 1]) in FUNCION else 0) - (0.5 * MAX_W if ws[k - 1][-1] in ",;:" else 0)
        if mejor is None or pena < mejor[0]: mejor = (pena, f"{l1}\n{l2}")
    return mejor[1] if mejor else None
def fr(us): return round(round(us / 1e6 * FPS) * 1e6 / FPS)

final = []
for n, (txt, a, b) in enumerate(lineas):
    t = partir(txt)
    if t is None:
        print(f"no cabe en dos líneas: {txt!r}"); sys.exit(1)
    ini = fr(a)
    sig = lineas[n + 1][1] if n + 1 < len(lineas) else None
    fin = fr(sig) if sig is not None and sig - b < 0.8e6 else fr(b + 0.3e6)
    fin = max(fin, ini + fr(0.7e6))
    if sig is not None: fin = min(fin, fr(sig))
    final.append((t, ini, fin))

# ---------------------------------------------------------------- text track
MAT = d["materials"]
viejas = [t for t in d["tracks"] if t["type"] == "text" and t.get("name") == "subtitulos"]
if viejas:
    ids = {s["material_id"] for t in viejas for s in t["segments"]}
    MAT["texts"] = [m for m in MAT.get("texts", []) if m["id"] not in ids]
    d["tracks"] = [t for t in d["tracks"] if t not in viejas]
track = copy.deepcopy({k: v for k, v in t_track.items() if k != "segments"})
track.update({"id": CP.uid(), "name": "subtitulos", "segments": []})
for n, (txt, ini, fin) in enumerate(final):
    m = copy.deepcopy(t_mat)
    content = json.loads(m["content"]); st = copy.deepcopy(style0); st["range"] = [0, len(txt)]
    content.update({"text": txt, "styles": [st]})
    base = json.loads(m.get("base_content") or "{}")
    if base.get("styles"): base["styles"] = [dict(base["styles"][0], range=[0, len(txt)])]
    base["text"] = txt
    m.update({"id": CP.uid(), "content": json.dumps(content, ensure_ascii=False, separators=(",", ":")),
              "base_content": json.dumps(base, ensure_ascii=False, separators=(",", ":")), "recognize_text": txt.replace("\n", " "),
              "recognize_task_id": "", "words": {"start_time": [], "end_time": [], "text": []}, "current_words": {}})
    MAT.setdefault("texts", []).append(m)
    refs = []
    for r in t_seg.get("extra_material_refs", []):
        cat, rm = IDX[r]; nm = copy.deepcopy(rm); nm["id"] = CP.uid()
        if cat == "material_animations": nm["animations"] = []
        MAT.setdefault(cat, []).append(nm); refs.append(nm["id"])
    seg = copy.deepcopy(t_seg)
    seg.update({"id": CP.uid(), "material_id": m["id"], "extra_material_refs": refs, "target_timerange": {"start": ini, "duration": fin - ini},
                "render_index": 14000 + n, "track_render_index": len(d["tracks"]), "common_keyframes": []})
    track["segments"].append(seg)
d["tracks"].append(track)
widest = max(max(ancho(l) for l in t.split("\n")) for t, _, _ in final) / W
print(f"{'PRUEBA' if PRUEBA else 'OK'} {NOMBRE}: {len(final)} subtítulos de {len(g['lineas'])} líneas | línea más ancha {widest:.0%} (peor caso) | "
      f"plantilla {TPL}" + (" | reemplaza la pista 'subtitulos' anterior" if viejas else ""))
if not PRUEBA:
    print("respaldo:", CP.actualizar(NOMBRE, d))
for t, a, b in final:
    print(f"  {a / 1e6:7.2f}-{b / 1e6:7.2f}  {t.replace(chr(10), ' / ')}")
