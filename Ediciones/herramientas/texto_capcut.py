"""How wide CapCut really draws a text (as a fraction of the canvas width), and how to make a subtitle fit the frame.

Calibrated 2026-10-14 on the user's export of "Reel Persona - Dia 10 de 10" (1080x1920, clip scale 1.7):
"de entrenamiento" (Montserrat Light 10) is 781 px of ink and "distracciones" (Caslon italic 16) 888 px.
CapCut sizes every font by its line height (ascent + descent): line height = 6.19 px per (font size x clip scale)
on a 1080-wide canvas, so a font with a tall line (Montserrat, 1.219 em) draws smaller letters than Caslon (1.0 em).
My previews used to draw these texts 1.5-1.9x too small, which is how hooks ended up wider than the screen.

Module: lineas(content, escala) -> width of each line; ajustar(content, escala, ...) -> (text with line breaks, scale);
em_px(font_path, size, scale, W); contenido(text, runs, gancho) -> content dict for Persona's runs (subtitulos_mixtos).
Check a project: python texto_capcut.py "<project>"  -> its widest subtitles.
"""
import json, os
from itertools import combinations
from PIL import ImageFont

FX = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Cache", "effect")
LINEA = 6.19 / 1080  # line height per (size x scale), as a fraction of the canvas width
MAX_ANCHO = float(os.environ.get("SUBS_MAX_ANCHO", "0.84"))  # widest line the user accepted ("sin / distracciones" = 0.82 at scale 1.7)
# 15-12-2026, ads in 3:4 (formats 04 and 17): they are cropped later to 1:1 (keeps y 240-1680) and 9:16 (keeps x 180-1260 of 1440),
# so subtitles use SUBS_MAX_ANCHO=0.64 (920 px, 80 px inside the 9:16 crop) and stay above y 1640. The ad scripts set it.
# Persona's styles: CapCut font path (under the effect cache), size, italic
ESTILOS = {"light": ("7483037248988990775/74a69527a749d812702af1bff10b81ad/font.ttf", 10, False),
           "bold": ("7415664293070343429/166fa18cb4a14910b2f70db3d60274d6/Montserrat-Bold.otf", 10, False),
           "serif": ("7215802689521717761/871f158f061e68ff6d2043f5b5300b69/Adobe CaslonPro-Semibold.otf", 16, True),
           "bebas": ("7202157258367570434/7034e576e7eef84cd3f62da9113880f4/BebasNeue-Regular.ttf", 17, False)}
FUNCION = set("y e o u ni de del la el los las un una unos unas que en a al con por para tu tus mi mis su sus se te me "
              "lo le les no es sin como si".split())
_cache = {}


def _font(path):
    p = path if os.path.isabs(path) else os.path.join(FX, path)
    if p not in _cache:
        f = ImageFont.truetype(p, 1000)
        a, d = f.getmetrics()
        _cache[p] = (f, (a + d) / 1000)
    return _cache[p]


def em_px(path, size, scale, W):
    """Pixel size of the em of this font at a CapCut font size and clip scale, on a canvas W pixels wide."""
    _, lh = _font(path)
    return LINEA * W * size * scale / lh


def tamano_run(estilo, seg, gancho=False):
    """Font size of one of Persona's runs (same rule as build_draft.text_material)."""
    if estilo == "serif" and (gancho or seg.isupper()):
        return 12
    return ESTILOS[estilo][1]


def contenido(text, runs, gancho=False):
    """CapCut-like content {"text", "styles"} for a subtitle made of Persona's runs [{"a", "b", "estilo"}]."""
    styles = []
    for k, r in enumerate(runs):
        a = 0 if k == 0 else r["a"]
        b = runs[k + 1]["a"] if k + 1 < len(runs) else len(text)
        styles.append({"range": [a, b], "font": {"path": ESTILOS[r["estilo"]][0]},
                       "size": tamano_run(r["estilo"], text[r["a"]:r["b"]], gancho), "italic": ESTILOS[r["estilo"]][2]})
    return {"text": text, "styles": styles}


def _medidor(content, escala):
    """Width of text[i0:i1] (edge spaces ignored), as a fraction of the canvas width."""
    text = content["text"]
    st_of, last = [None] * len(text), 0
    for k, st in enumerate(content["styles"]):
        a, b = st["range"]
        for i in range(a, min(b, len(text))):
            st_of[i] = k
    for i in range(len(text)):
        st_of[i] = last = st_of[i] if st_of[i] is not None else last
    fonts = [(_font(st["font"]["path"])[0], em_px(st["font"]["path"], st["size"], escala, 1.0) / 1000)
             for st in content["styles"]]

    def ancho(i0, i1):
        while i0 < i1 and text[i0].isspace():
            i0 += 1
        while i1 > i0 and text[i1 - 1].isspace():
            i1 -= 1
        w, j = 0.0, i0
        while j < i1:  # the italic lean and the side bearings cancel out (measured on "distracciones")
            k, e = st_of[j], j
            while e < i1 and st_of[e] == k:
                e += 1
            f, sc = fonts[k]
            w += f.getlength(text[j:e]) * sc
            j = e
        return w
    return ancho


def lineas(content, escala):
    """Width (fraction of the canvas width) of each line of a CapCut text content {"text", "styles"[range, size, font]}."""
    text, ancho = content["text"], _medidor(content, escala)
    out, i0 = [], 0
    for i, ch in enumerate(text + "\n"):
        if ch == "\n":
            out.append(round(ancho(i0, i), 3))
            i0 = i + 1
    return out


def ajustar(content, escala, max_ancho=MAX_ANCHO, max_lineas=2, gancho=False, escala_min=1.0):
    """Line breaks and scale so that no line is wider than max_ancho. Spaces/line breaks are swapped 1:1, so the
    style ranges stay valid. Subtitles: one more line costs as much as shrinking 10 % (Persona's "sin / distracciones":
    a small word over a big serif word is her look, odd sizes are not). Hooks keep their own line breaks, may split
    a line that does not fit (after punctuation, never ending on "de/que/y...") and shrink more readily (to escala_min).
    Returns (text, scale)."""
    text = content["text"]
    ancho = _medidor(content, 1.0)
    grupos, i = [], 0
    while i < len(text):  # runs of whitespace between words = possible line breaks
        if text[i].isspace():
            j = i
            while j < len(text) and text[j].isspace():
                j += 1
            if i > 0 and j < len(text):
                grupos.append((i, j))
            i = j
        else:
            i += 1
    orig = {g for g, (a, b) in enumerate(grupos) if "\n" in text[a:b]}
    best = None
    for k in range(len(orig) if gancho else 0, min(max_lineas - 1, len(grupos)) + 1):
        for combo in combinations(range(len(grupos)), k):
            if gancho and not orig.issubset(combo):  # the hook's own breaks are where the sentence breathes
                continue
            bounds, s = [], 0
            for g in combo:
                bounds.append((s, grupos[g][0]))
                s = grupos[g][1]
            bounds.append((s, len(text)))
            ws = [ancho(a, b) * escala for a, b in bounds]
            f = min(1.0, max_ancho / max(ws))
            cost = 10 * k + (40 if gancho else 100) * (1 - f) + (4 * (max(ws) - min(ws)) if k else 0)
            cost += 100 if escala * f < escala_min else 0
            if gancho:
                for (a, b), g in zip(bounds[:-1], combo):
                    last = text[a:b].split()[-1].lower().strip(",.:;")
                    cost += 6 if last in FUNCION else 0
                    cost -= 3 if text[a:b].rstrip()[-1:] in ",.:;?!…" else 0
                    cost -= 4 if g in orig else 0
            if best is None or cost < best[0]:
                best = (cost, combo, escala * f)
    _, combo, sc = best
    out = list(text)
    for g, (a, b) in enumerate(grupos):
        for i in range(a, b):
            out[i] = " "
        if g in combo:
            out[b - 1] = "\n"
    return "".join(out), round(sc, 3)


if __name__ == "__main__":
    import sys
    D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
    d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
    M = {m["id"]: m for m in d["materials"]["texts"]}
    rows = []
    for t in d["tracks"]:
        if t["type"] == "text":
            for s in t["segments"]:
                c = json.loads(M[s["material_id"]]["content"])
                rows.append((max(lineas(c, s["clip"]["scale"]["x"])), s["target_timerange"]["start"] / 1e6,
                             c["text"].replace("\n", " / "), s["clip"]["scale"]["x"]))
    for w, t, txt, sc in sorted(rows, reverse=True)[:int(sys.argv[2]) if len(sys.argv) > 2 else 15]:
        print(f"{w:5.2f}  {t:6.2f}s  esc {sc:.2f}  {txt}")
