import json, os, sys, statistics as st
from collections import Counter

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
PROJECTS = sys.argv[1].split("|")
OUT = sys.argv[2]

US = 1e6
lines = []


def out(s=""):
    lines.append(s)


def r(x, n=2):
    return round(x, n) if isinstance(x, (int, float)) else x


def stats(vals):
    if not vals:
        return "-"
    return f"n={len(vals)} prom={r(st.mean(vals))} med={r(st.median(vals))} min={r(min(vals))} max={r(max(vals))}"


def text_of(mat):
    try:
        return json.loads(mat.get("content", "{}")).get("text", "")
    except Exception:
        return ""


def styles_of(mat):
    try:
        return json.loads(mat.get("content", "{}")).get("styles", [])
    except Exception:
        return []


for name in PROJECTS:
    d = json.load(open(os.path.join(DRAFTS, name, "draft_content.json"), encoding="utf-8"))
    M = d["materials"]
    idx = {}
    for cat, lst in M.items():
        if isinstance(lst, list):
            for m in lst:
                if isinstance(m, dict) and "id" in m:
                    idx[m["id"]] = (cat, m)

    cw, ch = d["canvas_config"]["width"], d["canvas_config"]["height"]
    dur = d["duration"] / US
    out("=" * 90)
    out(f"PROYECTO {name} | {dur:.1f}s | {cw}x{ch} | {d['fps']}fps")

    vtracks = [t for t in d["tracks"] if t["type"] == "video"]
    ttracks = [t for t in d["tracks"] if t["type"] == "text"]
    atracks = [t for t in d["tracks"] if t["type"] == "audio"]
    other = [t for t in d["tracks"] if t["type"] not in ("video", "text", "audio")]

    # --- Sources
    srcs = Counter()
    folders = Counter()
    for v in M.get("videos", []):
        srcs[(v.get("type"), v.get("material_name"), v.get("width"), v.get("height"))] += 1
        folders[os.path.dirname(v.get("path", ""))] += 1
    out(f"Carpetas de material: {dict(folders)}")
    out(f"Archivos fuente distintos: {len(srcs)} -> " + "; ".join(f"{t}:{n} {w}x{h}" for (t, n, w, h) in list(srcs)[:12]))

    # --- Video tracks
    for ti, t in enumerate(vtracks):
        segs = t["segments"]
        role = "PRINCIPAL" if ti == 0 else f"CAPA {ti}"
        durs = [s["target_timerange"]["duration"] / US for s in segs]
        cover = sum(durs)
        out(f"-- Video {role}: {len(segs)} clips, cubre {cover:.1f}s ({100*cover/dur:.0f}% del video)")
        out(f"   duracion clips: {stats(durs)}")
        if ti == 0 and dur:
            out(f"   cortes por minuto: {r(len(segs)/(dur/60),1)}")
        zooms, rel_zooms, kf_types, kf_desc, vols, speeds, anims, poss, mats_types = [], [], Counter(), [], [], [], Counter(), [], Counter()
        for s in segs:
            cat, m = idx.get(s["material_id"], (None, {}))
            mats_types[m.get("type")] += 1
            sw, sh = m.get("width") or cw, m.get("height") or ch
            fit = min(cw / sw, ch / sh)
            fill = max(cw / (sw * fit), ch / (sh * fit))
            sc = s["clip"]["scale"]["x"]
            zooms.append(sc)
            rel_zooms.append(sc / fill)
            poss.append((r(s["clip"]["transform"].get("x", 0)), r(s["clip"]["transform"].get("y", 0))))
            vols.append(s.get("volume", 0))
            speeds.append(s.get("speed", 1))
            for kf in s.get("common_keyframes", []):
                kf_types[kf["property_type"]] += 1
                kl = kf["keyframe_list"]
                if kf["property_type"] == "KFTypeScaleX" and len(kl) >= 2:
                    a, b = kl[0], kl[-1]
                    kf_desc.append(f"{r(a['values'][0]/fill)}x->{r(b['values'][0]/fill)}x en {r((b['time_offset']-a['time_offset'])/US)}s ({a['curveType']})")
            for ref in s.get("extra_material_refs", []):
                c, em = idx.get(ref, (None, {}))
                if c == "material_animations":
                    for an in em.get("animations", []):
                        anims[f"{an.get('type')}:{an.get('name')}"] += 1
                elif c in ("transitions", "effects", "video_effects", "filters"):
                    anims[f"{c}:{em.get('name')}"] += 1
        out(f"   tipos de material: {dict(mats_types)}")
        out(f"   zoom (vs pantalla llena): {stats(rel_zooms)}")
        out(f"   zooms por clip: {[r(z) for z in rel_zooms][:30]}")
        out(f"   posiciones x,y: {poss[:20]}")
        out(f"   volumen clips: {Counter(r(v) for v in vols)} | velocidades: {Counter(r(v) for v in speeds)}")
        out(f"   keyframes: {dict(kf_types)} ({sum(1 for s in segs if s.get('common_keyframes'))}/{len(segs)} clips con keyframes)")
        for k in kf_desc[:12]:
            out(f"     zoom animado: {k}")
        if anims:
            out(f"   animaciones/efectos en clips: {dict(anims)}")
        if ti > 0:
            out(f"   inicio de cada b-roll (s): {[r(s['target_timerange']['start']/US,1) for s in segs][:25]}")

    # --- Text
    for ti, t in enumerate(ttracks):
        segs = t["segments"]
        types, fonts, colors, sizes, ys, scales, words, chars, durs = Counter(), Counter(), Counter(), Counter(), [], [], [], [], []
        upper, edited, multi_color, anims, borders, bgs, shadows, kws, tmpl = 0, 0, 0, Counter(), Counter(), Counter(), Counter(), 0, Counter()
        samples = []
        for s in segs:
            cat, m = idx.get(s["material_id"], (None, {}))
            types[m.get("type")] += 1
            txt = text_of(m)
            samples.append((r(s["target_timerange"]["start"] / US, 1), txt))
            fonts[m.get("font_title")] += 1
            colors[m.get("text_color")] += 1
            sizes[m.get("font_size")] += 1
            ys.append(s["clip"]["transform"].get("y", 0))
            scales.append(s["clip"]["scale"]["x"])
            words.append(len(txt.split()))
            chars.append(len(txt))
            durs.append(s["target_timerange"]["duration"] / US)
            if txt and txt == txt.upper() and any(c.isalpha() for c in txt):
                upper += 1
            rt = (m.get("recognize_text") or "").strip().lower()
            if rt and txt.strip().lower() not in rt:
                edited += 1
            stl = styles_of(m)
            cols = {json.dumps(x.get("fill", {}).get("content", {}).get("solid", {}).get("color")) for x in stl}
            if len(cols) > 1:
                multi_color += 1
            borders[(r(m.get("border_width", 0)), m.get("border_color"))] += 1 if m.get("border_color") else 0
            if m.get("background_color"):
                bgs[(m.get("background_color"), r(m.get("background_alpha")))] += 1
            if m.get("has_shadow"):
                shadows[(m.get("shadow_color"), r(m.get("shadow_alpha")), r(m.get("shadow_distance")))] += 1
            if m.get("subtitle_keywords"):
                kws += 1
            if m.get("caption_template_info", {}).get("resource_name"):
                tmpl[m["caption_template_info"]["resource_name"]] += 1
            for ref in s.get("extra_material_refs", []):
                c, em = idx.get(ref, (None, {}))
                if c == "material_animations":
                    for an in em.get("animations", []):
                        anims[f"{an.get('type')}:{an.get('name')} {r(an.get('duration',0)/US)}s"] += 1
        role = "SUBTITULOS" if types.get("subtitle", 0) > len(segs) / 2 else "TEXTO"
        out(f"-- Texto pista {ti} ({role}): {len(segs)} textos | tipos {dict(types)}")
        out(f"   fuentes {dict(fonts)} | colores {dict(colors)} | tamaños {dict(sizes)}")
        out(f"   escala en pantalla: {stats(scales)} | posicion y (0=centro, -1=abajo): {stats(ys)}")
        out(f"   palabras por texto: {stats(words)} | caracteres: {stats(chars)} | duracion: {stats(durs)}")
        out(f"   en MAYUSCULAS: {upper}/{len(segs)} | multicolor (palabra resaltada): {multi_color} | corregidos a mano vs auto: {edited}")
        out(f"   borde: {dict(+borders)} | fondo: {dict(bgs)} | sombra: {dict(shadows)} | keywords auto: {kws} | plantilla: {dict(tmpl)}")
        out(f"   animaciones: {dict(anims)}")
        if role == "SUBTITULOS":
            out(f"   primeros: {samples[:10]}")
            out(f"   ultimos: {samples[-6:]}")
        else:
            out(f"   textos: {samples[:15]}")

    # --- Audio
    for ti, t in enumerate(atracks):
        segs = t["segments"]
        kinds, vols, fades, effs = Counter(), [], 0, Counter()
        for s in segs:
            cat, m = idx.get(s["material_id"], (None, {}))
            kinds[(m.get("type"), m.get("name"))] += 1
            vols.append(s.get("volume", 1))
            for ref in s.get("extra_material_refs", []):
                c, em = idx.get(ref, (None, {}))
                if c == "audio_fades":
                    fades += 1
                    effs[f"fade in {r(em.get('fade_in_duration',0)/US)}s / out {r(em.get('fade_out_duration',0)/US)}s"] += 1
                elif c in ("audio_effects", "loudnesses", "vocal_separations"):
                    if c == "vocal_separations" and not em.get("choice"):
                        continue
                    label = em.get("name") or em.get("type") or c
                    if c == "loudnesses":
                        label = f"normalizar volumen enable={em.get('enable')} target={em.get('target_loudness')}"
                    effs[f"{c}:{label}"] += 1
        durs = [s["target_timerange"]["duration"] / US for s in segs]
        out(f"-- Audio pista {ti}: {len(segs)} clips, {sum(durs):.1f}s | {dict(kinds)}")
        out(f"   volumen: {Counter(r(v) for v in vols)} | efectos: {dict(effs)}")

    for t in other:
        names = Counter()
        for s in t["segments"]:
            c, m = idx.get(s["material_id"], (None, {}))
            names[f"{c}:{m.get('name')}"] += 1
        out(f"-- Pista {t['type']}: {len(t['segments'])} | {dict(names)}")

    for k in ("effects", "video_effects", "transitions", "stickers", "filters", "hsl", "color_curves", "audio_effects"):
        if M.get(k):
            out(f"Materiales {k}: " + str(Counter(f"{m.get('type')}:{m.get('name')}" for m in M[k])))
    cv = Counter((m.get("type"), m.get("color"), r(m.get("blur", 0))) for m in M.get("canvases", []))
    out(f"Fondos de lienzo: {dict(cv)}")
    out(f"Marcadores: {len(M.get('time_marks', []))}")

open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("ok", len(lines))
