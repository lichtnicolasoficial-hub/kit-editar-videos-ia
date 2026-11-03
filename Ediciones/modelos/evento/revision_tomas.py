# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Revision toma por toma de un plan: 3 cuadros grandes por toma (t, t+0,5, t+1) y sus medidas
(movimiento, nitidez y luz como herramientas\\estabilidad.py; reglas: movida > 2,6 px, oscura < 40, borrosa < 120).
Uso: python revision_tomas.py plan_dia2_v2.json  -> revision\\<plan>_acto_<id>.jpg + revision\\<plan>_medidas.json"""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PLAN = sys.argv[1]
NOMBRE = os.path.splitext(os.path.basename(PLAN))[0]
plan = json.load(open(os.path.join(AQUI, PLAN), encoding="utf-8"))
CLIPS = json.load(open(os.path.join(AQUI, "..", "dia2_clips.json"), encoding="utf-8"))
OUT = os.path.join(AQUI, "revision"); TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)
FW, FH = 400, 226  # alto par: con 225 el escalado redondea a 226 y el pad falla
DUR = {"1": 0.5, "10": 0.4}  # lo que dura la toma en el montaje; el resto ~1,2 s


def ruta(ref):
    if ref.startswith("DJI"):
        return glob.glob("<ruta de tu archivo>")[0]
    for c in CLIPS:
        if (ref.startswith("C") and c["clip"] == ref) or (not ref.startswith("C") and c["clip"].endswith("_a6700_" + ref)):
            return c["path"]
    raise KeyError(ref)


def medir(ref, a, d):  # copiado de herramientas\estabilidad.py
    W, H = 320, 180
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(d), "-i", ruta(ref), "-vf", f"fps=15,scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    win = np.outer(np.hanning(H), np.hanning(W))
    mov = []
    for x, y in zip(f, f[1:]):
        X, Y = np.fft.fft2(x * win), np.fft.fft2(y * win)
        r = np.fft.ifft2(X * np.conj(Y) / (np.abs(X * np.conj(Y)) + 1e-9)).real
        i, j = np.unravel_index(np.argmax(r), r.shape)
        i, j = (i - H if i > H // 2 else i), (j - W if j > W // 2 else j)
        mov.append(np.hypot(i, j))
    return float(np.mean(mov)), float(np.mean([ndimage.laplace(x).var() for x in f])), float(f.mean())


def cuadro(ref, t):
    o = os.path.join(TMP, f"{ref}_{t:07.2f}.jpg")
    for tt in (t, t - 0.4, t - 0.8):  # t+1 puede caer despues del final del clip
        if os.path.exists(o):
            break
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(tt, 0):.3f}", "-i", ruta(ref), "-frames:v", "1", "-vf",
                        f"scale={FW}:{FH}:force_original_aspect_ratio=decrease,pad={FW}:{FH}:(ow-iw)/2:(oh-ih)/2", "-q:v", "3", o])
    return o


# tomas: (acto, etiqueta, [(ref, t) x3], medir?)
tomas = []
for a in plan["actos"]:
    for p in a["planos"]:
        if isinstance(p, dict) and "ini" in p:
            tomas.append((a, f"{p['ia']} {p['nota']}", [tuple(p["ini"]), tuple(p["fin"])], None))
        elif isinstance(p, dict) and "hibrida" in p:
            tomas.append((a, f"{p['ia']} {p['nota']}", [(p["hibrida"], p["t"]), (p["hibrida"], p["t"] + 2), tuple(p["ref"])], None))
        elif isinstance(p, dict) and "rafaga" in p:
            tomas.append((a, f"{p['ia']} {p['nota']}", [(p["rafaga"], p["t"])], None))
        elif isinstance(p, dict) and "lenta" in p:
            tomas.append((a, f"lenta {p['lenta']} @{p['t']:g} ({p['nota']})", [(p["lenta"], p["t"] + k) for k in (0, 0.5, 1)], (p["lenta"], p["t"], 1.0)))
        elif p[0] != "LOGO":
            d = DUR.get(a["id"], 1.2)
            tomas.append((a, f"{p[0]} @{p[1]:g}" + (f" [{p[2]}]" if len(p) > 2 else ""), [(p[0], p[1] + k) for k in (0, 0.5, 1)], (p[0], p[1], d)))

CACHE = os.path.join(OUT, "_medidas_cache.json")
cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
clave = lambda m: f"{m[0]}|{m[1]}|{m[2]}"
with ThreadPoolExecutor(6) as ex:
    list(ex.map(lambda rt: cuadro(*rt), {rt for tm in tomas for rt in tm[2]}))
    nuevas = {clave(tm[3]) for tm in tomas if tm[3] and clave(tm[3]) not in cache}
    for k, v in zip(nuevas, ex.map(lambda k: medir(k.split("|")[0], float(k.split("|")[1]), float(k.split("|")[2])), nuevas)):
        cache[k] = v
json.dump(cache, open(CACHE, "w", encoding="utf-8"))
medidas = [cache[clave(tm[3])] if tm[3] else None for tm in tomas]

F = lambda s: ImageFont.truetype(__import__("plataforma").FUENTE, s)
f16, f20, f26 = F(16), F(20), F(26)
CW, LH, PAD = 3 * FW + 8, 28, 8
res = {}
for a in plan["actos"]:
    idx = [i for i, tm in enumerate(tomas) if tm[0] is a]
    if not idx:
        continue
    filas = (len(idx) + 1) // 2
    hoja = Image.new("RGB", (2 * CW + 3 * PAD, 70 + filas * (FH + LH + PAD)), (16, 16, 16))
    d = ImageDraw.Draw(hoja)
    d.text((PAD, 8), f"{a['t']} s  ·  {a['nombre']}", font=f26, fill=(255, 200, 60))
    d.text((PAD, 40), a["linea"][:230], font=f16, fill=(200, 200, 200))
    for n, i in enumerate(idx):
        _, etq, cuadros, med = tomas[i]
        x, y = PAD + (n % 2) * (CW + PAD), 70 + (n // 2) * (FH + LH + PAD)
        for k, rt in enumerate(cuadros):
            hoja.paste(Image.open(cuadro(*rt)), (x + k * (FW + 4), y + LH))
        txt, malo = f"{n + 1}. {etq}", False
        if medidas[i]:
            mv, nit, luz = medidas[i]
            malo = mv > 2.6 or luz < 40 or nit < 120
            txt += f"   mov {mv:.1f}  nit {nit:.0f}  luz {luz:.0f}" + ("  <<" if malo else "")
            res[f"{a['id']}.{n + 1} {etq}"] = {"mov": round(mv, 2), "nit": round(nit), "luz": round(luz), "malo": malo}
        d.rectangle([x, y, x + CW - 8, y + LH - 2], fill=(150, 30, 30) if malo else (40, 40, 40))
        d.text((x + 6, y + 4), txt, font=f20, fill="white")
    hoja.save(os.path.join(OUT, f"{NOMBRE}_acto_{int(a['id']):02d}.jpg"), quality=85)
json.dump(res, open(os.path.join(OUT, f"{NOMBRE}_medidas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in res.items():
    if v["malo"]:
        print("MALA", k, v)
print("hojas en", OUT)
