"""Images for the "image over the face" format: download each picture (largest Pinterest size), crop it square
around its focus, flatten transparency on white, and make a contact sheet to check them.

Usage: python imagenes_rostro.py <workdir>            (reads <workdir>/imagenes.json, writes <workdir>/imagenes/*.jpg)
       python imagenes_rostro.py <workdir> --solo-recorte   (re-crop the downloaded originals after changing "foco")
"""
import json, os, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

W = os.path.abspath(sys.argv[1])
CFG = json.load(open(os.path.join(W, "imagenes.json"), encoding="utf-8-sig"))
ORIG = os.path.join(W, "imagenes", "originales")
OUT = os.path.join(W, "imagenes")
os.makedirs(ORIG, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def bajar(url, dst):
    for u in ([url.replace("/736x/", "/originals/").replace("/474x/", "/originals/")] if "/originals/" not in url else []) + [url]:
        try:
            data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
            open(dst, "wb").write(data)
            return u, len(data)
        except Exception:
            continue
    raise SystemExit(f"no pude bajar {url}")


tiles = []
for im in CFG["imagenes"]:
    ext = os.path.splitext(im["url"].split("?")[0])[1] or ".jpg"
    src = os.path.join(ORIG, im["nombre"] + ext)
    if "--solo-recorte" not in sys.argv or not os.path.exists(src):
        u, n = bajar(im["url"], src)
        im["bajada"] = u
    img = Image.open(src)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, img)
    img = img.convert("RGB")
    if im.get("recorte"):  # [x0, y0, x1, y1] in 0-1: cut away captions, frames, watermarks first
        a, b, c2, d = im["recorte"]
        img = img.crop((round(a * img.size[0]), round(b * img.size[1]), round(c2 * img.size[0]), round(d * img.size[1])))
    w, h = img.size
    # ajuste: "original" = whole picture, its own shape (the user's choice for landscape photos: Fosbury, vintage jump);
    # "cuadrado" = square crop around "foco"; "contener" = whole picture on a white square (diagrams, stamps).
    # Default: landscape -> original, portrait -> cuadrado (a tall picture would cover the face).
    aj = im.get("ajuste") or ("original" if w >= h else "cuadrado")
    if aj == "contener":
        s = max(w, h)
        sq = Image.new("RGB", (s, s), "white")
        sq.paste(img, ((s - w) // 2, (s - h) // 2))
    elif aj == "original":
        sq = img
    else:
        s = min(w, h)
        fx, fy = im.get("foco", [0.5, 0.5])
        x0 = int(min(max(0, fx * w - s / 2), w - s))
        y0 = int(min(max(0, fy * h - s / 2), h - s))
        sq = img.crop((x0, y0, x0 + s, y0 + s))
    if max(sq.size) > 1440:
        k = 1440 / max(sq.size)
        sq = sq.resize((round(sq.size[0] * k), round(sq.size[1] * k)), Image.LANCZOS)
    dst = os.path.join(OUT, im["nombre"] + ".jpg")
    sq.save(dst, quality=95)
    im["archivo"] = dst
    im["w"], im["h"] = sq.size
    im["lado_px"] = min(sq.size)
    print(f"{im['nombre']}: original {w}x{h} -> {aj} {sq.size[0]}x{sq.size[1]}  ({os.path.getsize(src) // 1024} KB)")
    t = sq.resize((220, round(220 * sq.size[1] / sq.size[0])) if sq.size[0] >= sq.size[1] else (220, 220))
    ImageDraw.Draw(t).text((4, 4), f"{im['t']:.1f}s {im['nombre'][:14]}", fill=(255, 0, 0))
    tiles.append(t)
json.dump(CFG, open(os.path.join(W, "imagenes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
cols = 8
sheet = Image.new("RGB", (220 * cols, 220 * ((len(tiles) + cols - 1) // cols)), "black")
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 220, (i // cols) * 220 + (220 - t.size[1]) // 2))
sheet.save(os.path.join(W, "hoja_imagenes.jpg"), quality=90)
print(os.path.join(W, "hoja_imagenes.jpg"))
