"""¿Qué cambió entre dos versiones de un proyecto de CapCut? (para aprender de sus correcciones a mano)

Uso: python comparar_proyectos.py <draft_ref.json | "proyecto"> <draft_actual.json | "proyecto"> [--json salida.json]
- Pista principal de video: tomas quitadas/agregadas/recortadas/reordenadas, escala/posición, keyframes, velocidad, volumen.
- Otras pistas de video (logos, b-roll, capas): agregadas/quitadas/movidas.
- Audio (voz, música, efectos): por archivo — agregados, quitados, volumen, tiempos, fundidos.
- Textos: contenido, cantidad, fuente, tamaño/escala, posición, tiempos, animaciones.
- Efectos, filtros y ajustes.
"""
import json, os, sys
from collections import Counter, defaultdict

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")


def abrir(x):
    p = x if x.endswith(".json") else os.path.join(D, x, "draft_content.json")
    if os.path.isdir(x):
        p = os.path.join(x, "draft_content.json")
    return json.load(open(p, encoding="utf-8"))


def mats(d):
    return {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}


def nombre(k, m):
    return m.get("material_name") or m.get("name") or os.path.basename(m.get("path", "") or "") or k


def anims(d, s, M):
    out = []
    for r in s.get("extra_material_refs") or []:
        k, m = M.get(r, ("", {}))
        if k == "material_animations":
            out += [f"{a.get('type')}:{a.get('name')}:{a.get('duration', 0) / 1e6:.2f}" for a in m.get("animations") or []]
    return out


def segs(d):
    M = mats(d)
    rows = []
    for ti, t in enumerate(d["tracks"]):
        for s in t["segments"]:
            k, m = M.get(s["material_id"], ("?", {}))
            tr, src = s["target_timerange"], s.get("source_timerange") or {}
            c = s.get("clip") or {}
            r = {"pista": ti, "tipo": t["type"], "cat": k, "t": tr["start"] / 1e6, "dur": tr["duration"] / 1e6,
                 "src": (src.get("start", 0) / 1e6) if src else None, "nombre": nombre(k, m), "path": m.get("path", ""),
                 "vol": round(s.get("volume", 1), 3), "vel": s.get("speed", 1),
                 "esc": round(c.get("scale", {}).get("x", 1), 4) if c else None,
                 "x": round(c.get("transform", {}).get("x", 0), 4) if c else None,
                 "y": round(c.get("transform", {}).get("y", 0), 4) if c else None,
                 "rot": c.get("rotation", 0) if c else 0, "alfa": c.get("alpha", 1) if c else 1,
                 "kfs": sorted(kf["property_type"] for kf in s.get("common_keyframes") or []),
                 "anims": anims(d, s, M), "render": s.get("render_index"), "id": s["id"]}
            if t["type"] == "text":
                try:
                    cont = json.loads(m.get("content", "{}"))
                except Exception:
                    cont = {}
                st = (cont.get("styles") or [{}])[0]
                r.update(texto=cont.get("text", ""), fuente=os.path.basename((st.get("font") or {}).get("path", ""))[:28],
                         tam=st.get("size"), color=tuple(round(v, 2) for v in (st.get("fill", {}).get("content", {}).get("solid", {}).get("color") or [])),
                         sombra=bool(m.get("has_shadow") or any("shadows" in x for x in cont.get("styles") or [])),
                         borde=bool(st.get("strokes")))
            if t["type"] == "audio":
                r["fade"] = None
                for ref in s.get("extra_material_refs") or []:
                    kk, mm = M.get(ref, ("", {}))
                    if kk == "audio_fades":
                        r["fade"] = (round(mm.get("fade_in_duration", 0) / 1e6, 2), round(mm.get("fade_out_duration", 0) / 1e6, 2))
            rows.append(r)
    return rows


def f(x):
    return f"{x:.2f}"


def comparar(A, B):
    out = []
    da, db = abrir(A), abrir(B)
    if da["canvas_config"] != db["canvas_config"]:
        out.append(f"LIENZO {da['canvas_config']} -> {db['canvas_config']}")
    out.append(f"DURACIÓN {da['duration'] / 1e6:.2f} -> {db['duration'] / 1e6:.2f} s")
    ra, rb = segs(da), segs(db)

    # ---- pista principal: la pista de video con más segmentos de cámara (path con .MOV/.mp4 que no sea png)
    def principal(rows):
        porp = defaultdict(list)
        for r in rows:
            if r["tipo"] == "video" and r["path"] and not r["path"].lower().endswith((".png", ".jpg")):
                porp[r["pista"]].append(r)
        return max(porp.values(), key=lambda v: sum(x["dur"] for x in v)) if porp else []
    pa, pb = principal(ra), principal(rb)
    fuentes = {r["path"] for r in pa}
    out.append(f"VIDEO principal: {len(pa)} tomas ({sum(r['dur'] for r in pa):.2f}s) -> {len(pb)} tomas ({sum(r['dur'] for r in pb):.2f}s)")

    def solapa(a, b):
        return a["path"] == b["path"] and min(a["src"] + a["dur"] * a["vel"], b["src"] + b["dur"] * b["vel"]) - max(a["src"], b["src"]) > 0.05
    usados = set()
    orden = []
    for a in pa:
        cand = [b for b in pb if solapa(a, b)]
        if not cand:
            out.append(f"  QUITÓ la toma {a['t']:.2f}s ({a['dur']:.2f}s, fuente {os.path.basename(a['path'])} {a['src']:.2f}s)")
            continue
        for b in cand:
            usados.add(b["id"])
        b = cand[0]
        orden.append(pb.index(b))
        ea, eb = a["src"] + a["dur"] * a["vel"], b["src"] + b["dur"] * b["vel"]
        cambios = []
        if len(cand) > 1:
            cambios.append(f"partida en {len(cand)}")
        if abs(a["src"] - b["src"]) > 0.03:
            cambios.append(f"inicio {a['src']:.2f}->{b['src']:.2f} ({(b['src'] - a['src']):+.2f})")
        if abs(ea - (cand[-1]["src"] + cand[-1]["dur"] * cand[-1]["vel"])) > 0.03:
            cambios.append(f"final {ea:.2f}->{cand[-1]['src'] + cand[-1]['dur'] * cand[-1]['vel']:.2f}")
        if b["vel"] != a["vel"]:
            cambios.append(f"velocidad {a['vel']}->{b['vel']}")
        if abs(b["vol"] - a["vol"]) > 0.01:
            cambios.append(f"volumen {a['vol']}->{b['vol']}")
        if (a["esc"], a["x"], a["y"]) != (b["esc"], b["x"], b["y"]):
            cambios.append(f"encuadre esc {a['esc']}->{b['esc']} x {a['x']}->{b['x']} y {a['y']}->{b['y']}")
        if a["kfs"] != b["kfs"]:
            cambios.append(f"keyframes {a['kfs']}->{b['kfs']}")
        if a["rot"] != b["rot"]:
            cambios.append(f"giro {a['rot']}->{b['rot']}")
        if cambios:
            out.append(f"  toma {a['t']:.2f}s -> {b['t']:.2f}s: " + "; ".join(cambios))
    for b in pb:
        if b["id"] not in usados:
            out.append(f"  AGREGÓ toma en {b['t']:.2f}s ({b['dur']:.2f}s, {os.path.basename(b['path'])} {b['src']:.2f}s, esc {b['esc']} x {b['x']} y {b['y']})")
    if orden != sorted(orden):
        out.append(f"  REORDENÓ tomas: orden nuevo {orden}")

    # ---- otras pistas de video (logos, imágenes, capas)
    def otras(rows, prin):
        ids = {r["id"] for r in prin}
        return [r for r in rows if r["tipo"] == "video" and r["id"] not in ids]
    oa, ob = otras(ra, pa), otras(rb, pb)
    usados = set()
    for a in oa:
        cand = [b for b in ob if b["nombre"] == a["nombre"] and b["id"] not in usados and abs(b["t"] - a["t"]) < 1.5]
        if not cand:
            out.append(f"  QUITÓ capa {a['nombre']} {a['t']:.2f}s ({a['dur']:.2f}s)")
            continue
        b = min(cand, key=lambda b: abs(b["t"] - a["t"])); usados.add(b["id"])
        c = []
        for k in ("t", "dur"):
            if abs(a[k] - b[k]) > 0.03:
                c.append(f"{k} {a[k]:.2f}->{b[k]:.2f}")
        for k in ("esc", "x", "y", "alfa", "kfs", "anims", "rot"):
            if a[k] != b[k]:
                c.append(f"{k} {a[k]}->{b[k]}")
        if c:
            out.append(f"  capa {a['nombre']} {a['t']:.2f}s: " + "; ".join(c))
    for b in ob:
        if b["id"] not in usados:
            out.append(f"  AGREGÓ capa {b['nombre']} en {b['t']:.2f}s ({b['dur']:.2f}s, esc {b['esc']} x {b['x']} y {b['y']}, anims {b['anims']})")

    # ---- audio
    aa = [r for r in ra if r["tipo"] == "audio"]
    ab = [r for r in rb if r["tipo"] == "audio"]
    usados = set()
    for a in aa:
        cand = [b for b in ab if b["nombre"] == a["nombre"] and b["id"] not in usados and abs(b["t"] - a["t"]) < 2.0]
        if not cand:
            out.append(f"  AUDIO quitado: {a['nombre']} {a['t']:.2f}s ({a['dur']:.2f}s, vol {a['vol']})")
            continue
        b = min(cand, key=lambda b: abs(b["t"] - a["t"])); usados.add(b["id"])
        c = []
        for k in ("t", "dur", "src"):
            if a[k] is not None and b[k] is not None and abs(a[k] - b[k]) > 0.03:
                c.append(f"{k} {a[k]:.2f}->{b[k]:.2f}")
        if abs(a["vol"] - b["vol"]) > 0.01:
            c.append(f"vol {a['vol']}->{b['vol']}")
        if a.get("fade") != b.get("fade"):
            c.append(f"fundidos {a.get('fade')}->{b.get('fade')}")
        if a["kfs"] != b["kfs"]:
            c.append(f"keyframes {a['kfs']}->{b['kfs']}")
        if a["vel"] != b["vel"]:
            c.append(f"velocidad {a['vel']}->{b['vel']}")
        if c:
            out.append(f"  AUDIO {a['nombre']} {a['t']:.2f}s: " + "; ".join(c))
    for b in ab:
        if b["id"] not in usados:
            out.append(f"  AUDIO agregado: {b['nombre']} en {b['t']:.2f}s ({b['dur']:.2f}s, desde {b['src'] or 0:.2f}s, vol {b['vol']}, fundidos {b.get('fade')})")

    # ---- textos
    ta = [r for r in ra if r["tipo"] == "text"]
    tb = [r for r in rb if r["tipo"] == "text"]
    out.append(f"TEXTOS {len(ta)} -> {len(tb)}")
    ca, cb = Counter(r["texto"] for r in ta), Counter(r["texto"] for r in tb)
    if ca != cb:
        quit_, nue = ca - cb, cb - ca
        if quit_:
            out.append("  textos quitados/cambiados: " + " | ".join(repr(x) for x in quit_.elements()))
        if nue:
            out.append("  textos nuevos/editados: " + " | ".join(repr(x) for x in nue.elements()))
    for k in ("fuente", "tam", "esc", "y", "x", "color", "sombra", "borde"):
        va, vb = Counter(r[k] for r in ta), Counter(r[k] for r in tb)
        if va != vb:
            out.append(f"  {k}: {dict(va.most_common(6))} -> {dict(vb.most_common(6))}")
    an_a, an_b = Counter(x for r in ta for x in r["anims"]), Counter(x for r in tb for x in r["anims"])
    if an_a != an_b:
        out.append(f"  animaciones de texto: {dict(an_a)} -> {dict(an_b)}")
    # textos iguales con otro tiempo
    porx = defaultdict(list)
    for r in tb:
        porx[r["texto"]].append(r)
    mov = []
    for a in ta:
        for b in porx.get(a["texto"], []):
            if abs(b["t"] - a["t"]) < 3 and (abs(b["t"] - a["t"]) > 0.05 or abs(b["dur"] - a["dur"]) > 0.05):
                mov.append(f"{a['texto'][:18]!r} {a['t']:.2f}/{a['dur']:.2f}->{b['t']:.2f}/{b['dur']:.2f}")
                break
    if mov:
        out.append(f"  tiempos de texto cambiados ({len(mov)}): " + " | ".join(mov[:10]))

    # ---- efectos, filtros, ajustes, stickers
    for tipo in ("effect", "filter", "adjust", "sticker"):
        xa = Counter((r["nombre"]) for r in ra if r["tipo"] == tipo)
        xb = Counter((r["nombre"]) for r in rb if r["tipo"] == tipo)
        if xa != xb:
            out.append(f"{tipo.upper()}: {dict(xa)} -> {dict(xb)}")
    # efectos sobre los clips (material_effects / filtros en extra refs)
    return out


if __name__ == "__main__":
    for l in comparar(sys.argv[1], sys.argv[2]):
        print(l)
