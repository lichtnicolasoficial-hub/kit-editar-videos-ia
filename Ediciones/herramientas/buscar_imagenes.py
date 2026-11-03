"""Numbered contact sheets of image-search results, for the "imagen sobre el rostro" format.

Bing serves junk results to scripts, so the search runs in the built-in browser (on any bing.com page):
  window.buscar = async q => { const h = await (await fetch('/images/search?q=' + encodeURIComponent(q + ' site:pinterest.com')
      + '&qft=' + encodeURIComponent('+filterui:imagesize-large') + '&form=IRFLTR&first=1')).text();
    return [...new DOMParser().parseFromString(h, 'text/html').querySelectorAll('a.iusc')]
      .map(a => JSON.parse(a.getAttribute('m')).murl) }
and the url lists go into a JSON file {"query": [url, ...]} (Pinterest urls may drop the "https://i.pinimg.com/" prefix).
Without a browser: bing_imagenes.py <out.json> <queries.txt> makes the same JSON from a script ("site:" does not work
there, so "@p " adds the word "pinterest", puts pinimg first and drops watermarked stock sites).

Usage: python buscar_imagenes.py <workdir> <resultados.json>
Writes <workdir>/busqueda/<n>.jpg (one sheet per query, numbered) and <workdir>/busqueda/busqueda.json {query: [url, ...]}.
"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image, ImageDraw

W = os.path.abspath(sys.argv[1])
RES = json.load(open(sys.argv[2], encoding="utf-8-sig"))
OUT = os.path.join(W, "busqueda")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def full(u):
    return u if u.startswith("http") else "https://i.pinimg.com/" + u


def thumb(u):
    cands = [u]
    if "pinimg.com/" in u:
        p = u.split("pinimg.com/", 1)[1].split("/", 1)[1]
        cands = ["https://i.pinimg.com/236x/" + p, u]
    for c in cands:
        try:
            return Image.open(BytesIO(urllib.request.urlopen(urllib.request.Request(c, headers=UA), timeout=15).read())).convert("RGB")
        except Exception:
            continue
    return None


prev = {}
jp = os.path.join(OUT, "busqueda.json")
if os.path.exists(jp):
    prev = json.load(open(jp, encoding="utf-8-sig"))
n0 = len([f for f in os.listdir(OUT) if f.endswith(".jpg")])
for qi, (q, urls) in enumerate(RES.items(), n0 + 1):
    urls = [full(u) for u in urls]
    with ThreadPoolExecutor(8) as ex:
        ims = list(ex.map(thumb, urls))
    T, cols = 260, 5
    sheet = Image.new("RGB", (T * cols, T * ((len(urls) + cols - 1) // cols or 1)), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(ims):
        x, y = (i % cols) * T, (i // cols) * T
        if im:
            k = min((T - 4) / im.size[0], (T - 4) / im.size[1])
            t = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))))
            sheet.paste(t, (x + (T - t.size[0]) // 2, y + (T - t.size[1]) // 2))
        d.rectangle((x, y, x + 30, y + 20), fill=(255, 0, 0))
        d.text((x + 5, y + 4), str(i), fill="white")
    p = os.path.join(OUT, f"{qi}.jpg")
    sheet.save(p, quality=85)
    prev[q] = urls
    print(f"{p}  [{q}]  {len(urls)}")
json.dump(prev, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
