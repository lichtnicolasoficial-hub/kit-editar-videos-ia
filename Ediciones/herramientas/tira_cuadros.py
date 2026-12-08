"""Tira cuadro a cuadro. Uso: tira.py <salida.jpg> <video>:<t0>:<t1>:<n> ..."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype(__import__("plataforma").FUENTE, 14); fs = []
for a in sys.argv[2:]:
    v, t0, t1, n = a.rsplit(":", 3); t0, t1, n = float(t0), float(t1), int(n); ims = []
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", "scale=-2:170", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
        import io
        im = Image.open(io.BytesIO(r)).convert("RGB") if r else Image.new("RGB", (96, 170))
        d = ImageDraw.Draw(im); d.text((3, 152), f"{t:.2f}", font=F, fill="yellow", stroke_width=2, stroke_fill="black"); ims.append(im)
    fs.append(ims)
W = max(sum(i.width + 2 for i in f) for f in fs); sh = Image.new("RGB", (W, 173 * len(fs)), "#555")
for j, f in enumerate(fs):
    x = 0
    for im in f: sh.paste(im, (x, j * 173)); x += im.width + 2
sh.save(sys.argv[1], quality=86)
