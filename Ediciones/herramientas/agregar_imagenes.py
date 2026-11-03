"""Add the keyword images (format "imagen sobre el rostro") to a plan made by plan_edit.py.

Usage: python agregar_imagenes.py <workdir> [plan.json]
Reads <workdir>/imagenes.json (t, archivo, w, h per image; optional "layout") and writes plan["imagenes"]: each image
lasts until the next one, the last until the end of the video.
layout: {"ancho": 0.42, "abajo": 0.29}  ancho = height of every image as a share of the canvas WIDTH (a square is that
wide; a landscape picture keeps its shape and gets wider), abajo = bottom edge as a share of the canvas height (it sits on
top of the head). The user's corrections on the Fosbury reel: squares 0.40-0.47, bottoms at 28-29.5 %.
Per image: "escala_extra" multiplies its size (the user made the last one ~15 % bigger).
layout "ancho_max" (default 0.62): a wide picture never gets wider than that share of the canvas width; it gets shorter
instead (Sara Blakely corrections: the user shrank wide photos to 0.53-0.62 wide and placed their own at 0.57-0.60).
"""
import json, os, sys

W = os.path.abspath(sys.argv[1])
PLAN = os.path.join(W, sys.argv[2] if len(sys.argv) > 2 else "plan.json")
cfg = json.load(open(os.path.join(W, "imagenes.json"), encoding="utf-8-sig"))
plan = json.load(open(PLAN, encoding="utf-8"))
lay = cfg.get("layout", {})
CW, CH = 1080, 1920
ancho = lay.get("ancho", 0.42)
abajo = lay.get("abajo", lay["arriba"] + ancho * CW / CH if "arriba" in lay else 0.29)
total = plan["total_us"] / 1e6
ims = sorted(cfg["imagenes"], key=lambda i: i["t"])
plan["imagenes"] = []
for k, im in enumerate(ims):
    end = ims[k + 1]["t"] if k + 1 < len(ims) else total
    w, h = im.get("w", im["lado_px"]), im.get("h", im["lado_px"])
    a = w / h
    alto = ancho * CW * im.get("escala_extra", 1.0)  # displayed height in px
    alto = min(alto, lay.get("ancho_max", 0.62) * CW * im.get("escala_extra", 1.0) / a)
    # CapCut fits a photo to the canvas: wider than 9:16 -> fit to the width (scale 1 = 1080 px wide)
    s = alto * a / CW if a >= CW / CH else alto / CH
    center = abajo * CH - alto / 2
    plan["imagenes"].append({"t": im["t"], "dur": round(end - im["t"], 3), "path": im["archivo"], "w": w, "h": h,
                             "lado": min(w, h), "escala": round(s, 4), "x": im.get("x", 0.0),
                             "y": round((CH / 2 - center) / (CH / 2), 4), "idea": im.get("idea")})
plan["imagenes_de_proyecto"] = cfg.get("de_proyecto", "1011 (7)")
json.dump(plan, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(ims)} imagenes | alto {ancho * CW:.0f}px | borde de abajo al {abajo * 100:.1f}% | video {total:.2f}s")
