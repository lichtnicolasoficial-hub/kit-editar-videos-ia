# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Tablero del orden de planos del resumen del día 2: una fila por acto con el cuadro real de cada plano.
IA (frame to frame) = par inicio→fin con borde magenta; IA lenta (FPS Boost) = borde cian;
IA hibrida (video real + imagen de referencia, metodo ermanito) = borde naranja; rafaga de imagenes IA = borde verde;
TRAILER en rojo si el segundo ya salió en el trailer de los 3 días (mapa_v2; el dron se puede repetir).
También guarda los cuadros de inicio/fin de cada IA a 1080p en frame_to_frame\\subir\\.
Uso: python tablero_plan.py [plan.json]  -> tablero_<plan>.jpg"""
import glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PLAN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "plan_dia2_v0.json")
plan = json.load(open(PLAN, encoding="utf-8"))
CLIPS = json.load(open(os.path.join(AQUI, "..", "dia2_clips.json"), encoding="utf-8"))
MAPA = os.path.join(AQUI, "..", "..", "trailer", "v2", "analisis", "mapa_v2.txt")
LOGO = glob.glob(os.path.join(os.environ["USERPROFILE"], "Desktop", "<carpeta del material>", "8 Graficos y logos", "*.png"))
TMP = os.path.join(AQUI, "hojas", "_tmp_plan"); os.makedirs(TMP, exist_ok=True)
SUBIR = os.path.join(AQUI, "frame_to_frame", "subir"); os.makedirs(SUBIR, exist_ok=True)
TW, TH = 224, 126


def ruta(ref):
    if ref.startswith("DJI"):
        return glob.glob("<ruta de tu archivo>")[0]
    for c in CLIPS:
        if (ref.startswith("C") and c["clip"] == ref) or (not ref.startswith("C") and c["clip"].endswith("_a6700_" + ref)):
            return c["path"]
    raise KeyError(ref)


usados = []  # (archivo, ini, fin) del trailer
for ln in open(MAPA, encoding="utf-8"):
    m = re.match(r"\s*([\d.]+)\s+([\d.]+)\s+(\S+\.MP4)\s+src=\s*([\d.]+)", ln)
    if m and "DJI" not in m.group(3):
        dur, f, s = float(m.group(2)), m.group(3), float(m.group(4))
        usados.append((f, s, s + dur))


def en_trailer(ref, t):
    if ref.startswith("DJI") or ref == "LOGO":
        return False
    f = os.path.basename(ruta(ref))
    return any(f == u[0] and u[1] - 0.6 <= t <= u[2] + 0.6 for u in usados)


def cuadro(ref, t, w=TW, h=TH, nombre=None):
    o = nombre or os.path.join(TMP, f"{ref}_{t:07.2f}_{w}.jpg")
    if not os.path.exists(o):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", ruta(ref), "-frames:v", "1", "-vf",
                        f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2",
                        "-q:v", "3", o])
    return o


# lista de celdas por acto
filas, trabajos = [], []
for a in plan["actos"]:
    celdas = []
    for p in a["planos"]:
        if isinstance(p, dict) and "ini" in p:
            celdas.append(("ia", p))
            for k in ("ini", "fin"):
                trabajos.append((p[k][0], p[k][1]))
                trabajos.append((p[k][0], p[k][1], 1920, 1080, os.path.join(SUBIR, f"{p['ia']}_{k}.jpg")))
        elif isinstance(p, dict) and "lenta" in p:
            celdas.append(("lenta", p)); trabajos.append((p["lenta"], p["t"]))
        elif isinstance(p, dict) and "hibrida" in p:  # video real + imagen de referencia (metodo ermanito)
            celdas.append(("hibrida", p))
            trabajos += [(p["hibrida"], p["t"]), tuple(p["ref"]),
                         (*p["ref"], 1920, 1080, os.path.join(SUBIR, f"{p['ia']}_ref.jpg"))]
        elif isinstance(p, dict) and "rafaga" in p:  # imagenes IA de 0,3 s sobre un cuadro real
            celdas.append(("rafaga", p))
            trabajos += [(p["rafaga"], p["t"]), (p["rafaga"], p["t"], 1920, 1080, os.path.join(SUBIR, f"{p['ia']}_base.jpg"))]
        else:
            celdas.append(("real", p))
            if p[0] != "LOGO":
                trabajos.append((p[0], p[1]))
    filas.append((a, celdas))
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda x: cuadro(*x), trabajos))

F = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s)
f12, f14, f18, f22 = F(13), F(15), F(19), F(24)
LW, PAD, COLS = 300, 6, 12
MAG, CIAN, ROJO = (230, 40, 160), (40, 200, 230), (230, 40, 40)
NAR, VERDE = (255, 150, 30), (60, 210, 90)


def celda_img(tipo, p):
    if tipo == "ia":
        a = Image.open(cuadro(*p["ini"])); b = Image.open(cuadro(*p["fin"]))
        im = Image.new("RGB", (2 * TW + 30, TH + 22), MAG)
        im.paste(a, (3, 19)); im.paste(b, (TW + 27, 19))
        d = ImageDraw.Draw(im)
        d.text((5, 1), f"{p['ia']} · {p['nota']}", font=f14, fill="white")
        d.text((TW + 8, 19 + TH // 2 - 12), "→", font=f22, fill="white")
        return im, 2
    if tipo == "hibrida":
        a = Image.open(cuadro(p["hibrida"], p["t"])); b = Image.open(cuadro(*p["ref"]))
        im = Image.new("RGB", (2 * TW + 30, TH + 22), NAR)
        im.paste(a, (3, 19)); im.paste(b, (TW + 27, 19))
        d = ImageDraw.Draw(im)
        d.text((5, 1), f"{p['ia']} · {p['nota']}", font=f14, fill="black")
        d.text((TW + 8, 19 + TH // 2 - 12), "+", font=f22, fill="black")
        return im, 2
    if tipo == "rafaga":
        im = Image.new("RGB", (TW + 6, TH + 22), VERDE)
        im.paste(Image.open(cuadro(p["rafaga"], p["t"])), (3, 19))
        ImageDraw.Draw(im).text((5, 1), f"{p['ia']} · {p['nota']}", font=f14, fill="black")
        return im, 1
    if tipo == "lenta":
        im = Image.new("RGB", (TW + 6, TH + 22), CIAN)
        im.paste(Image.open(cuadro(p["lenta"], p["t"])), (3, 19))
        ImageDraw.Draw(im).text((5, 1), f"IA lenta · {p['lenta']}", font=f14, fill="black")
        return im, 1
    ref, t = p[0], p[1]
    im = Image.new("RGB", (TW + 6, TH + 22), (35, 35, 35))
    if ref == "LOGO":
        lg = Image.new("RGB", (TW, TH), (0, 0, 0))
        if LOGO:
            L = Image.open(LOGO[0]).convert("RGBA"); L.thumbnail((TW - 40, TH - 30))
            lg.paste(L, ((TW - L.width) // 2, (TH - L.height) // 2), L)
        im.paste(lg, (3, 19)); ImageDraw.Draw(im).text((5, 1), "LOGO Marca", font=f14, fill="white")
        return im, 1
    im.paste(Image.open(cuadro(ref, t)), (3, 19))
    d = ImageDraw.Draw(im)
    d.text((5, 1), f"{ref} @{t:g}s", font=f14, fill="white")
    if len(p) > 2:
        d.rectangle([3, 19 + TH - 26, TW + 3, 19 + TH], fill=(0, 0, 0)); d.text((10, 19 + TH - 24), p[2], font=f18, fill="white")
    if en_trailer(ref, t):
        d.rectangle([0, 0, TW + 5, TH + 21], outline=ROJO, width=4); d.text((TW - 70, 1), "TRAILER", font=f14, fill=ROJO)
    return im, 1


CW = TW + 6 + PAD
bloques = []
for a, celdas in filas:
    imgs = [celda_img(*c) for c in celdas]
    lineas, fila, uso = [], [], 0
    for im, n in imgs:
        if uso + n > COLS:
            lineas.append(fila); fila, uso = [], 0
        fila.append(im); uso += n
    lineas.append(fila)
    h = len(lineas) * (TH + 22 + PAD) + PAD
    blk = Image.new("RGB", (LW + COLS * CW + PAD, max(h, 150)), (18, 18, 18))
    d = ImageDraw.Draw(blk)
    d.text((10, 8), f"{a['t']} s", font=f22, fill=(255, 200, 60))
    d.text((10, 38), a["nombre"], font=f18, fill="white")
    y = 66
    palabras, ln = a["linea"].split(), ""
    for w in palabras:
        if d.textlength(ln + " " + w, font=f12) > LW - 20:
            d.text((10, y), ln.strip(), font=f12, fill=(190, 190, 190)); y += 17; ln = ""
        ln += " " + w
    d.text((10, y), ln.strip(), font=f12, fill=(190, 190, 190))
    for i, fila in enumerate(lineas):
        x = LW
        for im in fila:
            blk.paste(im, (x, PAD + i * (TH + 22 + PAD))); x += im.width + PAD
    bloques.append(blk)

W = max(b.width for b in bloques)
total = Image.new("RGB", (W, sum(b.height + 4 for b in bloques) + 50), (8, 8, 8))
d = ImageDraw.Draw(total)
d.text((10, 10), plan["titulo"] + "   ·   magenta = IA frame to frame   ·   naranja = IA hibrida (video real + IA)   ·   verde = rafaga de imagenes IA"
       "   ·   cian = IA camara lenta   ·   rojo = ya salio en el trailer   ·   NEGATIVO / DESTELLO = CapCut, sin creditos",
       font=f18, fill="white")
y = 50
for b in bloques:
    total.paste(b, (0, y)); y += b.height + 4
out = os.path.join(AQUI, "tablero_" + os.path.splitext(os.path.basename(PLAN))[0] + ".jpg")
total.save(out, quality=86)
print(out, total.size)
