"""How the user styles coloured / title texts in given projects (colours inside styles, size, position, font)."""
import json, os, sys
from collections import Counter

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")


def hexc(rgb):
    return "#" + "".join(f"{round(c * 255):02X}" for c in rgb) if rgb else None


for name in sys.argv[1].split("|"):
    d = json.load(open(os.path.join(D, name, "draft_content.json"), encoding="utf-8"))
    idx = {m["id"]: m for m in d["materials"].get("texts", [])}
    colors, samples = Counter(), []
    for ti, t in enumerate(x for x in d["tracks"] if x["type"] == "text"):
        for s in t["segments"]:
            m = idx.get(s["material_id"])
            if not m:
                continue
            c = json.loads(m.get("content") or "{}")
            txt = c.get("text", "")
            fills = []
            for stl in c.get("styles", []):
                rgb = (((stl.get("fill") or {}).get("content") or {}).get("solid") or {}).get("color")
                a, b = stl.get("range", [0, len(txt)])
                fills.append((hexc(rgb), txt[a:b]))
            non_white = [(h, w) for h, w in fills if h and h != "#FFFFFF"]
            for h, _ in non_white:
                colors[h] += 1
            t0 = s["target_timerange"]["start"] / 1e6
            if non_white or (ti > 0 and t0 < 4) or s["clip"]["scale"]["x"] > 2.0:
                samples.append(f"t={t0:5.1f} pista{ti} esc={s['clip']['scale']['x']:.2f} y={s['clip']['transform'].get('y', 0):+.2f} "
                               f"fuente={m.get('font_title')} fondo={m.get('background_color') or '-'}/{round(m.get('background_alpha', 0), 2)} "
                               f"borde={m.get('border_color') or '-'} | {txt!r} colores={non_white}")
    print(f"== {name}: colores no blancos {dict(colors)}")
    for x in samples[:14]:
        print("   ", x)
