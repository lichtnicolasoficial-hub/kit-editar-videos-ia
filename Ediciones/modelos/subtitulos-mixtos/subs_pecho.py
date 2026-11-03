# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""v5 de los reels de Persona (19-10-2026): subtitulos mucho mas pequenos, en el pecho y sin tocar la cara en ningun
momento ("que no le tapen la cara en ningun momento y que sea en el pecho").

Uso:  python subs_pecho.py <workdir> "<proyecto base>" "<proyecto nuevo>" [factor=0.62] [--seco]   (CapCut cerrado)
Antes: medir_cara.py "<proyecto base>" <workdir>  ->  <workdir>/cara_v5.json (menton cuadro a cuadro, a 10 fps).
- Todos los textos (gancho incluido) se achican por el factor. El cierre (palabra clave y su fila, y < -0,12) queda
  igual: es el diseno aprobado del llamado a la accion; solo se comprueba que no toque la cara.
- Altura: una sola linea de pecho para todo el reel = el menton mas bajo del video (percentil 99,5) + MARGEN.
  Si en el momento de un texto el menton baja mas (se inclina), ese texto baja lo necesario.
- Cartas del collage: rectangulo exacto desde el draft (CapCut ajusta la foto al ancho o al alto del lienzo). Si un
  texto pisa una carta del pecho, la carta baja lo justo (texto + AIRE). Las escenas de arriba de la cabeza no cuentan.
- Escribe <workdir>/retoque_v5.json y subs_v5.json, y corre retocar_proyecto.py (salvo --seco).
"""
import json, os, subprocess, sys
import numpy as np

H = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "herramientas")
sys.path.insert(0, H)
import texto_capcut as TC

D = os.path.join((os.environ.get("CAPCUT_APPDATA") or os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "Movies")), "CapCut", "User Data", "Projects", "com.lveditor.draft")
CW, CH = 1080, 1920
LINEA_H = 6.19 / CH  # alto de linea por (size x escala), en fraccion del alto (texto_capcut: 6.19 px por size*escala)
MARGEN = 0.025       # aire entre el menton y el borde de arriba del texto (se mide desde la caja de la linea)
AIRE = 0.012         # aire entre el borde de abajo del texto y una carta
MAX_ABAJO = 0.94     # una carta no baja mas alla de aqui

argv = [a for a in sys.argv[1:] if not a.startswith("--")]
W = os.path.abspath(argv[0])
BASE, NUEVO = argv[1], argv[2]
FACTOR = float(argv[3]) if len(argv) > 3 else 0.62


def textos(d):
    M = {m["id"]: m for m in d["materials"]["texts"]}
    for t in d["tracks"]:
        if t["type"] != "text":
            continue
        for s in t["segments"]:
            c = json.loads(M[s["material_id"]]["content"])
            alto, pos = 0.0, 0
            for linea in c["text"].split("\n"):
                a, b = pos, pos + len(linea)
                sizes = [st.get("size", 10) for st in c.get("styles") or [] if st["range"][0] < max(b, a + 1) and st["range"][1] > a]
                alto += max(sizes or [10])
                pos = b + 1
            tr = s["target_timerange"]
            yield {"id": s["id"], "texto": c["text"], "content": c, "t0": tr["start"] / 1e6,
                   "t1": (tr["start"] + tr["duration"]) / 1e6, "x": s["clip"]["transform"]["x"],
                   "y": s["clip"]["transform"]["y"], "escala": s["clip"]["scale"]["x"], "alto_size": alto}


def cartas(d):
    """Fotos del collage (pistas de video que no son la principal), con su rectangulo en fraccion del lienzo."""
    V = {m["id"]: m for m in d["materials"]["videos"]}
    for ti, t in enumerate(d["tracks"]):
        if t["type"] != "video" or ti == 0:
            continue
        for s in t["segments"]:
            m = V.get(s["material_id"])
            if not m or m.get("type") != "photo":
                continue
            iw, ih, sc = m["width"], m["height"], s["clip"]["scale"]["x"]
            if iw / ih >= CW / CH:
                w = sc; h = sc * CW * ih / iw / CH
            else:
                h = sc; w = sc * CH * iw / ih / CW
            cx, cy = 0.5 + s["clip"]["transform"]["x"] / 2, 0.5 - s["clip"]["transform"]["y"] / 2
            tr = s["target_timerange"]
            yield {"id": s["id"], "nombre": m.get("material_name", ""), "t0": tr["start"] / 1e6,
                   "t1": (tr["start"] + tr["duration"]) / 1e6, "x0": cx - w / 2, "x1": cx + w / 2,
                   "y0": cy - h / 2, "y1": cy + h / 2, "y": s["clip"]["transform"]["y"]}


def caja_texto(x, y, escala, alto_size, content):
    h = alto_size * escala * LINEA_H
    ancho = max(TC.lineas(content, escala) or [0.3])
    cx, cy = 0.5 + x / 2, 0.5 - y / 2
    return cx - ancho / 2, cx + ancho / 2, cy - h / 2, cy + h / 2


def main():
    d = json.load(open(os.path.join(D, BASE, "draft_content.json"), encoding="utf-8"))
    cara = json.load(open(os.path.join(W, "cara_v5.json"), encoding="utf-8"))
    T = np.array([f["t"] for f in cara])
    MEN = np.array([f["menton"] if f["menton"] is not None else np.nan for f in cara])
    linea_pecho = float(np.nanpercentile(MEN, 99.5)) + MARGEN
    cs = [c for c in cartas(d) if (c["y0"] + c["y1"]) / 2 > 0.5]  # solo las del cuerpo; las escenas van arriba
    baja = {}  # id de carta -> cuanto tiene que bajar su borde de arriba (fraccion del alto)
    out, avisos = [], []
    for x in textos(d):
        win = (T >= x["t0"] - 0.15) & (T <= x["t1"] + 0.15)
        men = float(np.nanmax(MEN[win])) if np.any(~np.isnan(MEN[win])) else float(np.nanmax(MEN))
        cierre = x["y"] < -0.12
        esc = x["escala"] if cierre else round(x["escala"] * FACTOR, 3)
        if cierre:
            y = x["y"]
        else:
            h = x["alto_size"] * esc * LINEA_H
            arriba = max(linea_pecho, men + MARGEN)
            y = round((0.5 - (arriba + h / 2)) * 2, 4)
        xa, xb, a, b = caja_texto(x["x"], y, esc, x["alto_size"], x["content"])
        if a < men + 0.005:
            avisos.append(f"TOCA LA CARA {x['t0']:6.2f}s {x['texto']!r} arriba {a:.3f} menton {men:.3f}")
        if not cierre:
            for c in cs:
                if c["t1"] <= x["t0"] or c["t0"] >= x["t1"]:
                    continue
                if c["x1"] <= xa - 0.01 or c["x0"] >= xb + 0.01:
                    continue
                if c["y0"] >= b + AIRE or c["y1"] <= a:
                    continue
                baja[c["id"]] = max(baja.get(c["id"], 0.0), b + AIRE - c["y0"])
        out.append({"id": x["id"], "y": y, "escala": esc, "texto": x["texto"], "t0": round(x["t0"], 2),
                    "arriba": round(a, 4), "abajo": round(b, 4), "ancho": round(xb - xa, 3), "menton": round(men, 4),
                    "cierre": cierre})
    cartas_mov = []
    for c in cs:
        if c["id"] not in baja:
            continue
        dy = baja[c["id"]]
        if c["y1"] + dy > MAX_ABAJO:
            avisos.append(f"carta muy abajo {c['t0']:6.2f}s {c['nombre']} bajaria hasta {c['y1'] + dy:.3f}")
        cartas_mov.append({"id": c["id"], "y": round(c["y"] - 2 * dy, 4), "nombre": c["nombre"], "t0": round(c["t0"], 2),
                           "baja": round(dy, 4), "abajo_nuevo": round(c["y1"] + dy, 3)})
    spec = {"nota": f"2026-10-19: subtitulos en el pecho, x{FACTOR} (gancho incluido; el cierre queda igual), borde de "
                    f"arriba en {linea_pecho:.3f} del alto (menton p99,5 + {MARGEN}) o mas abajo si se inclina; "
                    f"{len(cartas_mov)} cartas bajan lo justo para no quedar debajo de un texto.",
            "proyecto": BASE, "nuevo": NUEVO,
            "ubicar_subtitulos": {"textos": [{"id": o["id"], "y": o["y"], "escala": o["escala"]} for o in out],
                                  "cartas": [{"id": c["id"], "y": c["y"]} for c in cartas_mov]}}
    json.dump(spec, open(os.path.join(W, "retoque_v5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"textos": out, "cartas": cartas_mov, "linea_pecho": linea_pecho},
              open(os.path.join(W, "subs_v5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    norm = [o for o in out if not o["cierre"]]
    bajados = sum(1 for o in norm if o["arriba"] > linea_pecho + 0.002)
    print(f"{BASE} -> {NUEVO}: {len(out)} textos | menton p99,5 {linea_pecho - MARGEN:.3f} -> textos desde {linea_pecho:.3f}"
          f" | bajados por inclinacion {bajados} | escala tipica {np.median([o['escala'] for o in norm]):.2f}"
          f" | texto mas bajo termina en {max(o['abajo'] for o in norm):.3f} | cartas que bajan {len(cartas_mov)}"
          f" (max {max([c['baja'] for c in cartas_mov] or [0]):.3f})")
    for a in avisos:
        print("  " + a)
    if "--seco" not in sys.argv:
        subprocess.run([sys.executable, os.path.join(H, "retocar_proyecto.py"), os.path.join(W, "retoque_v5.json")],
                       check=True, cwd=H)


if __name__ == "__main__":
    main()
