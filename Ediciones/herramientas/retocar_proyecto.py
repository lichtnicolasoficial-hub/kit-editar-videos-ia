"""Second pass on a Persona reel the user already edited by hand in CapCut: copy "<proyecto>" to "<nuevo>" (their
version stays untouched) and apply, on top of every hand edit:
  - subtitulos: every text at Persona's scale (1.5 since 2026-10-14; 1.7 before) and inside the frame (texto_capcut.ajustar)
  - mover_subtitulos: every text moved by dy and scaled by a factor, layout kept (below her chin, 2026-10-14)
  - realinear_imagenes: collage cards left behind by a ripple delete go back onto their words (map plan -> cuts)
  - cambiar_toma: one clip swapped for another take (video + voice), the words inside it re-timed by anchors and
    everything after it moved by the difference
  - imagenes: cards/banners shown at most N s (a short overlap with the next card becomes a straight cut)
  - musica: a song under the whole video, from a given second, with a fade out
  - musica_final: the song the user already put stays; leftovers of other songs go ("quitar": name parts) and it comes
    up x"sube" after her last word ("fin_voz_src" of the last clip), fading out with the picture (as "cierre")
  - rutas: media moved on disk {"old path": "new path"} (2026-10-22: the songs were gone from Downloads)
Usage: python retocar_proyecto.py <retoque.json> [--simular <folder>]   (CapCut closed)
  --simular: only writes <folder>/<nuevo>/draft_content.json (CapCut may stay open): pass that folder's absolute path
  as the project to plan_desde_draft.py / restos_en_cortes.py / apretar_pausas.py to check it before building
retoque.json: {"proyecto", "nuevo", "plan"?, "realinear_imagenes"?, "cambiar_toma"? {"t", "src_nuevo", "dur",
  "anclas": [[src_viejo, src_nuevo], ...], "quitar": {"texto del subtitulo": "parte a quitar"}},
  "imagenes"? {"max_s", "max_banner_s"}, "subtitulos"? {"escala", "max_ancho"},
  "mover_subtitulos"? {"dy", "factor"} (every text, hook and CTA included),
  "ubicar_subtitulos"? {"textos": [{"id": text segment id, "y", "escala"?}], "cartas"?: [{"id": photo segment id, "y"}]},
  "musica"? {"path", "src", "volumen",
  "fade_out_s"}, "musica_final"? {"quitar": [...], "fin_voz_src", "sube"}, "rutas"? {"old": "new"}}
"""
import copy, json, os, shutil, subprocess, sys, time, uuid
import texto_capcut as TC

D = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "User Data", "Projects", "com.lveditor.draft")
SPEC_P = os.path.abspath(sys.argv[1])
SPEC = json.load(open(SPEC_P, encoding="utf-8"))
W = os.path.dirname(SPEC_P)
FPS = 30
SIM = sys.argv[sys.argv.index("--simular") + 1] if "--simular" in sys.argv else None
if not SIM and "CapCut.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True).stdout:
    sys.exit("CapCut esta abierto: cierralo antes de crear proyectos.")
SRC = os.path.join(D, SPEC["proyecto"])
d = json.load(open(os.path.join(SRC, "draft_content.json"), encoding="utf-8"))
M = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
log = []


def uid():
    return str(uuid.uuid4()).upper()


def us(t):
    return int(round(t * 1e6))


def fr(t_us):  # snap to the frame grid
    return int(round(round(t_us * FPS / 1e6) * 1e6 / FPS))


def tr(s):
    return s["target_timerange"]["start"] / 1e6, (s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / 1e6


def set_tr(s, a, b, photo=False):
    s["target_timerange"] = {"start": fr(us(a)), "duration": max(fr(us(b)) - fr(us(a)), round(1e6 / FPS))}
    if photo and s.get("source_timerange"):
        s["source_timerange"] = {"start": 0, "duration": s["target_timerange"]["duration"]}


main = d["tracks"][0]
assert main["type"] == "video"
fotos = [(t, s) for t in d["tracks"][1:] if t["type"] == "video" for s in t["segments"] if M[s["material_id"]][1].get("type") == "photo"]
voz_tr = next(t for t in d["tracks"] if t["type"] == "audio" and any(M[s["material_id"]][1].get("name", "").endswith("_voz.wav") for s in t["segments"]))


def es_banner(s):  # film stills ride above the head (collage.py "arriba")
    return s["clip"]["transform"]["y"] > 0.5


# ---------------------------------------------------------------- 1) cards left behind by a ripple delete
if SPEC.get("realinear_imagenes") and SPEC.get("plan"):
    plan = json.load(open(os.path.join(W, SPEC["plan"]), encoding="utf-8"))
    pcl, t0 = [], 0.0
    for c in plan["timeline"]:
        pcl.append((c["src_start_s"], t0, c["t_dur_us"] / 1e6, c.get("path") or plan["cam_A"]))
        t0 += c["t_dur_us"] / 1e6
    dcl = [(s["source_timerange"]["start"] / 1e6, *tr(s)) for s in main["segments"]]

    def mapear(t):
        for s0, a, du, _ in pcl:
            if a - 1e-3 <= t < a + du:
                src = s0 + (t - a)
                for s2, a2, b2 in dcl:
                    if s2 - 0.05 <= src < s2 + (b2 - a2):
                        return a2 + (src - s2)
        return None
    by_name = {os.path.basename(im["path"]): im for im in plan.get("imagenes") or []}
    for t, s in fotos:
        im = by_name.get(os.path.basename(M[s["material_id"]][1]["path"]))
        if not im:
            continue
        a, b = tr(s)
        m = mapear(im["t"] + 0.01)
        if m is not None and abs(a - m) > 1.0:  # > 1 s off its word: moved by the ripple, not by hand
            set_tr(s, m, m + (b - a), photo=True)
            log.append(f"imagen {os.path.basename(im['path'])}: {a:.2f}s -> {m:.2f}s (vuelve a su palabra)")

# ---------------------------------------------------------------- 2) change one clip (other take / trimmed edges)
def cambiar_clip(t_clip, new_src, new_dur, anclas=None, seguir=None):
    """The clip that starts at t_clip (and its voice) plays new_src for new_dur s; everything after it moves by the
    difference. anclas = [[old_src, new_src], ...] re-times what sits on the clip (other take); without anclas
    the texts/photos on the clip stay on their source moment (edge trims). seguir: extra segments to stretch to
    the clip's new end (the closing hold). Returns the shift of what follows (s)."""
    seg = next(s for s in main["segments"] if abs(s["target_timerange"]["start"] / 1e6 - t_clip) < 0.02)
    voz = next(s for s in voz_tr["segments"] if abs(s["target_timerange"]["start"] / 1e6 - t_clip) < 0.02)
    old_src, old_dur = seg["source_timerange"]["start"] / 1e6, seg["target_timerange"]["duration"] / 1e6
    new_dur = fr(us(new_dur)) / 1e6
    T0 = seg["target_timerange"]["start"] / 1e6
    if anclas is not None:
        anc = sorted([[old_src, new_src]] + anclas + [[old_src + old_dur, new_src + new_dur]])

        def interp(x):
            for (x0, y0), (x1, y1) in zip(anc, anc[1:]):
                if x0 <= x <= x1:
                    return y0 + (y1 - y0) * (x - x0) / (x1 - x0 or 1)
            return anc[-1][1]
    else:
        def interp(x):
            return min(max(x, new_src), new_src + new_dur)

    def T(t):
        return T0 + interp(old_src + (t - T0)) - new_src
    T0_us = seg["target_timerange"]["start"]
    T1_us = T0_us + seg["target_timerange"]["duration"]
    d_us = fr(us(new_dur)) - seg["target_timerange"]["duration"]  # exact, so the following clips stay butt-joined
    for s in (seg, voz):
        s["source_timerange"] = {"start": us(new_src), "duration": fr(us(new_dur))}
        s["target_timerange"]["duration"] = fr(us(new_dur))
    for kf in seg.get("common_keyframes") or []:  # the slow zoom: its keyframes live in source time
        for p in kf["keyframe_list"]:
            p["time_offset"] = us(new_src + (p["time_offset"] / 1e6 - old_src) * new_dur / old_dur)
    for t in d["tracks"]:
        for s in list(t["segments"]):
            if s is seg or s is voz:
                continue
            a_us = s["target_timerange"]["start"]
            b_us = a_us + s["target_timerange"]["duration"]
            if b_us <= T0_us:
                continue
            na = a_us + d_us if a_us >= T1_us else (a_us if a_us < T0_us else fr(us(T(a_us / 1e6))))
            nb = b_us + d_us if b_us > T1_us + 1000 else fr(us(T(b_us / 1e6)))
            if seguir and s in seguir:
                nb = T1_us + d_us
            if nb - na < round(1e6 / FPS):  # it sat on the part that was cut away
                t["segments"].remove(s)
                continue
            s["target_timerange"] = {"start": na, "duration": nb - na}
            if M.get(s["material_id"], (None, {}))[1].get("type") == "photo" and s.get("source_timerange"):
                s["source_timerange"] = {"start": 0, "duration": nb - na}
    d["duration"] += d_us
    return d_us / 1e6


for rc in sorted(SPEC.get("recortes") or [], key=lambda r: -r["t"]):  # from the end, so earlier times stay valid
    seg = next(s for s in main["segments"] if abs(s["target_timerange"]["start"] / 1e6 - rc["t"]) < 0.02)
    s0 = seg["source_timerange"]["start"] / 1e6
    s1 = s0 + seg["target_timerange"]["duration"] / 1e6
    n0, n1 = rc.get("inicio_src", s0), rc.get("fin_src", s1)
    cambiar_clip(rc["t"], n0, n1 - n0)
    log.append(f"clip {rc['t']:.2f}s: {s0:.2f}-{s1:.2f} -> {n0:.2f}-{n1:.2f} ({rc.get('nota', '')})")

CT = SPEC.get("cambiar_toma")
if CT:
    seg = next(s for s in main["segments"] if abs(s["target_timerange"]["start"] / 1e6 - CT["t"]) < 0.02)
    old_src, old_dur = seg["source_timerange"]["start"] / 1e6, seg["target_timerange"]["duration"] / 1e6
    new_src, new_dur = CT["src_nuevo"], fr(us(CT["dur"])) / 1e6
    delta = cambiar_clip(CT["t"], new_src, new_dur, anclas=CT["anclas"])
    for txt, quitar in (CT.get("quitar") or {}).items():  # a word the new take does not say
        for s in next(t for t in d["tracks"] if t["type"] == "text")["segments"]:
            m = M[s["material_id"]][1]
            c = json.loads(m["content"])
            if c["text"] != txt:
                continue
            i, n = c["text"].index(quitar), len(quitar)
            c["text"] = c["text"][:i] + c["text"][i + n:]
            styles = []
            for st in c["styles"]:
                a, b = st["range"]
                a2 = a if a <= i else max(i, a - n)
                b2 = b if b <= i else max(i, b - n)
                if b2 > a2:
                    styles.append(dict(st, range=[a2, b2]))
            c["styles"] = styles
            m["content"] = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
            m["recognize_text"] = c["text"]
            wd = m.get("words") or {}
            if quitar.strip() in (wd.get("text") or []):  # CapCut's per-word timing list
                j = wd["text"].index(quitar.strip())
                for key in ("start_time", "end_time", "text"):
                    del wd[key][j:j + 2]
            if m.get("base_content"):
                base = json.loads(m["base_content"])
                base["text"], base["styles"] = c["text"], copy.deepcopy(styles)
                m["base_content"] = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
            log.append(f"subtitulo '{txt}' -> '{c['text']}'")
    log.append(f"toma {old_src:.2f}s ({old_dur:.2f}s) -> {new_src:.2f}s ({new_dur:.2f}s); lo siguiente se corre {delta:+.2f}s")

# ---------------------------------------------------------------- 3) shorter cards
IM = SPEC.get("imagenes")
if IM:
    for banner in (False, True):
        grupo = sorted((s for _, s in fotos if es_banner(s) == banner), key=lambda s: s["target_timerange"]["start"])
        cap = IM["max_banner_s"] if banner else IM["max_s"]
        for k, s in enumerate(grupo):
            a, b = tr(s)
            nb = min(b, a + cap)
            for t_n in sorted(tr(x)[0] for x in grupo[k + 1:] if tr(x)[0] > a):
                if t_n <= nb - 0.4:  # stacks on this one for a while: fine
                    continue
                if t_n <= nb or (t_n < nb + 0.35 and t_n <= b):  # lands as this one leaves / tiny gap: straight cut
                    nb = t_n
                break
            if abs(nb - b) > 1e-3:
                set_tr(s, a, nb, photo=True)
        log.append(f"{'escenas' if banner else 'cartas'}: maximo {cap}s en pantalla")

# ---------------------------------------------------------------- 4) subtitles inside the frame
SB = SPEC.get("subtitulos")
if SB:
    n_fit = 0
    primero = min((s for t in d["tracks"] if t["type"] == "text" for s in t["segments"]), key=lambda s: s["target_timerange"]["start"])
    for t in d["tracks"]:
        if t["type"] != "text":
            continue
        for s in t["segments"]:
            m = M[s["material_id"]][1]
            c = json.loads(m["content"])
            gancho = s is primero and "\n" in c["text"]
            txt, sc = TC.ajustar(c, SB.get("escala", 1.5), SB.get("max_ancho", TC.MAX_ANCHO), max_lineas=4 if gancho else 2,
                                 gancho=gancho, escala_min=1.3 if gancho else 1.0)
            if txt != c["text"] or abs(sc - SB.get("escala", 1.5)) > 1e-3:
                n_fit += 1
            if txt != c["text"]:
                c["text"] = txt
                m["content"] = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
                m["recognize_text"] = txt
                if m.get("base_content"):
                    base = json.loads(m["base_content"])
                    base["text"] = txt
                    m["base_content"] = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
            s["clip"]["scale"] = {"x": sc, "y": sc}
    log.append(f"subtitulos a escala {SB.get('escala', 1.5)}; {n_fit} reacomodados para que entren en pantalla")

# ---------------------------------------------------------------- 4b) every text lower / smaller, layout kept
# 2026-10-14 Persona: the subtitles covered her face (chin, mouth) "un poco más pequeños o un poco más abajo". All texts
# (hook, chunks, the CTA keyword and the CTA rest under it) move by the same dy and shrink by the same factor, so their
# relative layout stays as approved.
MS = SPEC.get("mover_subtitulos")
if MS:
    n = 0
    for t in d["tracks"]:
        if t["type"] != "text":
            continue
        for s in t["segments"]:
            cl = s["clip"]
            cl["transform"]["y"] = round(cl["transform"]["y"] + MS.get("dy", 0.0), 4)
            sc = round(cl["scale"]["x"] * MS.get("factor", 1.0), 3)
            cl["scale"] = {"x": sc, "y": sc}
            n += 1
    log.append(f"{n} textos movidos {MS.get('dy', 0.0):+.2f} en y y escalados x{MS.get('factor', 1.0)}")

# ---------------------------------------------------------------- 4c) each text at its own height / scale
# (19-10-2026, "en el pecho, que no le tapen la cara en ningun momento": caro\subs_pecho.py measures her chin and
# the collage cards frame by frame and writes one y and scale per text segment id)
US = SPEC.get("ubicar_subtitulos")
if US:
    # "textos": subtitles (y + scale); "cartas": collage cards nudged down so a subtitle never sits on them (y)
    por_id = {x["id"]: x for x in US.get("textos", []) + US.get("cartas", [])}
    n = 0
    for t in d["tracks"]:
        if t["type"] not in ("text", "video"):
            continue
        for s in t["segments"]:
            x = por_id.get(s["id"])
            if not x:
                continue
            cl = s["clip"]
            cl["transform"]["y"] = round(x["y"], 4)
            if "escala" in x:
                cl["scale"] = {"x": round(x["escala"], 3), "y": round(x["escala"], 3)}
            n += 1
    log.append(f"{n} de {len(por_id)} textos y cartas ubicados uno por uno")

# ---------------------------------------------------------------- 5) music
MU = SPEC.get("musica")
if MU:
    tpl_d = json.load(open(os.path.join(D, "Molde 16x9 cine", "draft_content.json"), encoding="utf-8"))
    TM = {m["id"]: (k, m) for k, v in tpl_d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
    t_seg = next(s for t in tpl_d["tracks"] if t["type"] == "audio" for s in t["segments"]
                 if not TM[s["material_id"]][1].get("name", "").endswith("_voz.wav"))
    mat = copy.deepcopy(TM[t_seg["material_id"]][1])
    dur_song = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", MU["path"]],
                                    capture_output=True, text=True).stdout.strip())
    mat.update({"id": uid(), "path": MU["path"].replace("\\", "/"), "name": os.path.basename(MU["path"]), "duration": us(dur_song)})
    d["materials"]["audios"].append(mat)
    total = d["duration"]
    tramos = MU.get("tramos") or [[0, MU["volumen"]]]  # [[t_start, volume], ...]: the song runs on, only the level steps
    track = {"id": uid(), "type": "audio", "segments": [], "flag": 0, "attribute": 0, "name": "", "is_default_name": True}
    for k, (t_a, vol) in enumerate(tramos):
        a = fr(us(t_a))
        b = fr(us(tramos[k + 1][0])) if k + 1 < len(tramos) else total
        seg = copy.deepcopy(t_seg)
        refs = []
        for r in t_seg["extra_material_refs"]:
            cat, rm = TM[r]
            nm = copy.deepcopy(rm)
            nm["id"] = uid()
            if cat == "audio_fades":
                nm.update({"fade_in_duration": 0, "fade_out_duration": us(MU.get("fade_out_s", 2.0)) if k == len(tramos) - 1 else 0})
            d["materials"].setdefault(cat, []).append(nm)
            refs.append(nm["id"])
        seg.update({"id": uid(), "material_id": mat["id"], "extra_material_refs": refs, "volume": vol,
                    "source_timerange": {"start": us(MU["src"]) + a, "duration": b - a},
                    "target_timerange": {"start": a, "duration": b - a}, "track_render_index": len(d["tracks"])})
        track["segments"].append(seg)
    d["tracks"].append(track)
    log.append(f"musica {mat['name']} desde {MU['src']}s, volumen {' / '.join(str(v) for _, v in tramos)}, "
               f"fade {MU.get('fade_out_s', 2.0)}s")

# ---------------------------------------------------------------- 6) the closing (call to action)
# 2026-10-14 the user: "en la parte del llamado a la acción creo que podríamos mejorar ese final". The CTA keyword
# ("Sígueme", the word to comment) appears when she says it and STAYS big until the end, the rest of the CTA keeps
# flowing under it, the last shot holds 1-1.7 s on her after the last word (clean silence only) and the music
# comes up a little there and fades out with the picture (no fade under her last words, no black tail).
CI = SPEC.get("cierre")
if CI:
    texts = [(t, s) for t in d["tracks"] if t["type"] == "text" for s in t["segments"]]

    def texto(s):
        return json.loads(M[s["material_id"]][1]["content"])["text"].replace("\n", " ").strip()
    last_t, last_s = max(texts, key=lambda ts: ts[1]["target_timerange"]["start"])
    clave_t, clave = max(((t, s) for t, s in texts if texto(s) == CI["palabra"]), key=lambda ts: ts[1]["target_timerange"]["start"])
    ultimo = main["segments"][-1]
    s0 = ultimo["source_timerange"]["start"] / 1e6
    t_ult = ultimo["target_timerange"]["start"] / 1e6
    t_fin_voz = t_ult + CI["fin_voz_src"] - s0  # end of her last word, on the timeline
    cambiar_clip(t_ult, s0, CI["fin_src"] - s0, seguir=[last_s, clave])
    total = d["duration"]
    # the keyword: own track, from the moment she says it to the end, bigger, in her emphasis style
    clave_t["segments"].remove(clave)
    m = M[clave["material_id"]][1]
    c = json.loads(m["content"])
    if CI.get("estilo"):
        path, size, ital = TC.ESTILOS[CI["estilo"]]
        for st in c["styles"]:
            st["font"] = {"path": os.path.join(TC.FX, path).replace("\\", "/"), "id": path.split("/")[0]}
            st["size"], st["italic"] = size, ital
        m["content"] = json.dumps(c, ensure_ascii=False, separators=(",", ":"))
        if m.get("base_content"):
            base = json.loads(m["base_content"])
            base["styles"] = copy.deepcopy(c["styles"])
            m["base_content"] = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
        f0 = c["styles"][0]["font"]
        titulo = {"light": "Montserrat Light", "bold": "Montserrat Bold", "serif": "Adobe Caslon Pro", "bebas": "Bebas Neue"}[CI["estilo"]]
        m.update({"font_path": f0["path"], "font_resource_id": f0["id"], "font_title": titulo})
        if m.get("fonts"):
            m["fonts"] = [dict(m["fonts"][0], id=uid(), resource_id=f0["id"], effect_id=f0["id"], path=f0["path"], title=titulo)]
    esc = min(CI.get("escala", 2.3), CI.get("escala", 2.3) * TC.MAX_ANCHO / max(TC.lineas(c, CI.get("escala", 2.3))))
    a_us = clave["target_timerange"]["start"]
    clave["target_timerange"] = {"start": a_us, "duration": total - a_us}
    clave["clip"]["scale"] = {"x": round(esc, 3), "y": round(esc, 3)}
    clave["clip"]["transform"]["y"] = CI.get("y", clave["clip"]["transform"]["y"])
    d["tracks"].append({"id": uid(), "type": "text", "segments": [clave], "flag": 1, "attribute": 0, "name": "",
                        "is_default_name": True})
    for t, s in texts:  # the rest of the CTA flows under the keyword
        if s is not clave and s["target_timerange"]["start"] > a_us:
            s["clip"]["transform"]["y"] = CI.get("y_resto", -0.13)
    log.append(f"cierre: '{CI['palabra']}' grande desde {a_us / 1e6:.2f}s hasta el final (escala {esc:.2f}); "
               f"plano final {total / 1e6 - t_fin_voz:.2f}s despues de la ultima palabra")


def musica_sube(t_fin_voz, factor):
    """The music comes up x factor a little after her last word and fades out with the picture (no black tail)."""
    mus = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
           if not M[s["material_id"]][1].get("name", "").endswith("_voz.wav")]
    if not mus:
        return
    total = d["duration"]
    cola = max(mus, key=lambda s: s["target_timerange"]["start"])
    mtr = next(t for t in d["tracks"] if cola in t["segments"])
    mat = M[cola["material_id"]][1]
    a = cola["target_timerange"]["start"]
    cut = fr(us(t_fin_voz + 0.15))
    end = total
    src_a = cola["source_timerange"]["start"]
    if src_a + (end - a) > mat["duration"]:
        end = a + mat["duration"] - src_a  # the song is shorter: it ends where it ends
    cola["target_timerange"]["duration"] = cut - a
    cola["source_timerange"]["duration"] = cut - a
    if not any(M[r][0] == "audio_fades" for r in cola["extra_material_refs"]):  # the user's own song came without one
        nf = {"id": uid(), "type": "audio_fade", "fade_type": 0, "fade_in_duration": 0, "fade_out_duration": 0}
        d["materials"].setdefault("audio_fades", []).append(nf)
        M[nf["id"]] = ("audio_fades", nf)
        cola["extra_material_refs"].append(nf["id"])
    sube = copy.deepcopy(cola)
    refs = []
    for r in cola["extra_material_refs"]:
        cat, rm = M[r]
        if cat == "audio_fades":
            rm["fade_out_duration"] = 0  # no fade under her last words any more
            nm = copy.deepcopy(rm)
            nm.update({"id": uid(), "fade_in_duration": 0, "fade_out_duration": max(0, end - cut - us(0.35))})
        else:
            nm = copy.deepcopy(rm)
            nm["id"] = uid()
        d["materials"].setdefault(cat, []).append(nm)
        M[nm["id"]] = (cat, nm)
        refs.append(nm["id"])
    sube.update({"id": uid(), "extra_material_refs": refs, "volume": round(cola["volume"] * factor, 3),
                 "source_timerange": {"start": src_a + (cut - a), "duration": end - cut},
                 "target_timerange": {"start": cut, "duration": end - cut}})
    mtr["segments"].append(sube)
    log.append(f"musica: sube x{factor} desde {cut / 1e6:.2f}s y se apaga con la imagen")


if CI:  # music: up a little after her last word, fading out with the picture
    musica_sube(t_fin_voz, CI.get("musica_sube", 1.6))

# ---------------------------------------------------------------- 6b) the user's song, cleaned up for the closing
MF = SPEC.get("musica_final")
QUITADOS = set()
if MF:
    for t in [t for t in d["tracks"] if t["type"] == "audio"]:
        for s in list(t["segments"]):
            nombre = M[s["material_id"]][1].get("name", "")
            if any(q in nombre for q in MF.get("quitar", [])):
                t["segments"].remove(s)
                log.append(f"musica: quitado '{nombre}' ({s['target_timerange']['start'] / 1e6:.2f}s, "
                           f"{s['target_timerange']['duration'] / 1e6:.2f}s)")
        if not t["segments"]:
            d["tracks"].remove(t)
    usados = {s["material_id"] for t in d["tracks"] for s in t["segments"]}
    for m in list(d["materials"].get("audios", [])):  # out of the media panel too, or CapCut asks for the missing file
        if m["id"] not in usados and any(q in m.get("name", "") for q in MF.get("quitar", [])):
            d["materials"]["audios"].remove(m)
            QUITADOS.add(m.get("path", "").replace("\\", "/"))
    ultimo = main["segments"][-1]
    musica_sube(ultimo["target_timerange"]["start"] / 1e6 + MF["fin_voz_src"] - ultimo["source_timerange"]["start"] / 1e6,
                MF.get("sube", 1.6))

# ---------------------------------------------------------------- 6c) media moved on disk
RU = {k.replace("\\", "/"): v.replace("\\", "/") for k, v in (SPEC.get("rutas") or {}).items()}
for cat, m in M.values():
    if m.get("path", "").replace("\\", "/") in RU:
        m["path"] = RU[m["path"].replace("\\", "/")]
        if os.path.exists(m["path"]):  # a new download of the same song: its own length (an mp3 encoder pads a little)
            m["duration"] = us(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                                     "csv=p=0", m["path"]], capture_output=True, text=True).stdout))
        log.append(f"{cat}: '{m.get('name', '')}' ahora en {m['path']}")

for t in d["tracks"]:
    t["segments"].sort(key=lambda s: s["target_timerange"]["start"])
    for s, nxt in zip(t["segments"], t["segments"][1:]):  # frame rounding after a shift: no overlaps inside a track
        over = s["target_timerange"]["start"] + s["target_timerange"]["duration"] - nxt["target_timerange"]["start"]
        if 0 < over <= round(2e6 / FPS):
            s["target_timerange"]["duration"] -= over
            if s.get("source_timerange") and t["type"] != "text":
                s["source_timerange"]["duration"] = s["target_timerange"]["duration"]
        elif over > 0:
            log.append(f"ojo: pista {t['type']} se solapa {over / 1e6:.2f}s en {nxt['target_timerange']['start'] / 1e6:.2f}s")
    if t["type"] == "audio":  # a trimmed clip shortens the song over it: its source follows, or CapCut speeds it up
        for s in t["segments"]:
            if s.get("source_timerange") and abs((s.get("speed") or 1.0) - 1.0) < 1e-6:
                s["source_timerange"]["duration"] = s["target_timerange"]["duration"]

if SIM:
    os.makedirs(os.path.join(SIM, SPEC["nuevo"]), exist_ok=True)
    json.dump(d, open(os.path.join(SIM, SPEC["nuevo"], "draft_content.json"), "w", encoding="utf-8"), ensure_ascii=False,
              separators=(",", ":"))
    print(f"SIMULADO {SPEC['nuevo']}  ({d['duration'] / 1e6:.2f}s) en {os.path.join(SIM, SPEC['nuevo'])}")
    for line in log:
        print("  " + line)
    sys.exit(0)

# ---------------------------------------------------------------- write "<nuevo>": a copy of the user's project
NEW = os.path.join(D, SPEC["nuevo"])
if os.path.exists(NEW):
    sys.exit(f"ya existe {SPEC['nuevo']}")
shutil.copytree(SRC, NEW)
for junk in (".locked", "draft.extra"):  # draft.extra: CapCut's own cache of the old state, rebuilt on save
    for base in [NEW] + [os.path.join(NEW, "Timelines", x) for x in os.listdir(os.path.join(NEW, "Timelines"))]:
        p = os.path.join(base, junk)
        if os.path.isfile(p):
            os.remove(p)
NOW = int(time.time() * 1e6)
proj_p = os.path.join(NEW, "Timelines", "project.json")
proj = json.load(open(proj_p, encoding="utf-8"))
old_tl, new_tl = proj["main_timeline_id"], uid()
os.rename(os.path.join(NEW, "Timelines", old_tl), os.path.join(NEW, "Timelines", new_tl))
proj.update({"id": uid(), "main_timeline_id": new_tl, "create_time": NOW, "update_time": NOW})
proj["timelines"] = [dict(proj["timelines"][0], id=new_tl, create_time=NOW, update_time=NOW)]
for f in ("project.json", "project.json.bak"):
    json.dump(proj, open(os.path.join(NEW, "Timelines", f), "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
for f in ("timeline_layout.json", "draft_biz_config.json"):
    p = os.path.join(NEW, f)
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8", newline="").write(txt.replace(old_tl, new_tl))
d["id"] = new_tl
content = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
for base in (NEW, os.path.join(NEW, "Timelines", new_tl)):
    for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
        open(os.path.join(base, f), "w", encoding="utf-8", newline="").write(content)
fold = NEW.replace("\\", "/")
meta_p = os.path.join(NEW, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
draft_id = uid()
meta.update({"draft_fold_path": fold, "draft_id": draft_id, "draft_name": SPEC["nuevo"],
             "draft_timeline_materials_size_": len(content.encode("utf-8")), "tm_draft_create": NOW,
             "tm_draft_modified": NOW, "tm_duration": d["duration"]})
if MU:
    for grp in meta.get("draft_materials", []):
        if grp.get("type") == 0 and grp.get("value"):
            it = copy.deepcopy(next((v for v in grp["value"] if v.get("metetype") == "music"), grp["value"][0]))
            it.update({"id": str(uuid.uuid4()), "file_Path": MU["path"].replace("\\", "/"), "extra_info": os.path.basename(MU["path"]),
                       "duration": us(dur_song), "metetype": "music", "width": 0, "height": 0,
                       "roughcut_time_range": {"duration": us(dur_song), "start": 0}})
            grp["value"].append(it)
for grp in meta.get("draft_materials", []):  # the media panel follows the moved / removed files too
    if grp.get("value"):
        grp["value"] = [v for v in grp["value"] if v.get("file_Path", "").replace("\\", "/") not in QUITADOS]
    for v in grp.get("value") or []:
        if v.get("file_Path", "").replace("\\", "/") in RU:
            v["file_Path"] = RU[v["file_Path"].replace("\\", "/")]
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
root_p = os.path.join(D, "root_meta_info.json")
shutil.copy(root_p, os.path.join(D, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json"))
root = json.load(open(root_p, encoding="utf-8"))
entry = copy.deepcopy(next(e for e in root["all_draft_store"] if e["draft_name"] == SPEC["proyecto"]))
entry.update({"draft_cover": f"{fold}\\draft_cover.jpg", "draft_fold_path": fold, "draft_id": draft_id,
              "draft_json_file": f"{fold}\\draft_content.json", "draft_name": SPEC["nuevo"],
              "draft_timeline_materials_size": len(content.encode("utf-8")), "tm_draft_create": NOW,
              "tm_draft_modified": NOW, "tm_duration": d["duration"]})
root["all_draft_store"].insert(0, entry)
root["draft_ids"] = int(root["draft_ids"]) + 1
json.dump(root, open(root_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"OK {SPEC['nuevo']}  ({d['duration'] / 1e6:.2f}s)")
for line in log:
    print("  " + line)
