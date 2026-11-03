"""Check sheet of cut decisions: in / middle / out frame of every cut, and 3 frames of every discarded clip.

Usage: python verificar_decisiones.py <analisis_dir> <decisiones.json> <out_prefix>
Two items per row (3 frames each). Cut label: clip in-out (dur) + note; discards in red with the reason.
Writes <out_prefix>_1.jpg, _2.jpg ... (14 rows per page).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

A, DEC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TW, TH, ROWS = 320, 180, 14
F = ImageFont.truetype(__import__("plataforma").FUENTE, 19)
dec = json.load(open(DEC, encoding="utf-8"))
sheets = {}


def tile(clip, t):
    if clip not in sheets:
        sheets[clip] = Image.open(os.path.join(A, clip + ".jpg"))
    sh = sheets[clip]
    ncol, n = sh.width // TW, (sh.width // TW) * (sh.height // TH)
    i = min(max(int(round(t * 2)), 0), n - 1)
    return sh.crop(((i % ncol) * TW, (i // ncol) * TH, (i % ncol + 1) * TW, (i // ncol + 1) * TH))


items = []
for x in dec:
    if x.get("cortes"):
        for c in x["cortes"]:
            a, b = c["in"], c["out"]
            items.append((x["clip"], [a, (a + b) / 2, max(a, b - 0.5)],
                          f"{x['clip'][2:]} {a:g}-{b:g} ({b - a:.1f}s) {c.get('nota', '')}", False))
    else:
        dur = x.get("dur") or len(json.load(open(os.path.join(A, x["clip"] + ".json")))["frames"]) / 10
        items.append((x["clip"], [dur * 0.25, dur * 0.5, dur * 0.75],
                      f"{x['clip'][2:]} FUERA: {x.get('descartar', '')}", True))
per = ROWS * 2
for p in range(0, len(items), per):
    chunk = items[p:p + per]
    rows = (len(chunk) + 1) // 2
    page = Image.new("RGB", (6 * TW + 12, rows * (TH + 30)), (18, 18, 18))
    dr = ImageDraw.Draw(page)
    for k, (clip, ts, lab, fuera) in enumerate(chunk):
        x0, y0 = (k % 2) * (3 * TW + 12), (k // 2) * (TH + 30)
        for j, t in enumerate(ts):
            page.paste(tile(clip, t), (x0 + j * TW, y0 + 26))
        dr.rectangle((x0, y0, x0 + 3 * TW - 1, y0 + 24), fill=(150, 30, 30) if fuera else (45, 45, 60))
        dr.text((x0 + 6, y0 + 2), lab[:88], font=F, fill=(255, 255, 255))
    out = f"{OUT}_{p // per + 1}.jpg"
    page.save(out, quality=82)
    print(out, len(chunk), "items")
