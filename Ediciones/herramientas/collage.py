"""Collage of art images over the body (Persona's videos 3-4, after the reference "REFERENCIA.mp4" of video 3).

Usage: python collage.py <workdir> [plan.json]
Reads <workdir>/imagenes.json (downloaded by imagenes_rostro.py with "ajuste": "original"), each image with:
  t      start (s, timeline), at the phrase it illustrates
  grupo  idea number: the cards of one idea stack up and all leave when the next idea's first card comes in
  slot   "izq" | "der" | "centro" (cards over the body, later ones on top) or "arriba" (wide film still above the head)
  dur    optional, for "arriba" (default: until the next wide image, max 3.5 s)
  escala_extra  optional size multiplier
layout (optional): {"carta": 0.40, "carta_alto_max": 0.26, "banner": 0.92, "banner_alto_max": 0.22, "banner_arriba": 0.025,
                    "slots": {"izq": [0.30, 0.70], "der": [0.70, 0.74], "centro": [0.50, 0.80]}}  (centres, canvas fractions)
Writes plan["imagenes"] (t, dur, path, w, h, escala, x, y, nivel) for build_draft.py / preview_mixtos.py.
"""
import json, os, sys

W = os.path.abspath(sys.argv[1])
PLAN = os.path.join(W, sys.argv[2] if len(sys.argv) > 2 else "plan.json")
cfg = json.load(open(os.path.join(W, "imagenes.json"), encoding="utf-8-sig"))
plan = json.load(open(PLAN, encoding="utf-8-sig"))
L = {"carta": 0.40, "carta_alto_max": 0.26, "banner": 0.92, "banner_alto_max": 0.22, "banner_arriba": 0.025,
     "slots": {"izq": [0.30, 0.70], "der": [0.70, 0.74], "centro": [0.50, 0.80]}}
L.update(cfg.get("layout") or {})
CW, CH = 1080, 1920
total = plan["total_us"] / 1e6
ims = sorted(cfg["imagenes"], key=lambda i: i["t"])
cards = [i for i in ims if i["slot"] != "arriba"]
banners = [i for i in ims if i["slot"] == "arriba"]
group_start = {}
for i in cards:
    group_start.setdefault(i["grupo"], i["t"])
starts = sorted(group_start.values())


def place(im, cx, cy, disp_w, max_h, nivel, t0, t1):
    w, h = im["w"], im["h"]
    a = w / h
    dw = disp_w * CW * im.get("escala_extra", 1.0)
    dh = dw / a
    if dh > max_h * CH * im.get("escala_extra", 1.0):
        dh = max_h * CH * im.get("escala_extra", 1.0)
        dw = dh * a
    s = dw / CW if a >= CW / CH else dh / CH  # CapCut fits a photo to the canvas width (wide) or height (tall)
    if cy is None:  # banner: hang from the top margin
        cy = L["banner_arriba"] + dh / CH / 2
    return {"t": round(t0, 3), "dur": round(t1 - t0, 3), "path": im["archivo"], "w": w, "h": h, "lado": min(w, h),
            "escala": round(s, 4), "x": round((cx * CW - CW / 2) / (CW / 2), 4), "y": round((CH / 2 - cy * CH) / (CH / 2), 4),
            "nivel": nivel, "idea": im.get("idea")}


out = []
for g, g0 in group_start.items():
    nxt = min([s for s in starts if s > g0], default=total)
    for lvl, im in enumerate([i for i in cards if i["grupo"] == g]):
        cx, cy = L["slots"][im["slot"]]
        out.append(place(im, cx, cy, L["carta"], L["carta_alto_max"], lvl, im["t"], im.get("fin", nxt)))
for k, im in enumerate(banners):
    nxt = banners[k + 1]["t"] if k + 1 < len(banners) else total
    t1 = min(nxt, im["t"] + im.get("dur", 3.5), total)
    out.append(place(im, 0.5, None, L["banner"], L["banner_alto_max"], 9, im["t"], t1))
# 2026-10-14 the user: "quedan un poco largas, hagámoslas más cortas, no importa que se quede sin imágenes".
# Each card stays at most max_carta_s (film stills max_banner_s); a card landing right as another leaves is a straight cut.
for banner in (False, True):
    grp = sorted([x for x in out if (x["nivel"] == 9) == banner], key=lambda x: x["t"])
    cap = L.get("max_banner_s", 2.6) if banner else L.get("max_carta_s", 2.2)
    for k, x in enumerate(grp):
        a, b = x["t"], x["t"] + x["dur"]
        nb = min(b, a + cap)
        for t_n in sorted(y["t"] for y in grp[k + 1:] if y["t"] > a):
            if t_n <= nb - 0.4:
                continue
            if t_n <= nb or (t_n < nb + 0.35 and t_n <= b):
                nb = t_n
            break
        x["dur"] = round(nb - a, 3)
plan["imagenes"] = sorted(out, key=lambda x: (x["t"], x["nivel"]))
plan["imagenes_de_proyecto"] = cfg.get("de_proyecto", "1011 (7)")
json.dump(plan, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(cards)} cartas en {len(group_start)} grupos + {len(banners)} imagenes arriba | video {total:.1f}s")
for x in plan["imagenes"]:
    print(f"  {x['t']:6.2f}+{x['dur']:4.2f} nivel {x['nivel']} {os.path.basename(x['path'])[:34]:34s} esc {x['escala']:.3f} ({x['x']:+.2f},{x['y']:+.2f})")
