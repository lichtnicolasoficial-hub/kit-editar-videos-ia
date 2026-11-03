# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Subtítulos a los lados de la persona (referencias del 28-10-2026): Montserrat Light, chicos, la frase partida en
dos mitades, una a cada lado de la cara ("yo siento" | persona | "que el problema").
Uso: python subs_lados.py "<proyecto>"|<draft.json> C6305.json <salida_draft.json> | --escribir
- Palabras de Whisper -> línea de tiempo actual (siguen los tramos de audio del proyecto).
- Pareja de trozos: izquierdo (alineado a la derecha, junto a la cara) y derecho (alineado a la izquierda). Cada trozo
  aparece cuando se dice su primera palabra; la pareja se va junta cuando empieza la siguiente.
- Un trozo termina en puntuación, pausa >0,45 s, 3 palabras o el ancho máximo de su lado; nunca en palabra de enlace.
- Pista 1 = izquierda, pista 2 = derecha (los segmentos de una pista no se solapan).
Sin --escribir solo escribe el draft de prueba; con --escribir (CapCut cerrado) va DENTRO del proyecto con respaldo.
"""
import copy, json, os, re, sys
from PIL import ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herramientas"))
import copiar_proyecto as CP

ESCRIBIR = "--escribir" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
NOMBRE, TRANS = args[0], args[1]
SALIDA = args[2] if len(args) > 2 else None
if ESCRIBIR:
    CP.capcut_cerrado()
d = json.load(open(NOMBRE, encoding="utf-8")) if os.path.isfile(NOMBRE) else CP.cargar(NOMBRE)
W, H = d["canvas_config"]["width"], d["canvas_config"]["height"]
tpl = CP.cargar("0919 (2)")
IDX = {m["id"]: (c, m) for c, l in tpl["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
t_track = next(t for t in tpl["tracks"] if t["type"] == "text")
t_seg = next(s for s in t_track["segments"] if round(s["clip"]["scale"]["x"], 2) == 1.75
             and round(s["clip"]["transform"]["y"], 3) == -0.453)
t_mat = IDX[t_seg["material_id"]][1]
style0 = json.loads(t_mat["content"])["styles"][0]
size = style0.get("size", 10)

LIGHT_ID = "7483037248988990775"
LIGHT = ("C:/Users/USUARIO/AppData/Local/CapCut/User Data/Cache/effect/7483037248988990775/"
         "74a69527a749d812702af1bff10b81ad/font.ttf")
assert os.path.isfile(LIGHT), "falta Montserrat Light en la caché de CapCut"
fnt = ImageFont.truetype(LIGHT, 1000)
a_, d_ = fnt.getmetrics()
ESC = 1.25                 # chico, que no domine
Y = 0.22                   # a la altura de la cara/cuello
X_CARA_I, X_CARA_D = -0.17, 0.27   # borde izquierdo y derecho del hueco de la persona (mitades del lienzo)
MARGEN = 0.92
GAP = "  "                 # espacio doble entre palabras


def ancho(txt):
    """ancho en mitades del lienzo (peor caso: fuente dimensionada por el lado largo)"""
    em = 6.19 / 1080 * max(W, H) * size * ESC / ((a_ + d_) / 1000)
    return fnt.getlength(txt) / 1000 * em / W * 2


FUNCION = set("y e o u ni de del la el los las un una unos unas que en a al con por para tu tus mi mis su sus se te me "
              "lo le les no es sin como si muy más ya".split())


def limpia(w):
    return re.sub(r"[^\wáéíóúñü]", "", w.lower())


voz = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]]
palabras = []
for w in (w for s in json.load(open(TRANS, encoding="utf-8"))["segments"] for w in s.get("words", [])):
    mid = (w["s"] + w["e"]) / 2 * 1e6
    for s in voz:
        a, b = s["source_timerange"]["start"], s["source_timerange"]["start"] + s["source_timerange"]["duration"]
        if a <= mid < b:
            off = s["target_timerange"]["start"] - a
            palabras.append((w["w"].strip(), max(w["s"] * 1e6, a) + off, min(w["e"] * 1e6, b) + off))
            break
palabras.sort(key=lambda x: x[1])
# mayúscula solo al inicio de frase; sin signos finales sueltos de coma
for i, p in enumerate(palabras):
    t = p[0]
    if i and palabras[i - 1][0][-1] not in ".?!…" and t[:1].isupper() and (len(t) == 1 or not t.isupper()) and t[:1] != "¿":
        t = t[0].lower() + t[1:]
    palabras[i] = (t, p[1], p[2])

ESPACIO_I = (X_CARA_I - (-MARGEN))   # ancho disponible a la izquierda
ESPACIO_D = (MARGEN - X_CARA_D)


def txt_de(ws):
    return GAP.join(x[0] for x in ws)


trozos, cur = [], []
lado = 0
for i, p in enumerate(palabras):
    cur.append(p)
    ult = i + 1 == len(palabras)
    sig = palabras[i + 1] if not ult else None
    tope = ESPACIO_I if lado == 0 else ESPACIO_D
    fin = (ult or p[0][-1] in ".?!…,;:" or sig[1] - p[2] > 0.45e6 or len(cur) == 3
           or ancho(txt_de(cur + [sig])) > tope)
    if fin and not ult and limpia(p[0]) in FUNCION and len(cur) < 3 and ancho(txt_de(cur + [sig])) <= tope \
            and p[0][-1] not in ".?!…,;:" and sig[1] - p[2] <= 0.45e6:
        fin = False
    if fin:
        resto = []
        # un trozo no termina en palabra de enlace: se pasa al siguiente (si hay otra palabra en el trozo)
        if (not ult and len(cur) > 1 and limpia(p[0]) in FUNCION and p[0][-1] not in ".?!…,;:"
                and sig[1] - p[2] <= 0.45e6):
            resto = [cur.pop()]
        trozos.append((lado, cur))
        cur = resto
        lado = 1 - lado if p[0][-1] not in ".?!…" else 0
        if p[0][-1] in ".?!…":
            lado = 0


def fr(us):
    return round(round(us / 1e6 * 30) * 1e6 / 30)


MAT = d["materials"]
tracks = [None, None]
for n, (lado, ws) in enumerate(trozos):
    ini = fr(ws[0][1])
    # se va cuando empieza el siguiente trozo del lado izquierdo (inicio de pareja nueva) o al terminar + 0,25 s
    fin = fr(ws[-1][2] + 0.25e6)
    for lado2, ws2 in trozos[n + 1:]:
        if lado2 == 0:
            fin = max(fr(ws[-1][2] + 0.1e6), min(fin if False else fr(ws2[0][1]), fr(ws[-1][2] + 1.2e6)))
            break
    txt = txt_de(ws)
    if fin - ini < fr(0.3e6):
        continue
    w2 = ancho(txt)
    x = (X_CARA_I - w2 / 2) if lado == 0 else (X_CARA_D + w2 / 2)
    m = copy.deepcopy(t_mat)
    content = json.loads(m["content"])
    st = copy.deepcopy(style0)
    st["range"] = [0, len(txt)]
    st["font"] = {"id": LIGHT_ID, "path": LIGHT}
    content.update({"text": txt, "styles": [st]})
    base = json.loads(m.get("base_content") or "{}")
    if base.get("styles"):
        base["styles"] = [dict(base["styles"][0], range=[0, len(txt)], font={"id": LIGHT_ID, "path": LIGHT})]
    base["text"] = txt
    m.update({"id": CP.uid(), "content": json.dumps(content, ensure_ascii=False, separators=(",", ":")),
              "base_content": json.dumps(base, ensure_ascii=False, separators=(",", ":")), "recognize_text": txt,
              "recognize_task_id": "", "font_path": LIGHT, "font_resource_id": LIGHT_ID,
              "words": {"start_time": [0], "end_time": [int((ws[-1][2] - ws[0][1]) / 1000)], "text": [txt]},
              "current_words": {}})
    m["fonts"] = [dict(m["fonts"][0], resource_id=LIGHT_ID, effect_id=LIGHT_ID, path=LIGHT)] if m.get("fonts") else m.get("fonts")
    MAT.setdefault("texts", []).append(m)
    refs = []
    for r in t_seg.get("extra_material_refs", []):
        cat, rm = IDX[r]
        nm = copy.deepcopy(rm)
        nm["id"] = CP.uid()
        if cat == "material_animations":
            nm["animations"] = []
        MAT.setdefault(cat, []).append(nm)
        refs.append(nm["id"])
    seg = copy.deepcopy(t_seg)
    seg["clip"]["scale"] = {"x": ESC, "y": ESC}
    seg["clip"]["transform"] = {"x": x, "y": Y}
    seg.update({"id": CP.uid(), "material_id": m["id"], "extra_material_refs": refs,
                "target_timerange": {"start": ini, "duration": fin - ini}, "common_keyframes": []})
    if tracks[lado] is None:
        tracks[lado] = copy.deepcopy({kk: v for kk, v in t_track.items() if kk != "segments"})
        tracks[lado].update({"id": CP.uid(), "segments": []})
    tracks[lado]["segments"].append(seg)
n_tracks = len(d["tracks"])
for k, t in enumerate(tracks):
    if t:
        # sin solapes dentro de la pista
        t["segments"].sort(key=lambda s: s["target_timerange"]["start"])
        for a, b in zip(t["segments"], t["segments"][1:]):
            e = a["target_timerange"]["start"] + a["target_timerange"]["duration"]
            if e > b["target_timerange"]["start"]:
                a["target_timerange"]["duration"] = b["target_timerange"]["start"] - a["target_timerange"]["start"]
        for j, s in enumerate(t["segments"]):
            s["render_index"] = 14000 + 100 * k + j
            s["track_render_index"] = n_tracks + k
        d["tracks"].append(t)
tot = sum(len(t["segments"]) for t in tracks if t)
print(f"{len(trozos)} trozos, {tot} segmentos de texto")
if ESCRIBIR:
    print("respaldo:", CP.actualizar(NOMBRE, d))
else:
    json.dump(d, open(SALIDA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("draft de prueba:", SALIDA)
