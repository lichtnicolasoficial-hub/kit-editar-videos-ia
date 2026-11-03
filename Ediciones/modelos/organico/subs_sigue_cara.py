# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Subtítulos dinámicos + su color en "1029" (Persona en el gimnasio, C6307, Sony a6700 en S-Log3), DENTRO de su proyecto.
Pedido (29-10-2026): "hazle los subtítulos dinámicos y agrégale el color, que está grabado en log".
- Color: la capa de ajuste de su "1028" tal cual (LUT Cine-30-debarup al 100 % + sus valores): es la misma cámara en
  log, y ese LUT es el que convierte el log (en Batalla Mental, que no era log, se veía naranja).
- Subtítulos como su 1028: Montserrat Light, la frase partida a los dos lados de la cara a la altura del cuello, con
  "Deslizar hacia arriba". Él camina por el cuadro: cada trozo se ubica según dónde está su cara en ese momento
  (caras.json, detección cada 0,25 s). Espacio simple y letras a −1 (28-10: "juntar un poco los caracteres").
  Laterales y énfasis como "text" (con "subtitle", "aplicar a todos" los movió todos juntos en Batalla Mental).
- Énfasis: frases clave grandes al centro, sobre el pecho, como "y estoy seguro" del 1028.
- No subtitula el intento fallido del inicio ("Las personas siempre...", 1,0–2,9 s).
Uso: python subs_1029.py [--escribir]    sin --escribir deja salida/draft_prueba.json para la vista previa.
"""
import copy, json, os, re, sys, unicodedata
import numpy as np
from PIL import ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herramientas"))
import copiar_proyecto as CP

AQUI = os.path.dirname(os.path.abspath(__file__))
NOMBRE, ESTILO = "1029", "1028"
ESCRIBIR = "--escribir" in sys.argv
US, FPS = 1_000_000, 30
DESDE = 4.9                       # antes: "Las personas siempre..." (intento que repite)
ENFASIS = [("la perderían en un segundo.", None),
           ("Tu identidad es la que hace sostenible la realidad que quieres experimentar.",
            ["Tu identidad es la que hace sostenible", "la realidad que quieres experimentar."]),
           ("La clave es tu identidad", None)]
LADO_ESC, ENF_ESC, SIZE = 1.25, 1.55, 7
GAP, LETRAS, MARGEN = " ", -0.05, 0.92
HUECO = 0.10                      # aire entre la cara y el texto (mitades del lienzo)

if ESCRIBIR:
    CP.capcut_cerrado()
d = CP.cargar(NOMBRE)
E = CP.cargar(ESTILO)
W, H = d["canvas_config"]["width"], d["canvas_config"]["height"]
IX = {m["id"]: (c, m) for src in (d, E) for c, l in src["materials"].items() if isinstance(l, list)
      for m in l if isinstance(m, dict) and "id" in m}
MAT = d["materials"]
assert not any(t["type"] in ("text", "adjust") for t in d["tracks"]), "ya tiene textos o capa de ajuste: revisar a mano"


def q(t):
    return int(round(round(t * FPS) / FPS * US))


def clonar_mat(mid):
    c, m = IX[mid]
    m = copy.deepcopy(m)
    m["id"] = CP.uid()
    MAT.setdefault(c, []).append(m)
    IX[m["id"]] = (c, m)
    return m["id"]


def clonar_seg(seg):
    s = copy.deepcopy(seg)
    s["id"] = CP.uid()
    s["material_id"] = clonar_mat(seg["material_id"])
    s["extra_material_refs"] = [clonar_mat(r) for r in seg.get("extra_material_refs", [])]
    s["common_keyframes"] = []
    return s


def pista(tipo, plantilla):
    t = copy.deepcopy({k: v for k, v in plantilla.items() if k != "segments"})
    t.update({"id": CP.uid(), "segments": [], "type": tipo})
    d["tracks"].append(t)
    return t


# ---------------------------------------------------------------- palabras en la línea de tiempo (sigue sus cortes)
vsegs = [s for t in d["tracks"] if t["type"] == "video" for s in t["segments"]]
pal = []
for sgm in json.load(open(os.path.join(AQUI, "C6307.json"), encoding="utf-8"))["segments"]:
    for w in sgm["words"]:
        if w["s"] < DESDE:
            continue
        mid = (w["s"] + w["e"]) / 2 * US
        for s in vsegs:
            a, b = s["source_timerange"]["start"], s["source_timerange"]["start"] + s["source_timerange"]["duration"]
            if a <= mid < b:
                off = s["target_timerange"]["start"] - a
                pal.append([w["w"].strip(), max(w["s"] * US, a) + off, min(w["e"] * US, b) + off])
                break
pal.sort(key=lambda p: p[1])
for i, p in enumerate(pal):
    if i and pal[i - 1][0][-1] not in ".?!…" and p[0][:1].isupper() and len(p[0]) > 1:
        p[0] = p[0][0].lower() + p[0][1:]


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


FUNCION = set("y e o u ni de del la el los las un una unos unas que en a al con por para tu tus mi mis su sus se te me "
              "lo le les no es sin como si muy más ya".split())

# ---------------------------------------------------------------- cara: filtro de falsos (abajo o fuera) y suavizado
caras = json.load(open(os.path.join(AQUI, "caras.json"), encoding="utf-8"))
tt = np.array([c["t"] for c in caras])
ok = np.array(["x0" in c and c["y1"] > 0.05 and (c["x1"] - c["x0"]) > 0.06 for c in caras])
def serie(k):
    v = np.array([c.get(k, np.nan) for c in caras], float)
    v[~ok] = np.nan
    good = ~np.isnan(v)
    v = np.interp(tt, tt[good], v[good])
    return np.array([np.median(v[max(0, i - 3): i + 4]) for i in range(len(v))])   # mediana de ±0,75 s
CX0, CX1, CY1 = serie("x0"), serie("x1"), serie("y1")


def cara(t0, t1):
    """bordes de la cara (x0, x1) y altura del mentón entre t0 y t1 (segundos de la línea de tiempo = de la fuente)"""
    m = (tt >= t0 - 0.13) & (tt <= t1 + 0.13)
    if not m.any():
        m = np.abs(tt - t0) == np.abs(tt - t0).min()
    return CX0[m].min(), CX1[m].max(), np.median(CY1[m])


# ---------------------------------------------------------------- textos
LIGHT = ("C:/Users/USUARIO/AppData/Local/CapCut/User Data/Cache/effect/7483037248988990775/"
         "74a69527a749d812702af1bff10b81ad/font.ttf")
fnt = ImageFont.truetype(LIGHT, 1000)
a_, d_ = fnt.getmetrics()
txt_tracks = [t for t in E["tracks"] if t["type"] == "text"]
T_LADO = txt_tracks[0]["segments"][0]
T_ENF = next(s for t in txt_tracks for s in t["segments"] if json.loads(IX[s["material_id"]][1]["content"])["text"].startswith("y  estoy"))


def ancho(txt, esc):
    em = 6.19 / 1080 * max(W, H) * SIZE * esc / ((a_ + d_) / 1000)
    return max(fnt.getlength(l) for l in txt.split("\n")) / 1000 * em / W * 2


def alto(esc):
    return 6.19 / 1080 * max(W, H) * SIZE * esc / H * 2


def texto(track, plantilla, txt, ini, fin, esc, x, y):
    if fin - ini < q(0.2):
        return
    seg = clonar_seg(plantilla)
    m = IX[seg["material_id"]][1]
    content = json.loads(m["content"])
    st0 = copy.deepcopy(content["styles"][0])
    st0["range"] = [0, len(txt)]
    content.update({"text": txt, "styles": [st0]})
    base = json.loads(m.get("base_content") or "{}")
    if base.get("styles"):
        base["styles"] = [dict(base["styles"][0], range=[0, len(txt)])]
    base["text"] = txt
    m.update({"content": json.dumps(content, ensure_ascii=False, separators=(",", ":")),
              "base_content": json.dumps(base, ensure_ascii=False, separators=(",", ":")), "recognize_text": txt,
              "words": {"start_time": [0], "end_time": [int((fin - ini) / 1000)], "text": [txt]},
              "current_words": {"start_time": [], "end_time": [], "text": []}, "letter_spacing": LETRAS, "type": "text"})
    seg["clip"]["scale"] = {"x": esc, "y": esc}
    seg["clip"]["transform"] = {"x": round(float(x), 4), "y": round(float(y), 4)}
    seg["target_timerange"] = {"start": int(ini), "duration": int(fin - ini)}
    track["segments"].append(seg)


def fr(us):
    return q(us / US)


def buscar(frase):
    obj = [norm(x) for x in frase.split() if norm(x)]
    for i in range(len(pal) - len(obj) + 1):
        if all(norm(pal[i + k][0]) == obj[k] for k in range(len(obj))):
            return i, i + len(obj) - 1
    raise SystemExit(f"no encuentro: {frase}")


ENF = []
for frase, trozos in ENFASIS:
    i0, i1 = buscar(frase)
    fin = pal[i1][2] + 0.3 * US
    if i1 + 1 < len(pal):
        fin = min(fin, pal[i1 + 1][1] - 0.04 * US)
    ENF.append({"i0": i0, "i1": i1, "ini": fr(pal[i0][1] - 0.04 * US), "fin": fr(fin), "trozos": trozos})
en_enf = lambda t: next((e for e in ENF if e["ini"] <= t < e["fin"]), None)

tpl_track = txt_tracks[0]
t_izq, t_der, t_enf = pista("text", tpl_track), pista("text", tpl_track), pista("text", tpl_track)

# énfasis: al centro de la cara, sobre el pecho
for e in ENF:
    ws = pal[e["i0"]: e["i1"] + 1]
    grupos, k = [], 0
    for tz in (e["trozos"] or [" ".join(w[0] for w in ws)]):
        n = len([x for x in tz.split() if norm(x)])
        grupos.append((tz, ws[k: k + n])); k += n
    for j, (tz, g) in enumerate(grupos):
        tz = tz.rstrip(",;:")
        ini = max(e["ini"], fr(g[0][1]))
        fin = e["fin"] if j + 1 == len(grupos) else fr(grupos[j + 1][1][0][1])
        esc = ENF_ESC
        if ancho(tz, esc) > 1.6:      # una línea de hasta el 80 % del ancho; si no, dos parejas
            pw = tz.split()
            ops = [c for c in range(1, len(pw)) if norm(pw[c - 1]) not in FUNCION]
            c = min(ops, key=lambda c: max(ancho(" ".join(pw[:c]), esc), ancho(" ".join(pw[c:]), esc)))
            tz = " ".join(pw[:c]) + "\n" + " ".join(pw[c:])
            while ancho(tz, esc) > 1.6:
                esc -= 0.05
        x0, x1, ch = cara(ini / US, fin / US)
        w2 = ancho(tz, esc)
        x = max(-MARGEN + w2 / 2, min(MARGEN - w2 / 2, (x0 + x1) / 2))
        y = ch - 0.42 - alto(esc) * (tz.count("\n") + 1) / 2      # debajo del mentón, sobre el pecho
        texto(t_enf, T_ENF, tz, ini, fin, round(esc, 3), x, y)

# laterales: pareja izquierda | derecha a la altura del cuello, fuera de los énfasis
fuera = [p for p in pal if not en_enf(p[1] + 1)]
trozos, cur, lado = [], [], 0
for i, p in enumerate(fuera):
    cur.append(p)
    ult = i + 1 == len(fuera)
    sig = fuera[i + 1] if not ult else None
    salto = ult or en_enf((p[2] + sig[1]) / 2) is not None or sig[1] - p[2] > 0.45 * US
    # espacio de este lado según dónde está la cara mientras se dice el trozo
    cx0, cx1, _ = cara(cur[0][1] / US, (sig[2] if sig else p[2]) / US)
    tope = (cx0 - HUECO + MARGEN) if lado == 0 else (MARGEN - cx1 - HUECO)
    lleno = not ult and ancho(GAP.join(w[0] for w in cur + [sig]), LADO_ESC) > tope
    fin = salto or p[0][-1] in ".?!…,;:" or len(cur) == 3 or lleno
    if fin and not salto and not lleno and norm(p[0]) in FUNCION and p[0][-1] not in ".?!…,;:" and len(cur) < 3:
        fin = False
    if fin:
        resto = []
        if not salto and len(cur) > 1 and norm(p[0]) in FUNCION and p[0][-1] not in ".?!…,;:":
            resto = [cur.pop()]
        trozos.append((lado, cur))
        cur = resto
        lado = 0 if (p[0][-1] in ".?!…" or salto) else 1 - lado
def cabe(lado, ws):
    cx0, cx1, _ = cara(ws[0][1] / US, ws[-1][2] / US)
    return ancho(GAP.join(w[0] for w in ws), LADO_ESC) <= ((cx0 - HUECO + MARGEN) if lado == 0 else (MARGEN - cx1 - HUECO))


for i in range(len(trozos) - 1):   # ningún trozo termina en palabra de enlace (si cabe en el siguiente)
    (l1, w1), (l2, w2_) = trozos[i], trozos[i + 1]
    while len(w1) > 1 and norm(w1[-1][0]) in FUNCION and w1[-1][0][-1] not in ".?!…,;:" and w2_ and             w2_[0][1] - w1[-1][2] < 0.45 * US and cabe(l2, [w1[-1]] + w2_):
        w2_.insert(0, w1.pop())
trozos = [(l, w) for l, w in trozos if w]
for n, (lado, ws) in enumerate(trozos):
    ini = fr(ws[0][1])
    fin = fr(ws[-1][2] + 0.25 * US)
    for lado2, ws2 in trozos[n + 1:]:
        if lado2 == 0:
            fin = max(fr(ws[-1][2] + 0.1 * US), min(fr(ws2[0][1]), fr(ws[-1][2] + 1.2 * US)))
            break
    e = next((x for x in ENF if ini < x["ini"] < fin), None)
    if e:
        fin = e["ini"]
    txt = GAP.join(w[0] for w in ws)
    w2 = ancho(txt, LADO_ESC)
    x0, x1, ch = cara(ini / US, fin / US)
    if lado == 0:
        x = max(-MARGEN + w2 / 2, x0 - HUECO - w2 / 2)
    else:
        x = min(MARGEN - w2 / 2, x1 + HUECO + w2 / 2)
    y = ch - 0.16                                             # a la altura del cuello
    texto(t_izq if lado == 0 else t_der, T_LADO, txt, ini, fin, LADO_ESC, x, y)

# ---------------------------------------------------------------- color: su capa de ajuste del 1028, todo el video
total = max(s["target_timerange"]["start"] + s["target_timerange"]["duration"] for s in vsegs)
adj_t = next(t for t in E["tracks"] if t["type"] == "adjust")
at = pista("adjust", adj_t)
s = clonar_seg(adj_t["segments"][0])
s["target_timerange"] = {"start": 0, "duration": total}
# adaptado a este material: él está a contraluz (ventanas detrás) y su cara queda oscura con el grade del 1028
AJUSTE = {"brightness": 0.18, "shadow": 0.45, "highlight": -0.28}
for r in s["extra_material_refs"]:
    c, m = IX[r]
    if c == "effects" and m.get("type") in AJUSTE:
        m["value"] = AJUSTE[m["type"]]
at["segments"].append(s)
# la capa de ajuste va justo encima del video
d["tracks"].remove(at)
d["tracks"].insert(1, at)
for k, t in enumerate(d["tracks"]):
    t["segments"].sort(key=lambda s: s["target_timerange"]["start"])
    for a, b in zip(t["segments"], t["segments"][1:]):
        e = a["target_timerange"]["start"] + a["target_timerange"]["duration"]
        if e > b["target_timerange"]["start"]:
            a["target_timerange"]["duration"] = b["target_timerange"]["start"] - a["target_timerange"]["start"]
    for j, s in enumerate(t["segments"]):
        s["track_render_index"] = k
        if t["type"] == "text":
            s["render_index"] = 14000 + 100 * k + j

print(f"{len(t_izq['segments']) + len(t_der['segments'])} subtítulos a los lados, {len(t_enf['segments'])} de énfasis; color en {total / US:.1f} s")
if ESCRIBIR:
    print("respaldo:", CP.actualizar(NOMBRE, d))
else:
    os.makedirs(os.path.join(AQUI, "salida"), exist_ok=True)
    json.dump(d, open(os.path.join(AQUI, "salida", "draft_prueba.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("draft de prueba: salida/draft_prueba.json")
