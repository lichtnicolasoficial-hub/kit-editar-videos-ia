"""Write <workdir>/imagenes.json for a collage from picks on the numbered contact sheets (buscar_imagenes.py).

Usage: python elegir_imagenes.py <workdir> <picks.txt>
picks.txt, one image per line:  t | grupo | slot | hoja#indice | nombre | idea
  e.g.  0.10 | 1 | izq | 1#3 | 01_arbol_raices | No puedes sostener... (arbol con raices grandes)
slot: izq / der / centro / arriba (film still above the head). Optional 7th field: extra JSON, e.g. {"dur": 3}.
Sheet n = n-th query in <workdir>/busqueda/busqueda.json (same order the sheets were made in).
"""
import json, os, sys

W = os.path.abspath(sys.argv[1])
B = json.load(open(os.path.join(W, "busqueda", "busqueda.json"), encoding="utf-8-sig"))
keys = list(B)
ims = []
for line in open(sys.argv[2], encoding="utf-8-sig"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    f = [x.strip() for x in line.split("|")]
    ref = f[3]
    bb, kk = B, keys
    if "@" in ref:  # "IMG_4341@15#1": a sheet of another video's search (sibling folder)
        other, ref = ref.split("@")
        bb = json.load(open(os.path.join(os.path.dirname(W), other, "busqueda", "busqueda.json"), encoding="utf-8-sig"))
        kk = list(bb)
    sheet, idx = (int(x) for x in ref.split("#"))
    url = bb[kk[sheet - 1]][idx]
    im = {"t": float(f[0]), "grupo": int(f[1]), "slot": f[2], "nombre": f[4], "url": url, "ajuste": "original",
          "idea": f[5] if len(f) > 5 else "", "hoja": f[3]}
    if len(f) > 6 and f[6]:
        im.update(json.loads(f[6]))
    ims.append(im)
prev = {}
p = os.path.join(W, "imagenes.json")
if os.path.exists(p):
    prev = json.load(open(p, encoding="utf-8-sig"))
out = {"nota": "collage (formato Persona videos 3-4)", "layout": prev.get("layout") or {}, "imagenes": ims}
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(ims), "imagenes ->", p)
