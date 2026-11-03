# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Review sheets for montaje.json: per clip shot, frames at in / middle / out with the 9:16 crop window drawn. Also checks
the shot fits inside its file. Usage: python verificar_planos.py [rows_per_sheet]  -> hojas/plan_NN.jpg"""
import io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
IDX = json.load(open("indice_medios.json", encoding="utf-8"))
M = json.load(open("montaje.json", encoding="utf-8"))["planos"]
ROWS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
H = 200
font = ImageFont.truetype("arial.ttf", 14)
def path(c): return IDX[c][0] if c in IDX else c
def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", p], capture_output=True, text=True).stdout)
    s = j["streams"][0]; w, h = s["width"], s["height"]
    rot = next((abs(int(x.get("rotation", 0))) for x in s.get("side_data_list", []) if "rotation" in x), 0)
    if rot in (90, 270): w, h = h, w
    return w, h, float(j["format"]["duration"])
def frame(p, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t,0):.2f}", "-i", p, "-frames:v", "1", "-vf", f"scale=-2:{H}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB") if r.stdout else Image.new("RGB", (int(H*16/9), H), (90, 0, 0))
clips = [m for m in M if m["tipo"] == "clip"]
info = {}
def job(m):
    p = path(m["clip"]); w, h, dur = probe(p); d = m["t1"] - m["t0"]
    ims = [frame(p, t) for t in (m["in"] + 0.05, m["in"] + d / 2, m["in"] + d - 0.05)]
    return m["n"], (p, w, h, dur, d, ims)
with ThreadPoolExecutor(4) as ex:
    for n, v in ex.map(job, clips): info[n] = v
problemas = []
rows = []
for m in clips:
    p, w, h, dur, d, ims = info[m["n"]]
    if m["in"] + d > dur: problemas.append(f"#{m['n']} {m['clip']}: pide hasta {m['in']+d:.1f}s y el archivo dura {dur:.1f}s")
    tiles = []
    for im in ims:
        dr = ImageDraw.Draw(im)
        if w > h and m["cx"] is not None:
            cw = im.height * 9 / 16; x0 = min(max(m["cx"] * im.width - cw / 2, 0), im.width - cw)
            dr.rectangle([x0, 0, x0 + cw, im.height - 1], outline=(255, 255, 0), width=3)
        tiles.append(im)
    lab = Image.new("RGB", (300, H), (25, 25, 25)); dl = ImageDraw.Draw(lab)
    txt = f"#{m['n']}  t {m['t0']:.2f}-{m['t1']:.2f} ({d:.2f}s)\n{m['clip'].split('/')[-1][:34]}\nin {m['in']}  cx {m['cx']}\n{w}x{h} dur {dur:.0f}s\n{m['nota'][:40]}"
    dl.multiline_text((6, 8), txt, fill=(255, 255, 255), font=font, spacing=6)
    row = Image.new("RGB", (300 + sum(t.width for t in tiles) + 8 * len(tiles), H), (0, 0, 0))
    row.paste(lab, (0, 0)); x = 300
    for t in tiles: x += 8; row.paste(t, (x, 0)); x += t.width
    rows.append(row)
for k in range(0, len(rows), ROWS):
    part = rows[k:k + ROWS]
    sh = Image.new("RGB", (max(r.width for r in part), sum(r.height + 6 for r in part)), (60, 60, 60)); y = 0
    for r in part: sh.paste(r, (0, y)); y += r.height + 6
    sh.save(f"hojas/plan_{k // ROWS + 1:02d}.jpg", quality=78)
print("hojas:", (len(rows) + ROWS - 1) // ROWS, "| problemas:", problemas or "ninguno")
