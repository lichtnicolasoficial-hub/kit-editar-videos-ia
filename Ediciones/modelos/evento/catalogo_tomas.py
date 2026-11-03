# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Catalogo para elegir: los mejores planos del dia 2 que NO estan en su proyecto, en una cuadricula numerada por grupos.
Para cada clip candidato busca su mejor tramo de ~1,2 s con el analisis por cuadro (analisis\\<clip>.json: nitidez, luz,
movimiento dx/dy) y salta los segundos que ya salieron en el trailer. Quita los clips que ya usa el proyecto.
Uso: python catalogo_tomas.py  -> revision\\catalogo_N.jpg + revision\\catalogo.json (numero -> clip, segundo)"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas"))
from copiar_proyecto import D

CLIPS = json.load(open(os.path.join(AQUI, "..", "dia2_clips.json"), encoding="utf-8"))
ANA = os.path.join(AQUI, "..", "analisis")
OUT = os.path.join(AQUI, "revision"); TMP = os.path.join(OUT, "_tmp_cat"); os.makedirs(TMP, exist_ok=True)
GRUPOS = [  # (titulo, para que, clips candidatos) curados a mano sobre la 1a cuadricula (25-10)
    ("HIELO", "para los huecos de 38,9 s y 45,3 s", ["C6258", "6385", "6407", "6408", "6410", "6418", "6412", "6388", "6390",
                                                    "6396", "6453", "C6259", "6424", "6455"]),
    ("CALMA / FLUIR", "para el hueco de 74,6 s (\"...dejar que las cosas fluyan\")",
     ["6443", "6436", "6320", "C6253", "C6247", "6305", "6483", "6482", "6504", "6501"]),
    ("RESPIRACION Y EMOCION", "", ["6368", "C6239", "C6257", "6363", "6316", "6327", "6301", "6362", "6326", "6322"]),
    ("MANANA Y NOCHE", "", ["C6219", "1325", "C6231", "1326", "C6223", "6499", "6507", "6528"])]
POR_GRUPO = {"HIELO": 14, "CALMA / FLUIR": 10, "RESPIRACION Y EMOCION": 10, "MANANA Y NOCHE": 8}


def ruta(ref):
    for c in CLIPS:
        if (ref.startswith("C") and c["clip"] == ref) or (not ref.startswith("C") and c["clip"].endswith("_a6700_" + ref)):
            return c["path"]


# clips que ya usa el proyecto (cualquier segundo) y segundos del trailer
d = json.load(open(os.path.join(D, "Resumen Marca Dia 2", "draft_content.json"), encoding="utf-8"))
idx = {m["id"]: m for v in d["materials"].values() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
usados = {os.path.basename(idx[s["material_id"]].get("path", "")) for t in d["tracks"] if t["type"] == "video" for s in t["segments"]}
trailer = []
for ln in open(os.path.join(AQUI, "..", "..", "trailer", "v2", "analisis", "mapa_v2.txt"), encoding="utf-8"):
    m = re.match(r"\s*([\d.]+)\s+([\d.]+)\s+(\S+\.MP4)\s+src=\s*([\d.]+)", ln)
    if m:
        trailer.append((m.group(3), float(m.group(4)), float(m.group(4)) + float(m.group(2))))


def mejor_tramo(ref):
    f = os.path.join(ANA, f"{ref}.json" if ref.startswith("C") else f"a6700-{ref}.json")
    fr = json.load(open(f, encoding="utf-8"))["frames"]
    base = os.path.basename(ruta(ref))
    best = None
    for i in range(0, max(1, len(fr) - 12), 2):
        w = fr[i:i + 12]
        t0 = w[0]["t"]
        if any(n == base and t0 < e + 0.3 and t0 + 1.2 > s - 0.3 for n, s, e in trailer):
            continue
        mov = sum(abs(x["dx"]) + abs(x["dy"]) for x in w) / len(w)
        luz = sum(x["bright"] for x in w) / len(w)
        nit = sum(x["sharp"] for x in w) / len(w)
        if luz < (22 if ref[0].isdigit() and int(ref) >= 6459 else 45):  # la noche se acepta oscura
            continue
        sc = min(nit, 1500) / 1500 - 0.35 * mov - 0.004 * abs(luz - 115)
        if best is None or sc > best[0]:
            best = (sc, t0 + 0.3, mov, luz)
    return best


def cuadro(ref, t):
    o = os.path.join(TMP, f"{ref}_{t:07.2f}.jpg")
    if not os.path.exists(o):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", ruta(ref), "-frames:v", "1", "-vf",
                        "scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2", "-q:v", "3", o])
    return o


cat, n, vistos = [], 0, set()
for titulo, para, refs in GRUPOS:
    cands = []
    for r in refs:
        if r in vistos or not ruta(r) or os.path.basename(ruta(r)) in usados:
            continue
        b = mejor_tramo(r)
        if b:
            cands.append((b[0], r, b[1], b[2], b[3]))
    cands.sort(reverse=True)
    for sc, r, t, mov, luz in cands[:POR_GRUPO[titulo]]:
        n += 1; vistos.add(r)
        cat.append({"n": n, "grupo": titulo, "para": para, "clip": r, "t": round(t, 1), "mov": round(mov, 1), "luz": round(luz)})
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda c: cuadro(c["clip"], c["t"]), cat))

F = lambda s: ImageFont.truetype(__import__("plataforma").FUENTE, s)
f22, f30 = F(22), F(30)
W, H, COLS = 480, 270, 6
filas = []
for titulo, para, _ in GRUPOS:
    g = [c for c in cat if c["grupo"] == titulo]
    if not g:
        continue
    filas.append(("titulo", f"{titulo}   {para}"))
    for i in range(0, len(g), COLS):
        filas.append(("fila", g[i:i + COLS]))
alto = sum(52 if k == "titulo" else H + 8 for k, _ in filas) + 10
hoja = Image.new("RGB", (COLS * (W + 8) + 8, alto), (14, 14, 14))
dr = ImageDraw.Draw(hoja)
y = 8
for k, v in filas:
    if k == "titulo":
        dr.text((10, y + 10), v, font=f30, fill=(255, 200, 60)); y += 52; continue
    for i, c in enumerate(v):
        x = 8 + i * (W + 8)
        hoja.paste(Image.open(cuadro(c["clip"], c["t"])), (x, y))
        dr.rectangle([x, y, x + 64, y + 40], fill=(230, 40, 160)); dr.text((x + 8, y + 6), str(c["n"]), font=f30, fill="white")
        dr.rectangle([x, y + H - 30, x + W, y + H], fill=(0, 0, 0)); dr.text((x + 8, y + H - 27), f"{c['clip']} @{c['t']:g}s", font=f22, fill="white")
    y += H + 8
o = os.path.join(OUT, "catalogo_1.jpg")
hoja.save(o, quality=86)
json.dump(cat, open(os.path.join(OUT, "catalogo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(o, len(cat), "planos")
