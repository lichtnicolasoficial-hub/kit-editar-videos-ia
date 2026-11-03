"""Subtitles for a project whose voice comes from several audio files (narration + character lines), written INTO the
project (backup first, copiar_proyecto.actualizar), on one text track named "subtitulos" (a previous one is replaced).

Usage: python subtitulos_pistas.py "<proyecto>" <fuentes.json> [--prueba]      (CapCut closed, except with --prueba)
- fuentes.json: {"<audio file name as used in the project>": "<word list json>", ...}, paths relative to fuentes.json.
  Word lists: transcribe.py output ({"segments": [{"words": [{"w", "s", "e"}]}]}) or {"palabras": [{"w", "ini", "fin"}]},
  times in seconds of THAT audio file. Fix the words in the lists themselves (exact script text, brand names).
- every audio segment of a listed file maps its source range to the timeline, so cut or moved voice is followed;
  music and effects (not listed) are ignored.
- style and line rules as subtitulos_voz.py: the user's landscape captions ("0919 (2)", scale 1.75, low) for 16:9,
  reel template "1004 (2)" for vertical; lines <= 84 % of the width in the worst case, max 2 lines, never ending on
  a function word. No animations.
"""
import copy, json, os, re, sys
from PIL import ImageFont
import copiar_proyecto as CP

PRUEBA = "--prueba" in sys.argv  # only print the subtitles; nothing is written (works with CapCut open)
ARGS = [a for a in sys.argv[1:] if a != "--prueba"]
ORIG, FUENTES = ARGS[0], ARGS[1]
NUEVO = ORIG
if not PRUEBA:
    CP.capcut_cerrado()
FPS = 30
d = CP.cargar(ORIG)
W, H = d["canvas_config"]["width"], d["canvas_config"]["height"]
TPL = "0919 (2)" if W > H else "1004 (2)"
tpl = CP.cargar(TPL)
IDX = {m["id"]: (c, m) for c, l in tpl["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
t_track = next(t for t in tpl["tracks"] if t["type"] == "text")
if W > H:  # the user's most used landscape caption: scale 1.75 at y -0.453
    t_seg = next(s for s in t_track["segments"] if round(s["clip"]["scale"]["x"], 2) == 1.75
                 and round(s["clip"]["transform"]["y"], 3) == -0.453)
else:
    t_seg = t_track["segments"][0]
t_mat = IDX[t_seg["material_id"]][1]
style0 = json.loads(t_mat["content"])["styles"][0]
size, scale = style0.get("size", 10), t_seg["clip"]["scale"]["x"]
font_path = style0["font"]["path"]
fnt = ImageFont.truetype(font_path, 1000)
a_, d_ = fnt.getmetrics()
em = 6.19 / 1080 * max(W, H) * size * scale / ((a_ + d_) / 1000)  # worst case: sized on the long side
MAX_W = 0.84 * W


def ancho(txt):
    return fnt.getlength(txt) / 1000 * em


# ---------------------------------------------------------------- words on the edited timeline
fuentes = json.load(open(FUENTES, encoding="utf-8"))
base_dir = os.path.dirname(os.path.abspath(FUENTES))
mats = {m["id"]: m for c, l in d["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
def lista(p):
    t = json.load(open(os.path.join(base_dir, p), encoding="utf-8"))
    if "palabras" in t:
        return [(w["w"].strip(), w["ini"], w["fin"]) for w in t["palabras"]]
    return [(w["w"].strip(), w["s"], w["e"]) for s in t["segments"] for w in s.get("words", [])]
listas = {k: lista(v) for k, v in fuentes.items()}
palabras, usados = [], set()
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        nom = os.path.basename(mats[s["material_id"]].get("path", ""))
        if nom not in listas:
            continue
        a, b = s["source_timerange"]["start"], s["source_timerange"]["start"] + s["source_timerange"]["duration"]
        off = s["target_timerange"]["start"] - a
        for txt, ws, we in listas[nom]:
            mid = (ws + we) / 2 * 1e6
            if a <= mid < b and (nom, ws) not in usados:
                usados.add((nom, ws))
                palabras.append((txt, max(ws * 1e6, a) + off, min(we * 1e6, b) + off))
palabras.sort(key=lambda x: x[1])

# ---------------------------------------------------------------- group into subtitles (sentence, then size)
FUNCION = set("y e o u ni de del la el los las un una unos unas que en a al con por para tu tus mi mis su sus se te me "
               "lo le les no es sin como si muy más ha has han he hemos hay ese esa este esta".split())


def limpia(w):
    return re.sub(r"[^\wáéíóúñü]", "", w.lower())


def puede_cerrar(ws):  # a subtitle never ends on a function word ("...de" / "...que" / "...no")
    return limpia(ws[-1][0]) not in FUNCION


def w_txt(ws):
    return ancho(" ".join(x[0] for x in ws))


subs, cur = [], []
for i, p in enumerate(palabras):
    cur.append(p)
    ult = i + 1 == len(palabras)
    fin_frase = p[0][-1] in ".?!" or (p[0][-1] == "…" and (ult or palabras[i + 1][1] - p[2] > 0.3e6))
    coma = p[0][-1] in ",;:"
    pausa = not ult and palabras[i + 1][1] - p[2] > 0.45e6
    w = w_txt(cur)
    if ult or fin_frase or (coma and w > 0.9 * MAX_W) or (pausa and w > 0.6 * MAX_W and puede_cerrar(cur)):
        subs.append(cur)
        cur = []
    elif w > 1.85 * MAX_W:  # too long with no comma: close at the last word that can end a subtitle
        k = next((j for j in range(len(cur) - 1, 0, -1) if puede_cerrar(cur[:j])), len(cur) - 1)
        subs.append(cur[:k])
        cur = cur[k:]


def partir(ws):
    """One line if it fits, else two lines balanced by width (never ending a line on a short function word)."""
    txt = " ".join(x[0] for x in ws)
    if ancho(txt) <= MAX_W:
        return txt
    mejor = None
    for k in range(1, len(ws)):
        l1, l2 = " ".join(x[0] for x in ws[:k]), " ".join(x[0] for x in ws[k:])
        if max(ancho(l1), ancho(l2)) > MAX_W:
            continue
        pena = (abs(ancho(l1) - ancho(l2)) + (MAX_W if limpia(ws[k - 1][0]) in FUNCION else 0)
                - (0.5 * MAX_W if ws[k - 1][0][-1] in ",;:" else 0))  # a comma is the best place for the break
        if mejor is None or pena < mejor[0]:
            mejor = (pena, f"{l1}\n{l2}")
    return mejor[1] if mejor else txt


# split any subtitle that cannot fit in two lines
final = []
for ws in subs:
    pila = [ws]
    while pila:
        x = pila.pop(0)
        t = partir(x)
        if "\n" not in t and ancho(t) > MAX_W or any(ancho(l) > MAX_W for l in t.split("\n")):
            # in two subtitles: after a comma if there is one, never after a function word, else balanced
            def pena_k(k):
                return (abs(w_txt(x[:k]) - w_txt(x[k:])) + (2 * MAX_W if not puede_cerrar(x[:k]) else 0)
                        - (MAX_W if x[k - 1][0][-1] in ",;:" else 0))
            k = min(range(1, len(x)), key=pena_k)
            pila[:0] = [x[:k], x[k:]]
        else:
            final.append((x, t))


def fr(us):
    return round(round(us / 1e6 * FPS) * 1e6 / FPS)


# ---------------------------------------------------------------- text track
MAT = d["materials"]
track = copy.deepcopy({k: v for k, v in t_track.items() if k != "segments"})
track.update({"id": CP.uid(), "segments": []})
for n, (ws, txt) in enumerate(final):
    ini = fr(ws[0][1])
    sig = final[n + 1][0][0][1] if n + 1 < len(final) else None
    fin = fr(sig) if sig is not None and sig - ws[-1][2] < 0.8e6 else fr(ws[-1][2] + 0.3e6)
    fin = max(fin, ini + fr(0.5e6))
    if sig is not None:
        fin = min(fin, fr(sig))
    m = copy.deepcopy(t_mat)
    content = json.loads(m["content"])
    st = copy.deepcopy(style0)
    st["range"] = [0, len(txt)]
    content.update({"text": txt, "styles": [st]})
    base = json.loads(m.get("base_content") or "{}")
    if base.get("styles"):
        base["styles"] = [dict(base["styles"][0], range=[0, len(txt)])]
    base["text"] = txt
    t0 = ws[0][1]
    s_, e_, x_ = [], [], []
    for i, (w, a, b) in enumerate(ws):
        if i:
            s_.append(e_[-1]); e_.append(e_[-1]); x_.append(" ")
        s_.append(int((a - t0) / 1000)); e_.append(int((b - t0) / 1000)); x_.append(w)
    m.update({"id": CP.uid(), "content": json.dumps(content, ensure_ascii=False, separators=(",", ":")),
              "base_content": json.dumps(base, ensure_ascii=False, separators=(",", ":")), "recognize_text": txt,
              "recognize_task_id": "", "words": {"start_time": s_, "end_time": e_, "text": x_}, "current_words": {}})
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
    seg.update({"id": CP.uid(), "material_id": m["id"], "extra_material_refs": refs,
                "target_timerange": {"start": ini, "duration": fin - ini}, "render_index": 14000 + n,
                "track_render_index": len(d["tracks"]), "common_keyframes": []})
    track["segments"].append(seg)
track["name"] = "subtitulos"
d["tracks"] = [t for t in d["tracks"] if not (t["type"] == "text" and t.get("name") == "subtitulos")] + [track]
if not PRUEBA:
    print("respaldo:", CP.actualizar(ORIG, d))
widest = max(max(ancho(l) for l in t.split("\n")) for _, t in final) / W
print(f"{'PRUEBA' if PRUEBA else 'OK'} {NUEVO}: {len(final)} subtitulos | linea mas ancha {widest:.0%} del ancho "
      f"(peor caso) | plantilla {TPL}")
for s in track["segments"]:
    m = next(x for x in MAT["texts"] if x["id"] == s["material_id"])
    a = s["target_timerange"]["start"] / 1e6
    print(f"  {a:6.2f}-{a + s['target_timerange']['duration'] / 1e6:6.2f}  {m['recognize_text']!r}")
