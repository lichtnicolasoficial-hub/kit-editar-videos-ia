"""Review pages of clips analysed by analisis_cortes.py: frames with their source second and a quality bar.

Usage: python hoja_cortes.py <analisis_dir> <out.jpg> <item> [<item> ...]
item = CAM1-0945 | CAM1-0945:12-30 (only that range) | CAM1-0945@4.2-7.8,24-28.4 (outline those windows)
Step: 0.5 s for clips up to 24 s, else the smallest of 1/1.5/2/3/5 s that keeps the clip within 8 rows.
Bar under each frame: green = steady or smooth move, yellow = slight shake / fast move / soft, red = shaky, whip or blurred,
grey = very dark. Windows are outlined in white with the in/out seconds.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

A, OUT, ITEMS = sys.argv[1], sys.argv[2], sys.argv[3:]
TW, TH, COLS, MAXROWS = 320, 180, 6, 8
F = ImageFont.truetype(__import__("plataforma").FUENTE, 22)
FS = ImageFont.truetype(__import__("plataforma").FUENTE, 26)


def calidad(fr):
    """Per 10 fps frame: motion magnitude, jitter vs 1 s average, relative sharpness, brightness."""
    d = np.array([[f["dx"], f["dy"]] for f in fr], float)
    w = max(1, min(11, len(d)))  # very short clips (0.5 s accidental takes) have fewer frames than the window
    k = np.ones(w) / w
    sm = np.stack([np.convolve(d[:, i], k, mode="same") for i in range(2)], 1)
    mov = np.hypot(d[:, 0], d[:, 1])
    jit = np.hypot(*(d - sm).T)
    sh = np.array([f["sharp"] for f in fr])
    ref = np.percentile(sh, 90) or 1
    return mov, jit, sh / ref, np.array([f["bright"] for f in fr])


def color(mov, jit, rs, br):
    """Smooth camera moves (push-in, slide, orbit, tilt) are welcome: only shake, whip pans and blur are flagged."""
    if br < 18:
        return (110, 110, 110)
    if jit > 2.2 or mov > 12 or rs < 0.4:
        return (220, 40, 40)
    if jit > 1.3 or mov > 8 or rs < 0.55:
        return (235, 190, 30)
    return (40, 190, 70)


blocks = []
for it in ITEMS:
    win = []
    rng = None
    if "@" in it:
        it, w = it.split("@")
        win = [tuple(float(x) for x in p.split("-")) for p in w.split(",") if p]
    if ":" in it:
        it, r = it.split(":")
        rng = tuple(float(x) for x in r.split("-"))
    m = json.load(open(os.path.join(A, it + ".json"), encoding="utf-8"))
    fr = m["frames"]
    dur = len(fr) / 10
    sheet = Image.open(os.path.join(A, it + ".jpg"))
    t0, t1 = rng if rng else (0, dur)
    span = t1 - t0
    step = 0.5 if span <= 24 else next((s for s in (1, 1.5, 2, 3, 5) if span / s <= COLS * MAXROWS), 10)
    mov, jit, rs, br = calidad(fr)
    tiles = []
    t = t0
    while t < t1 - 0.05:
        i = int(round(t * 2))
        ncol = sheet.width // TW
        if i >= (sheet.height // TH) * ncol:
            break
        im = sheet.crop(((i % ncol) * TW, (i // ncol) * TH, (i % ncol + 1) * TW, (i // ncol + 1) * TH))
        a, b = int(t * 10), max(int((t + step) * 10), int(t * 10) + 1)
        c = color(mov[a:b].mean(), jit[a:b].mean(), rs[a:b].mean(), br[a:b].mean())
        dentro = any(w0 - 0.01 <= t < w1 for w0, w1 in win)
        tiles.append((t, im, c, dentro))
        t = round(t + step, 2)
    blocks.append((it, dur, step, tiles, win))

HB = 44  # header band
rows = sum((len(b[3]) + COLS - 1) // COLS for b in blocks)
page = Image.new("RGB", (COLS * TW, rows * (TH + 12) + len(blocks) * HB + 4), (18, 18, 18))
dr = ImageDraw.Draw(page)
y = 0
for name, dur, step, tiles, win in blocks:
    txt = f"{name}   {dur:.1f} s   cada {step:g} s"
    if win:
        txt += "   cortes: " + "  ".join(f"{a:g}-{b:g}" for a, b in win)
    dr.rectangle((0, y, page.width, y + HB - 4), fill=(45, 45, 60))
    dr.text((14, y + 6), txt, font=FS, fill=(255, 255, 255))
    y += HB
    for k, (t, im, c, dentro) in enumerate(tiles):
        x = (k % COLS) * TW
        yy = y + (k // COLS) * (TH + 12)
        page.paste(im, (x, yy))
        dr.rectangle((x, yy + TH, x + TW - 1, yy + TH + 9), fill=c)
        dr.rectangle((x + 4, yy + 4, x + 74, yy + 30), fill=(0, 0, 0))
        dr.text((x + 8, yy + 5), f"{t:g}", font=F, fill=(255, 255, 255))
        if dentro:
            dr.rectangle((x + 1, yy + 1, x + TW - 2, yy + TH - 2), outline=(255, 255, 255), width=5)
    y += ((len(tiles) + COLS - 1) // COLS) * (TH + 12)
page.save(OUT, quality=85)
print(OUT, page.size)
