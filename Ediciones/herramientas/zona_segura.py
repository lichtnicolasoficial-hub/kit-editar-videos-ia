"""Zona segura de los anuncios 3:4 (1440x1920): ningún texto puede cortarse al recortar a 1:1 ni a 9:16 (15-12-2026).

- 9:16 conserva el centro: x 180-1260 (se pierde el 12,5 % a cada lado). Margen de 10 px -> el texto va entre x 190 y 1250.
- 1:1 conserva y 240-1680 (se pierde arriba y abajo). Margen de 30 px -> el texto va entre y 270 y 1650.
Uso: python zona_segura.py "<proyecto de CapCut o carpeta con draft_content.json>" [...]
Imprime el texto más ancho y cada texto que se sale. Termina con código 1 si alguno se sale.
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texto_capcut as tc

CW, CH = 1440, 1920
X0, X1, Y0, Y1 = 190, 1250, 270, 1650
US = 1_000_000


def revisar(ruta):
    f = ruta if ruta.endswith(".json") else os.path.join(ruta, "draft_content.json")
    if not os.path.exists(f):
        f = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft", ruta, "draft_content.json")
    d = json.load(open(f, encoding="utf-8"))
    M = {m["id"]: m for m in d["materials"].get("texts", [])}
    malos, mas_ancho = [], (0, "")
    for t in d["tracks"]:
        if t["type"] != "text":
            continue
        for s in t["segments"]:
            m = M.get(s["material_id"])
            if not m:
                continue
            cont = json.loads(m["content"])
            esc = s["clip"]["scale"]["x"]
            lin = tc.lineas(cont, esc)
            w = max(lin) * CW
            alto = tc.LINEA * CW * 10 * esc * len(lin)
            cx = CW / 2 + s["clip"]["transform"]["x"] * CW / 2
            cy = CH / 2 - s["clip"]["transform"]["y"] * CH / 2
            x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - alto / 2, cy + alto / 2
            if w > mas_ancho[0]:
                mas_ancho = (w, cont["text"].replace("\n", " / "))
            if x0 < X0 or x1 > X1 or y0 < Y0 or y1 > Y1:
                malos.append((s["target_timerange"]["start"] / US, cont["text"].replace("\n", " / "), round(x0), round(x1), round(y0), round(y1)))
    print(f"{os.path.basename(os.path.dirname(f)) if os.path.isfile(f) else ruta}: texto más ancho {mas_ancho[0] / CW * 100:.0f} % ({mas_ancho[1]!r}) | "
          f"{len(malos)} fuera de la zona segura (x {X0}-{X1}, y {Y0}-{Y1})")
    for t0, txt, a, b, c, e in malos[:12]:
        print(f"   {t0:6.2f} s  {txt!r}: x {a}-{b}, y {c}-{e}")
    return len(malos)


if __name__ == "__main__":
    sys.exit(1 if sum(revisar(r) for r in sys.argv[1:]) else 0)
