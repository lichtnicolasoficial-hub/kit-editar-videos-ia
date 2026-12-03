"""Phase B: write a new CapCut project from plan.json.

Usage: python build_draft.py <plan.json> <project name> [--fuera <carpeta>]
- --fuera (11-11-2026): builds the project folder inside <carpeta> instead of CapCut's list, without registering it,
  so it can be built while CapCut is open: for vista_previa_capcut.py on its draft_content.json, or to write it into
  the user's own project afterwards (copiar_proyecto.actualizar, from a small script written for that video).
- Auxiliary files come from an empty project CapCut itself created (SKELETON).
- Segment/material shapes are cloned from a finished reel of the same shoot (TEMPLATE), so every field
  CapCut expects is present. Existing projects are only read, never modified.
"""
import copy, json, os, re, shutil, subprocess, sys, time, uuid

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
TEMPLATE, SKELETON = "1004 (2)", "1011 (1)"
FFMPEG, FFPROBE = shutil.which("ffmpeg"), shutil.which("ffprobe")
# errors="replace": with CapCut closed, tasklist answers "INFORMACIÓN: ..." in the console code page (not UTF-8)
FUERA = sys.argv[sys.argv.index("--fuera") + 1] if "--fuera" in sys.argv else None
tasks = __import__("plataforma").tasklist_capcut( capture_output=True, text=True,
                       errors="replace").stdout
if "CapCut.exe" in tasks and not FUERA:
    sys.exit("CapCut esta abierto: cierralo antes de generar (CapCut reescribe su indice de proyectos al salir).")
plan = json.load(open(sys.argv[1], encoding="utf-8"))
NAME = sys.argv[2]
FPS = plan["fps"]
NOW_US = int(time.time() * 1e6)

# Source starts on the frame grid (11-11-2026, "1111"): CapCut rounds every source start UP to the next 1/30 s when
# it saves (10.14 -> 10.167, 45.17 -> 45.20), up to 33 ms later, which can eat the first consonant after a removed
# pause. Here a clip after a cut starts on the grid frame at or before its start (a hair more pause, never less
# voice), and a clip that continues the previous one (camera change, no time removed) starts exactly where that one
# ends, so the voice runs on without repeating or skipping. Voice and picture move together (same mic clock).
_prev = None
for c in plan["timeline"]:
    if "src4225_start" not in c or c.get("path"):
        _prev = None
        continue
    s0 = c["src4225_start"]
    if _prev is not None and c.get("contiguous") and float(_prev.get("velocidad", 1.0)) == 1.0:
        s1 = _prev["src4225_start"] + _prev["t_dur_us"] / 1e6
    else:
        s1 = int(s0 * FPS + 1e-6) / FPS
    c["src_start_s"] = round((c["src_start_s"] + s1 - s0) * FPS) / FPS  # camera B keeps its own offset, on the grid
    c["src4225_start"] = s1
    _prev = c


def uid():
    return str(uuid.uuid4()).upper()


def frames_us(t):
    return round(round(t * FPS) * 1e6 / FPS)


def probe_us(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return int(float(out) * 1e6)


def load(p):
    return json.load(open(p, encoding="utf-8"))


def dump(obj, p):
    with open(p, "w", encoding="utf-8", newline="") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


# ------------------------------------------------------------------ template pieces
tpl = load(os.path.join(DRAFTS, TEMPLATE, "draft_content.json"))
IDX = {m["id"]: (c, m) for c, l in tpl["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
T_VIDEO_SEG = tpl["tracks"][0]["segments"][0]
T_TEXT_TRACK = next(t for t in tpl["tracks"] if t["type"] == "text")
T_TEXT_SEG = T_TEXT_TRACK["segments"][0]
T_AUDIO_TRACKS = [t for t in tpl["tracks"] if t["type"] == "audio"]
T_MUSIC_SEG = next(s for t in T_AUDIO_TRACKS for s in t["segments"] if IDX[s["material_id"]][1].get("type") == "extract_music"
                   and "Solas" in IDX[s["material_id"]][1]["name"])
T_FADE = tpl["materials"]["audio_fades"][0]
T_KF = T_VIDEO_SEG["common_keyframes"][0]
TRACK_META = {t["type"]: {k: v for k, v in t.items() if k != "segments"} for t in reversed(tpl["tracks"])}

draft = load(os.path.join(DRAFTS, SKELETON, "draft_content.json"))
draft["id"] = uid()
draft["canvas_config"] = copy.deepcopy(tpl["canvas_config"])
draft["fps"] = float(FPS)
MAT = draft["materials"]
for k in tpl["materials"]:
    MAT.setdefault(k, [] if isinstance(tpl["materials"][k], list) else copy.deepcopy(tpl["materials"][k]))


def project_index(name):
    p = load(os.path.join(DRAFTS, name, "draft_content.json"))
    return p, {m["id"]: (c, m) for c, l in p["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}


# Format look borrowed from one of the user's own projects (testimonials: "1011", Testimonio Persona):
# canvas (3:4), base framing scale, and the colour grading (HSL + curves) of its video clips.
if plan.get("lienzo_de"):
    draft["canvas_config"] = copy.deepcopy(project_index(plan["lienzo_de"])[0]["canvas_config"])
BASE = plan.get("escala_base") or 1.0
COLOR_REFS = []
if plan.get("color_de"):
    _p, _i = project_index(plan["color_de"])
    _v = next(s for t in _p["tracks"] if t["type"] == "video" for s in t["segments"] if _i[s["material_id"]][1].get("type") == "video")
    COLOR_REFS = [_i[r] for r in _v["extra_material_refs"] if r in _i and _i[r][0] in ("hsl", "color_curves")]
# The user's colour grade on every video from 2026-10-13 on (estilo/color_usuario.json, made on Persona's reel), with
# brightness/contrast/highlights/shadows/saturation adapted to this footage (color_adaptativo.py). Plan "sin_color": true
# skips it; a plan that already has "color" keeps those values.
GRADE = None
if not plan.get("color_de") and not plan.get("sin_color"):
    import color_adaptativo
    GRADE = color_adaptativo.cargar()
    if GRADE:
        if not plan.get("color"):
            plan["color"] = color_adaptativo.valores_para(plan, GRADE)
        GRADE_MATS = color_adaptativo.materiales(GRADE, plan["color"])
        print("color:", {k: v for k, v in plan["color"].items() if k != "stats"})


def add_mat(cat, m):
    MAT.setdefault(cat, []).append(m)
    return m["id"]


def clone_refs(seg, drop=("loudnesses", "audio_fades")):
    refs = []
    for r in seg.get("extra_material_refs", []):
        cat, m = IDX[r]
        if cat in drop:
            continue
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        if cat == "material_animations":
            nm["animations"] = []
        refs.append(add_mat(cat, nm))
    return refs


def new_track(kind):
    t = copy.deepcopy(TRACK_META[kind])
    t["id"] = uid()
    t["segments"] = []
    draft_tracks.append(t)
    return t


draft_tracks = []
media = {}  # path -> meta id (lowercase uuid, as CapCut uses in draft_meta_info)


def media_id(path):
    if path not in media:
        media[path] = str(uuid.uuid4())
    return media[path]


# ------------------------------------------------------------------ video
CAM = {"A": plan["cam_A"], "B": plan["cam_B"]}
DUR_CACHE = {}


def dur_of(path):
    if path not in DUR_CACHE:
        DUR_CACHE[path] = probe_us(path)
    return DUR_CACHE[path]


v_track = new_track("video")
for c in plan["timeline"]:
    path = c.get("path") or CAM[c["cam"]]  # stories: every shot can come from a different clip
    vm = copy.deepcopy(IDX[T_VIDEO_SEG["material_id"]][1])
    vm.update({"id": uid(), "path": path.replace("\\", "/"), "material_name": os.path.basename(path),
               "duration": dur_of(path), "width": c.get("w", 2160), "height": c.get("h", 3840),
               "local_material_id": media_id(path)})
    add_mat("videos", vm)

    seg = copy.deepcopy(T_VIDEO_SEG)
    src_us = int(round(c["src_start_s"] * 1e6))
    dur = c["t_dur_us"]
    SP = float(c.get("velocidad", 1.0))  # 0.5 = slow motion (60 fps sources): half the source fills the shot
    seg.update({"id": uid(), "material_id": vm["id"], "volume": 0.0, "last_nonzero_volume": 1.0, "speed": SP,
                "source_timerange": {"start": src_us, "duration": int(round(dur * SP))},
                "target_timerange": {"start": c["t_start_us"], "duration": dur},
                "extra_material_refs": clone_refs(T_VIDEO_SEG, drop=("loudnesses", "audio_fades") +
                                                  (("effects", "hsl", "color_curves") if GRADE else ())),
                "track_render_index": 0})
    if plan.get("rotacion") and not c.get("path"):  # his own framing of the clip (1111: straightened by 4.7°)
        seg["clip"]["rotation"] = float(plan["rotacion"])
    for m in MAT.get("speeds", []):  # the segment's own speed material carries the same speed
        if m["id"] in seg["extra_material_refs"]:
            m["speed"] = SP
    for cat, m in (GRADE_MATS if GRADE else []) + COLOR_REFS:  # the user's grading, one copy per clip as CapCut keeps it
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        seg["extra_material_refs"].append(add_mat(cat, nm))
    z = c["zoom"]
    last = dur - round(1e6 / FPS)
    PUNCH, PUNCH_US = 0.12, 120_000  # emphasis: +12% in 0.12 s, then keep moving
    if z["kind"] == "static":
        pts = [(0, z["value"])]
        if "punch_at" in z:
            at = int(z["punch_at"] * 1e6)
            pts = [(0, z["value"]), (at, z["value"]), (min(at + PUNCH_US, last), z["value"] + PUNCH)]
    elif z["kind"] == "punch":
        pts = [(0, z["from"]), (max(1, min(last, int(z["secs"] * 1e6))), z["to"])]
    elif z["kind"] == "pts":  # 14-11-2026 VSL: free curve [[t_local_s, scale], ...] (smooth eased pushes, no 0.12 s punch)
        pts, seen = [], set()
        for t, v in z["pts"]:
            u = max(0, min(last, int(round(t * 1e6))))
            if u not in seen:
                seen.add(u); pts.append((u, v))
    else:  # slow linear zoom over the clip
        pts = [(0, z["from"]), (last, z["to"])]
        if "punch_at" in z:
            at = int(z["punch_at"] * 1e6)
            v_at = z["from"] + (z["to"] - z["from"]) * at / last
            pts = [(0, z["from"]), (at, v_at), (min(at + PUNCH_US, last - 1), v_at + PUNCH), (last, z["to"] + PUNCH)]
    kfs = []
    if len(pts) >= 2:
        kf = copy.deepcopy(T_KF)
        kf["id"] = uid()
        kf["keyframe_list"] = []
        for local, val in pts:
            p = copy.deepcopy(T_KF["keyframe_list"][0])
            p.update({"id": uid(), "time_offset": src_us + int(local * SP), "values": [round(val * BASE, 4)]})
            kf["keyframe_list"].append(p)
        kfs = [kf]
    if c.get("alpha"):  # fades to/from black: [(t_local_s, opacity 0-1), ...] (time_offset in source time, like the zoom)
        ka = copy.deepcopy(T_KF)
        ka.update({"id": uid(), "property_type": "KFTypeAlpha", "keyframe_list": []})
        for local_s, val in c["alpha"]:
            p = copy.deepcopy(T_KF["keyframe_list"][0])
            p.update({"id": uid(), "time_offset": src_us + int(round(local_s * 1e6 * SP)), "values": [round(val, 4)]})
            ka["keyframe_list"].append(p)
        kfs.append(ka)
    final = pts[-1][1] * BASE
    seg["common_keyframes"] = kfs
    seg["clip"]["scale"] = {"x": final, "y": final}
    # reframing on a person: offset in half-canvas units (x right, y up), as CapCut stores it
    seg["clip"]["transform"] = {"x": round(c.get("x", 0.0), 4), "y": round(c.get("y", 0.0), 4)}
    v_track["segments"].append(seg)

# ------------------------------------------------------------------ closing image (event poster), cloned with its
# entrance animation ("Desvanecimiento granulado de entrada") from the user's project that already ends with it
if plan.get("cierre"):
    ci = plan["cierre"]
    _p, _i = project_index(ci["de_proyecto"])
    pseg = next(s for t in _p["tracks"] if t["type"] == "video" for s in t["segments"] if _i[s["material_id"]][1].get("type") == "photo")
    pm = copy.deepcopy(_i[pseg["material_id"]][1])
    pm.update({"id": uid(), "path": ci["imagen"].replace("\\", "/"), "material_name": os.path.basename(ci["imagen"]),
               "local_material_id": media_id(ci["imagen"])})
    add_mat("videos", pm)
    seg = copy.deepcopy(pseg)
    refs = []
    for r in pseg.get("extra_material_refs", []):
        cat, m = _i[r]
        nm = copy.deepcopy(m)
        nm["id"] = uid()
        refs.append(add_mat(cat, nm))
    d_us = frames_us(ci["dur"])
    seg.update({"id": uid(), "material_id": pm["id"], "extra_material_refs": refs, "track_render_index": 0,
                "target_timerange": {"start": frames_us(ci["t"]), "duration": d_us},
                "source_timerange": {"start": 0, "duration": d_us}})
    if ci.get("escala"):
        seg["clip"]["scale"] = {"x": ci["escala"], "y": ci["escala"]}
    v_track["segments"].append(seg)

# ------------------------------------------------------------------ b-roll (overlay video track above the speaker, muted)
if plan.get("broll"):
    # one overlay track per "nivel" (default 1); "pos": [x, y] in half-canvas units (y up) -- e.g. the vertical
    # triptych: three landscape clips stacked, the middle one on the main track, the top/bottom ones as levels 1 and 2
    b_tracks, prev_ends = {}, {}
    for lv in sorted({b.get("nivel", 1) for b in plan["broll"]}):
        b_tracks[lv] = new_track("video")
        b_tracks[lv]["flag"] = 2  # overlay track, as in the user's projects with b-roll
        prev_ends[lv] = 0
    cw, ch = draft["canvas_config"]["width"], draft["canvas_config"]["height"]
    for b in sorted(plan["broll"], key=lambda x: x["t"]):
        lv = b.get("nivel", 1)
        b_track, prev_end = b_tracks[lv], prev_ends[lv]
        bi = draft_tracks.index(b_track)
        bdur = probe_us(b["path"])
        vm = copy.deepcopy(IDX[T_VIDEO_SEG["material_id"]][1])
        vm.update({"id": uid(), "path": b["path"].replace("\\", "/"), "material_name": os.path.basename(b["path"]),
                   "duration": bdur, "width": b["w"], "height": b["h"], "local_material_id": media_id(b["path"]),
                   "has_sound_separated": False})
        add_mat("videos", vm)
        fit = min(cw / b["w"], ch / b["h"])
        fill = max(cw / (b["w"] * fit), ch / (b["h"] * fit))
        seg = copy.deepcopy(T_VIDEO_SEG)
        # back-to-back inserts: start/end rounded on the same grid so one never overlaps the next by a microsecond
        t0 = max(frames_us(b["t"]), prev_end)
        d = frames_us(b["t"] + b["dur"]) - t0
        prev_end = prev_ends[lv] = t0 + d
        seg.update({"id": uid(), "material_id": vm["id"], "volume": 0.0, "last_nonzero_volume": 1.0,
                    "source_timerange": {"start": int(b["src"] * 1e6), "duration": d},
                    "target_timerange": {"start": t0, "duration": d},
                    "extra_material_refs": clone_refs(T_VIDEO_SEG), "common_keyframes": [],
                    "render_index": 1, "track_render_index": bi})
        if b.get("rot"):  # clips CapCut shows sideways (A001_06151850_C375: the user rotates it -90 and scales 1.80)
            seg["clip"]["rotation"] = b["rot"]
        sc = b.get("escala") or fill
        seg["clip"]["scale"] = {"x": round(sc, 4), "y": round(sc, 4)}
        px, py = b.get("pos", [0.0, 0.0])
        seg["clip"]["transform"] = {"x": round(px, 4), "y": round(py, 4)}
        b_track["segments"].append(seg)

# ------------------------------------------------------------------ logo flash (Marca + LOGO images), cloned with
# their size, position and track layout from the user's ad that already has it; only the timing changes.
if plan.get("logo"):
    lg = plan["logo"]
    _p, _i = project_index(lg["de_proyecto"])
    _logo = [(t, s) for t in _p["tracks"][1:] if t["type"] == "video" for s in t["segments"]
             if _i[s["material_id"]][1].get("type") == "photo"]
    _first = min(s["target_timerange"]["start"] for _, s in _logo)
    for t_src, pseg in [(t, s) for t, s in _logo if s["target_timerange"]["start"] == _first]:
        pm = copy.deepcopy(_i[pseg["material_id"]][1])
        if lg.get("carpeta"):  # the logo files moved since that ad was made: take them from the logos folder
            pm["path"] = os.path.join(lg["carpeta"], os.path.basename(pm["path"])).replace("\\", "/")
            pm["material_name"] = os.path.basename(pm["path"])
        pm.update({"id": uid(), "local_material_id": media_id(pm["path"].replace("/", "\\"))})
        add_mat("videos", pm)
        l_track = new_track("video")
        l_track["flag"] = t_src.get("flag", 2)
        seg = copy.deepcopy(pseg)
        refs = []
        for r in pseg.get("extra_material_refs", []):
            cat, m = _i[r]
            nm = copy.deepcopy(m)
            nm["id"] = uid()
            refs.append(add_mat(cat, nm))
        d_us = frames_us(lg["dur"])
        seg.update({"id": uid(), "material_id": pm["id"], "extra_material_refs": refs,
                    "track_render_index": len(draft_tracks) - 1,
                    "target_timerange": {"start": frames_us(lg["t"]), "duration": d_us},
                    "source_timerange": {"start": 0, "duration": d_us}})
        adj = (lg.get("ajustes") or {}).get(os.path.basename(pm["path"]))
        if adj:  # the user's own size/position for this image (pauta: bigger and a bit lower than ad 2)
            seg["clip"]["scale"] = {"x": adj["escala"], "y": adj["escala"]}
            seg["clip"]["transform"] = {"x": adj["pos"][0], "y": adj["pos"][1]}
        l_track["segments"].append(seg)

# ------------------------------------------------------------------ keyword images over the head ("imagen sobre el
# rostro" format): one small square picture at a time on its own overlay track, hard cuts, size/position from the plan
if plan.get("imagenes"):
    _p, _i = project_index(plan.get("imagenes_de_proyecto", "1011 (7)"))  # a plain photo segment to copy the shape from
    pseg = next(s for t in _p["tracks"][1:] if t["type"] == "video" for s in t["segments"]
                if _i[s["material_id"]][1].get("type") == "photo")
    # collage (Persona's videos 3-4): images of one idea stack on top of each other -> one track per stack level
    # ("nivel" 0, 1, 2...; "nivel" 9 = the wide image above the head). Higher tracks render on top.
    i_tracks = {}
    for lv in sorted({im.get("nivel", 0) for im in plan["imagenes"]}):  # creation order = stacking order
        i_tracks[lv] = new_track("video")
        i_tracks[lv]["flag"] = 2
    for im in sorted(plan["imagenes"], key=lambda x: x["t"]):
        i_track = i_tracks[im.get("nivel", 0)]
        pm = copy.deepcopy(_i[pseg["material_id"]][1])
        pm.update({"id": uid(), "path": im["path"].replace("\\", "/"), "material_name": os.path.basename(im["path"]),
                   "width": im.get("w", im["lado"]), "height": im.get("h", im["lado"]),
                   "local_material_id": media_id(im["path"])})
        add_mat("videos", pm)
        seg = copy.deepcopy(pseg)
        refs = []
        for r in pseg.get("extra_material_refs", []):
            cat, m = _i[r]
            nm = copy.deepcopy(m)
            nm["id"] = uid()
            if cat == "material_animations":  # 13-11-2026 logo de los anuncios: "anim_in": ["Aparición progresiva", 0.35]
                nm["animations"] = []
                if im.get("anim_in"):
                    _al = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "animaciones.json"))
                    an = copy.deepcopy(_al[im["anim_in"][0]])
                    an["duration"] = int(round(im["anim_in"][1] * 1e6))
                    nm["animations"] = [an]
            refs.append(add_mat(cat, nm))
        t0, t1 = frames_us(im["t"]), frames_us(im["t"] + im["dur"])  # same grid: each image ends where the next starts
        seg.update({"id": uid(), "material_id": pm["id"], "extra_material_refs": refs, "common_keyframes": [],
                    "track_render_index": draft_tracks.index(i_track),
                    "target_timerange": {"start": t0, "duration": t1 - t0},
                    "source_timerange": {"start": 0, "duration": t1 - t0}})
        seg["clip"]["scale"] = {"x": im["escala"], "y": im["escala"]}
        seg["clip"]["transform"] = {"x": im.get("x", 0.0), "y": im["y"]}
        # keyframes de la imagen: {"scale": [(t_s, valor), ...], "alpha": [...]} (t desde el inicio de la imagen)
        for prop, pts in (im.get("kfs") or {}).items():
            kf = copy.deepcopy(T_KF)
            kf.update({"id": uid(), "property_type": {"scale": "KFTypeScaleX", "alpha": "KFTypeAlpha"}[prop],
                       "keyframe_list": []})
            for t_s, val in pts:
                q = copy.deepcopy(T_KF["keyframe_list"][0])
                q.update({"id": uid(), "time_offset": min(int(round(t_s * 1e6)), t1 - t0 - 1), "values": [round(val, 5)]})
                kf["keyframe_list"].append(q)
            seg["common_keyframes"].append(kf)
        i_track["segments"].append(seg)

# ------------------------------------------------------------------ text
GROUP = f"es-MX_{NOW_US // 1000}"
T_TEXT_MAT = IDX[T_TEXT_SEG["material_id"]][1]


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# Subtitle shadow. The template carries one of the user's hardest shadows (63 % opacity, blur 0.45, distance 5);
# 2026-10-12 the user asked for a softer one: 40 % (their own lower range) with a bit more blur and less offset.
# CapCut keeps it twice: material fields (UI values) and content styles, where diffuse = smoothing / 18.
SHADOW = {"alpha": 0.40, "smoothing": 0.80, "distance": 4.0}
SHADOW.update(plan.get("sombra_subtitulos") or {})


def soften_shadow(m, styles):
    m.update({"shadow_alpha": SHADOW["alpha"], "shadow_smoothing": SHADOW["smoothing"], "shadow_distance": SHADOW["distance"]})
    for st in styles:
        for sh in st.get("shadows") or []:
            sh.update({"alpha": SHADOW["alpha"], "diffuse": SHADOW["smoothing"] / 18, "distance": SHADOW["distance"]})


# Persona's subtitle fonts (subtitulos_mixtos.py "runs"): CapCut cache effect id + file, size relative to the base size 10.
_FX = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Cache", "effect").replace("\\", "/")
RUN_FONTS = {
    "light": ("7483037248988990775", "74a69527a749d812702af1bff10b81ad/font.ttf", "Montserrat Light", 10, False),
    "bold": ("7415664293070343429", "166fa18cb4a14910b2f70db3d60274d6/Montserrat-Bold.otf", "Montserrat Bold", 10, False),
    "serif": ("7215802689521717761", "871f158f061e68ff6d2043f5b5300b69/Adobe CaslonPro-Semibold.otf", "Adobe Caslon Pro", 16, True),
    "bebas": ("7202157258367570434", "7034e576e7eef84cd3f62da9113880f4/BebasNeue-Regular.ttf", "Bebas Neue", 17, False),
}


def run_font(est):
    fid, f, title, size, italic = RUN_FONTS[est]
    return {"path": f"{_FX}/{fid}/{f}", "id": fid, "title": title}, size, italic


def text_material(text, words, hl=None, color=None, font=None, runs=None, hook=False, align=None):
    m = copy.deepcopy(T_TEXT_MAT)
    content = json.loads(m["content"])
    soften_shadow(m, content["styles"])
    style = content["styles"][0]
    if runs:  # several fonts/sizes in one text: one style range per run, contiguous over the whole text
        styles, used = [], []
        for k, r in enumerate(runs):
            f, size, italic = run_font(r["estilo"])
            if hook and r["estilo"] == "serif":
                size = 12  # the hook's serif words sit with the Bold lines, only a bit bigger
            elif r["estilo"] == "serif" and text[r["a"]:r["b"]].isupper():
                size = 12  # serif caps (HOY, TARDE) are big already
            st = copy.deepcopy(style)
            st.update({"range": [0 if k == 0 else r["a"], runs[k + 1]["a"] if k + 1 < len(runs) else len(text)],
                       "font": {"path": f["path"], "id": f["id"]}, "size": size, "italic": italic, "bold": False})
            if r.get("color"):   # 14-11-2026: palabra de color dentro de un texto con runs (CTA en violeta de los anuncios)
                st["useLetterColor"] = True
                st["fill"] = {"content": {"render_type": "solid", "solid": {"color": hex_rgb(r["color"])}}}
            styles.append(st)
            if f not in used:
                used.append(f)
        content["styles"] = styles
        f0 = used[0]
        m.update({"font_path": f0["path"], "font_resource_id": f0["id"], "font_title": f0["title"],
                  "fonts": [{"id": uid(), "resource_id": f["id"], "third_resource_id": "", "category_id": "",
                             "category_name": "", "source_platform": 1, "path": f["path"], "effect_id": f["id"],
                             "title": f["title"], "team_id": "", "file_uri": "", "request_id": ""} for f in used]})
    elif hl and color:  # CapCut colours a word by splitting the text into style ranges
        styles = []
        for a, b, rgb in ((0, hl[0], None), (hl[0], hl[1], hex_rgb(color)), (hl[1], len(text), None)):
            if b > a:
                st = copy.deepcopy(style)
                st["range"] = [a, b]
                st["useLetterColor"] = True
                if rgb:
                    st["fill"] = {"content": {"render_type": "solid", "solid": {"color": rgb}}}
                styles.append(st)
        content["styles"] = styles
    else:
        style["range"] = [0, len(text)]
        content["styles"] = [style]
    content["text"] = text
    base = json.loads(m.get("base_content") or "{}")
    if base.get("styles"):
        base["styles"] = copy.deepcopy(content["styles"]) if runs else [dict(base["styles"][0], range=[0, len(text)])]
        soften_shadow({}, base["styles"])
    base["text"] = text
    t0 = words[0][1]
    st, en, tx = [], [], []
    for i, (w, a, b) in enumerate(words):
        if i:
            st.append(en[-1]); en.append(en[-1]); tx.append(" ")
        st.append(int((a - t0) * 1000)); en.append(int((b - t0) * 1000)); tx.append(w)
    if font:  # another CapCut font from its cache (trailers: the condensed heavy caps font of the user's trailers)
        for s in content["styles"] + (base.get("styles") or []):
            s["font"] = {"path": font["path"], "id": font["id"]}
        m.update({"font_path": font["path"], "font_resource_id": font["id"], "font_title": font.get("title", ""),
                  "fonts": [{"id": uid(), "resource_id": font["id"], "third_resource_id": "", "category_id": "",
                             "category_name": "", "source_platform": 1, "path": font["path"], "effect_id": font["id"],
                             "title": font.get("title", ""), "team_id": "", "file_uri": "", "request_id": ""}]})
        if not font["id"]:  # 15-11-2026: la fuente "Sistema" de CapCut (SystemFont/en.ttf = Metropolis Medium) no tiene id
            m.update({"fonts": [], "font_title": "none", "font_source_platform": 0})
    m.update({"id": uid(), "content": json.dumps(content, ensure_ascii=False, separators=(",", ":")),
              "base_content": json.dumps(base, ensure_ascii=False, separators=(",", ":")),
              "recognize_text": text, "recognize_task_id": "", "group_id": GROUP,
              "words": {"start_time": st, "end_time": en, "text": tx}, "current_words": {}})
    if align is not None:  # 15-11-2026 formato 19: 0 = izquierda, 1 = centro, 2 = derecha (la caja se ubica por su centro)
        m["alignment"] = align
    return add_mat("texts", m)


ANIM_LIB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "animaciones.json")
ANIM_LIB = load(ANIM_LIB_PATH) if os.path.exists(ANIM_LIB_PATH) else {}


KF_PROP = {"pos_x": "KFTypePositionX", "pos_y": "KFTypePositionY", "scale": "KFTypeScaleX", "alpha": "KFTypeAlpha",
           "rot": "KFTypeRotation"}


def keyframes(kfs):
    """{"pos_y": [(t_local_s, value), ...], ...} -> CapCut common_keyframes (text: time is from the segment start).
    Speed curves are written as one keyframe per frame along the eased path (same look as CapCut's curve presets)."""
    out = []
    for prop, pts in kfs.items():
        kf = copy.deepcopy(T_KF)
        kf.update({"id": uid(), "property_type": KF_PROP[prop], "keyframe_list": []})
        seen = set()
        for t, v in sorted(pts, key=lambda q: q[0]):
            if int(round(t * 1e6)) in seen:  # one keyframe per instant
                continue
            seen.add(int(round(t * 1e6)))
            p = copy.deepcopy(T_KF["keyframe_list"][0])
            p.update({"id": uid(), "time_offset": int(round(t * 1e6)), "values": [round(v, 5)]})
            kf["keyframe_list"].append(p)
        out.append(kf)
    return out


def text_segment(track, ti, text, words, start, end, scale, y, n, hl=None, anims=(), anim_dur=None, kfs=None, x=0.0,
                 font=None, runs=None, hook=False, align=None):
    seg = copy.deepcopy(T_TEXT_SEG)
    refs = clone_refs(T_TEXT_SEG)
    names = [a for a in anims if a and a in ANIM_LIB]
    if names:  # CapCut animation definitions are copied verbatim (they point at effect files already in the cache)
        anim_mat = next(m for m in MAT["material_animations"] if m["id"] in refs)
        anim_mat["animations"] = [copy.deepcopy(ANIM_LIB[a]) for a in names]
        if anim_dur:  # e.g. subtitle entrance shortened to ~6 frames
            for a in anim_mat["animations"]:
                a["duration"] = min(anim_dur, max(frames_us(end) - frames_us(start) - 1, 1))
    seg.update({"id": uid(), "material_id": text_material(text, words, hl, plan.get("color_resaltado"), font, runs, hook, align),
                "target_timerange": {"start": frames_us(start), "duration": max(frames_us(end) - frames_us(start), round(1e6 / FPS))},
                "extra_material_refs": refs, "render_index": 14000 + n, "track_render_index": ti})
    seg["clip"]["scale"] = {"x": scale, "y": scale}
    seg["clip"]["transform"] = {"x": x, "y": y}
    if kfs:
        seg["common_keyframes"] = keyframes(kfs)
    track["segments"].append(seg)


SUB_SCALE, KEY_SCALE, EMPH_MULT = 1.45, 2.4, 1.3
SUB_Y = SUB_X = 0.0
if plan.get("estilo_subs"):  # testimonials: the user's auto-caption size/position (1.207, slightly above centre)
    SUB_SCALE = plan["estilo_subs"].get("escala", SUB_SCALE)
    SUB_Y = plan["estilo_subs"].get("y", SUB_Y)
    # "x" (15-11-2026, "Raices 5988"): centred under the face when the face is off-centre (he moved them to x 0.2277)
    SUB_X = plan["estilo_subs"].get("x", SUB_X)
# Subtitle entrance (estilo_subs "entrada": {"nombre": "Entrada deslizante", "dur": 0.2}): Mooxion's "Apple style",
# each line rises a little and fades in over ~6 frames; chosen by the user 2026-10-12. Big keywords keep their own.
SUB_IN = (plan.get("estilo_subs") or {}).get("entrada") or {}
t_main = new_track("text")
ti_main = len(draft_tracks) - 1
for n, ch in enumerate(plan["subtitles"]):
    scale = ch.get("escala") or (KEY_SCALE if ch.get("big") else SUB_SCALE * (EMPH_MULT if ch.get("enf") else 1.0))
    use_in = SUB_IN and not ch.get("big") and not ch.get("anim_in")
    text_segment(t_main, ti_main, ch["text"], ch["words"], ch["start"], ch["end"], scale, ch.get("y", SUB_Y), n,  # "y" propio: palabras clave más grandes (anuncios 12-11-2026)
                 hl=ch.get("hl"),
                 anims=(SUB_IN["nombre"] if use_in else ch.get("anim_in"),),
                 anim_dur=round(SUB_IN.get("dur", 0.2) * 1e6) if use_in else None,
                 runs=ch.get("runs"), hook=ch.get("gancho", False), x=ch.get("x", SUB_X))
if plan.get("titulo"):
    tt = plan["titulo"]
    tr = new_track("text")
    text_segment(tr, len(draft_tracks) - 1, tt["text"], [(tt["text"], tt["start"], tt["end"])], tt["start"], tt["end"],
                 tt["scale"], tt["y"], 900, hl=tt.get("hl"), anims=(tt.get("anim_in"), tt.get("anim_out")))
# motion-graphics texts (plan "textos_animados": [{text, start, end, scale, x, y, kfs, anim?, anim_dur?}]),
# packed on as few tracks as possible (a track never holds two texts at once)
anim_tracks = []
for k, tx in enumerate(plan.get("textos_animados") or []):
    tr = next((t for t in anim_tracks if all(frames_us(tx["start"]) >= sg["target_timerange"]["start"] + sg["target_timerange"]["duration"]
                                             for sg in t["segments"])), None)
    if tr is None:
        tr = new_track("text"); anim_tracks.append(tr)
    text_segment(tr, draft_tracks.index(tr), tx["text"], [(tx["text"], tx["start"], tx["end"])], tx["start"], tx["end"],
                 tx.get("scale", 1.2), tx.get("y", 0.0), 2000 + k, anims=tuple(tx.get("anims") or (tx.get("anim"),)),
                 anim_dur=round(tx["anim_dur"] * 1e6) if tx.get("anim_dur") else None, kfs=tx.get("kfs"), x=tx.get("x", 0.0),
                 font=tx.get("fuente"), runs=tx.get("runs"), align=tx.get("alineacion"))
for k, e in enumerate(plan["emphasis"]):
    tr = new_track("text")
    text_segment(tr, len(draft_tracks) - 1, e["text"], [(e["text"], e["start"], e["end"])], e["start"], e["end"],
                 e["scale"], e["y"], 500 + k)

# ------------------------------------------------------------------ audio
T_MUSIC_MAT = IDX[T_MUSIC_SEG["material_id"]][1]


def audio_material(path, name, dur_us, base=None):
    m = copy.deepcopy(base or T_MUSIC_MAT)
    m.update({"id": uid(), "path": path.replace("\\", "/"), "name": name, "duration": dur_us})
    if m.get("type") != "sound":  # CapCut-library sounds stay as they are and are not local imports
        m["type"], m["category_name"] = "extract_music", "local"
        media_id(path)
    return add_mat("audios", m)


def audio_segment(track, mat_id, t_start, dur, src_start, volume, tseg=None, fade_out=0, fade_in=0, kf=None):
    tseg = tseg or T_MUSIC_SEG
    seg = copy.deepcopy(tseg)
    refs = clone_refs(tseg)
    if fade_out or fade_in:
        f = copy.deepcopy(T_FADE)
        f.update({"id": uid(), "fade_in_duration": int(fade_in), "fade_out_duration": int(fade_out)})
        refs.append(add_mat("audio_fades", f))
    seg.update({"id": uid(), "material_id": mat_id, "volume": volume, "last_nonzero_volume": 1.0,
                "source_timerange": {"start": int(src_start), "duration": int(dur)},
                "target_timerange": {"start": int(t_start), "duration": int(dur)},
                "extra_material_refs": refs, "track_render_index": draft_tracks.index(track)})
    if kf:  # [[video second, linear volume]]: volume keyframes instead of a split song (user rule 26-10, volumen_kf.py);
        # time_offset in SOURCE time, like the video zooms (26-10: offsets from the segment start fell before the song's
        # in-point and did nothing; his own keyframes in CapCut came out at song seconds)
        seg["common_keyframes"] = [{"id": uid(), "material_id": "", "property_type": "KFTypeVolume", "keyframe_list": [
            {"id": uid(), "curveType": "Line", "time_offset": int(src_start) + max(0, min(int(dur), round(t * 1e6) - int(t_start))),
             "left_control": {"x": 0.0, "y": 0.0}, "right_control": {"x": 0.0, "y": 0.0}, "values": [round(v, 4)],
             "string_value": "", "graphID": ""} for t, v in kf]}]
        seg["volume"] = 1.0
    track["segments"].append(seg)


# voice (processed copy of the mic, same clock as IMG_4225)
voice = plan.get("voice")  # trailers have no voice
if voice:
    v_dur = probe_us(voice["path"])
    a_voice = new_track("audio")
    v_durs = {voice["path"]: v_dur}
    for c in plan["timeline"]:
        vp = c.get("voz") or voice["path"]  # a video recorded in two clips (unir_planes.py): each clip has its own voice
        if vp not in v_durs:
            v_durs[vp] = probe_us(vp)
        mid = audio_material(vp, os.path.basename(vp), v_durs[vp])
        audio_segment(a_voice, mid, c["t_start_us"], c["t_dur_us"], round(c["src4225_start"] * 1e6),
                      c.get("voice_vol", voice["volume"]),
                      # 12-11: empalme en medio de una frase (quitar la fecha de los anuncios): fundido corto de la voz
                      fade_in=c.get("voz_fade_in_us", 0), fade_out=c.get("voz_fade_out_us", 0))

# music, stepped volume like the user's edits; back-timed songs only need a short fade (they end on their own)
segs = plan.get("music_segments") or []
a_music = [new_track("audio")] if segs else []  # overlapping parts (crossfades, ducked overlaps) open extra tracks below
# a segment may name its own song ("archivo": several songs in one video) and its own fades ("fade_in_s"/"fade_out_s");
# "fijo": true keeps the last segment's own end instead of stretching it to the end of the video
for k, s in enumerate(segs):
    song = s.get("archivo") or plan["music"]
    last = k == len(segs) - 1 and not s.get("fijo")
    t0, t1 = frames_us(s["t_start"]), (plan["total_us"] if last else frames_us(s["t_end"]))
    xi, xo = round(s.get("xf_in", 0) * 1e6), round(s.get("xf_out", 0) * 1e6)  # crossfade centred on the jump
    t0, t1 = t0 - xi // 2, min(plan["total_us"], t1 + xo // 2)
    mid = audio_material(song, os.path.basename(song), probe_us(song))
    fo = round(s["fade_out_s"] * 1e6) if "fade_out_s" in s else (plan.get("music_fade_out_us", 2_000_000) if last else xo)
    fi = round(s["fade_in_s"] * 1e6) if "fade_in_s" in s else xi
    track = next((t for t in a_music if all(t0 >= sg["target_timerange"]["start"] + sg["target_timerange"]["duration"]
                                            or t1 <= sg["target_timerange"]["start"] for sg in t["segments"])), None)
    if track is None:  # CapCut does not allow two segments to overlap on one track
        track = new_track("audio"); a_music.append(track)
    audio_segment(track, mid, t0, t1 - t0, round(s["src_start"] * 1e6) - xi // 2, s["volume"], fade_out=fo, fade_in=fi,
                  kf=s.get("volumen_kf"))

# SFX: each ends exactly where its phrase lands
sfx_tracks = []
T_LOCAL_SFX = next(m for m in tpl["materials"]["audios"] if m.get("name") == "Reverse Cymbal Sound Effect.mp3")
CAT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "catalogo_capcut.json")
CAPCUT_SOUNDS = load(CAT_PATH).get("sonidos_capcut", {}) if os.path.exists(CAT_PATH) else {}
for s in sorted(plan["sfx"], key=lambda s: s["land"]):
    tmat = next((m for m in tpl["materials"]["audios"] if m.get("name") == s["name"]), None)
    if tmat is None and s["name"] in CAPCUT_SOUNDS:  # CapCut-library sound used in another project: keep its library identity
        ex = load(os.path.join(DRAFTS, CAPCUT_SOUNDS[s["name"]]["proyecto_ejemplo"], "draft_content.json"))
        tmat = next((m for m in ex["materials"]["audios"] if m.get("name") == s["name"]), None)
    if tmat is None:  # a local file the template never used: shape it like the local cymbal
        tmat = dict(copy.deepcopy(T_LOCAL_SFX), name=s["name"], path=s["path"].replace("\\", "/"), duration=int(s["dur"] * 1e6))
    elif not os.path.exists(tmat["path"]) and os.path.exists(s["path"]):
        # the template remembers where the file was when it was made (Desktop\Nueva carpeta, gone by 11-11-2026):
        # keep its shape but point to where the SFX library has it now
        tmat = dict(copy.deepcopy(tmat), path=s["path"].replace("\\", "/"))
    tname = tmat["name"] if any(IDX[sg["material_id"]][1]["name"] == tmat["name"] for t in T_AUDIO_TRACKS for sg in t["segments"]) \
        else T_LOCAL_SFX["name"]
    tseg = next(sg for t in T_AUDIO_TRACKS for sg in t["segments"] if IDX[sg["material_id"]][1]["name"] == tname)
    full = tmat["duration"]
    land = frames_us(s["land"])
    if s.get("modo") == "inicio":  # long drone: starts on the phrase and plays out
        start, src, dur = land, 0, full
    else:  # peak on the phrase, tail trimmed 0.35 s after the peak (how the user cuts risers)
        peak = int(s.get("pico", full / 1e6) * 1e6)
        start, src, dur = land - peak, 0, min(full, peak + 350_000)
        if start < 0:
            src, start = -start, 0
            dur -= src
    dur = min(dur, plan["total_us"] - start)
    if dur <= 0:
        continue
    track = next((t for t in sfx_tracks if all(start >= sg["target_timerange"]["start"] + sg["target_timerange"]["duration"]
                                                or start + dur <= sg["target_timerange"]["start"] for sg in t["segments"])), None)
    if track is None:
        track = new_track("audio"); sfx_tracks.append(track)
    mid = audio_material(tmat["path"], tmat["name"], full, base=tmat)
    audio_segment(track, mid, start, dur, src, s["volume"], tseg=tseg)

for t in draft_tracks:  # CapCut expects every track's segments in time order
    t["segments"].sort(key=lambda sg: sg["target_timerange"]["start"])
draft["tracks"] = draft_tracks
draft["duration"] = plan["total_us"]
draft["keyframes"] = {k: [] for k in tpl["keyframes"]}
for k in ("extra_info", "cover", "retouch_cover"):
    draft[k] = None

# ------------------------------------------------------------------ write project folder
folder = os.path.join(FUERA or DRAFTS, NAME)
n = 1
while os.path.exists(folder):
    n += 1
    folder = os.path.join(FUERA or DRAFTS, f"{NAME} ({n})")  # 16-11: con --fuera, nunca en la carpeta de CapCut
name = os.path.basename(folder)
shutil.copytree(os.path.join(DRAFTS, SKELETON), folder)
for junk in (".locked",):
    p = os.path.join(folder, junk)
    if os.path.exists(p):
        os.remove(p)

proj = load(os.path.join(folder, "Timelines", "project.json"))
old_tl = proj["main_timeline_id"]
new_tl, new_proj = uid(), uid()
os.rename(os.path.join(folder, "Timelines", old_tl), os.path.join(folder, "Timelines", new_tl))
proj.update({"id": new_proj, "main_timeline_id": new_tl, "create_time": NOW_US, "update_time": NOW_US})
proj["timelines"] = [dict(proj["timelines"][0], id=new_tl, create_time=NOW_US, update_time=NOW_US)]
for f in ("project.json", "project.json.bak"):
    dump(proj, os.path.join(folder, "Timelines", f))
draft["id"] = new_tl  # CapCut locates the timeline by draft_content.id == main_timeline_id
for f in ("timeline_layout.json", "draft_biz_config.json"):
    p = os.path.join(folder, f)
    txt = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="").write(txt.replace(old_tl, new_tl))

content = json.dumps(draft, ensure_ascii=False, separators=(",", ":"))
for d in (folder, os.path.join(folder, "Timelines", new_tl)):
    for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
        open(os.path.join(d, f), "w", encoding="utf-8", newline="").write(content)

# cover: a frame of the first shot, filling the canvas (vertical or horizontal) without stretching
first = plan["timeline"][0]
cover = os.path.join(folder, "draft_cover.jpg")
CVW, CVH = draft["canvas_config"]["width"], draft["canvas_config"]["height"]
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{first['src_start_s'] + 0.8:.2f}", "-i", first.get("path") or CAM[first["cam"]],
                "-frames:v", "1", "-vf", f"scale={CVW}:{CVH}:force_original_aspect_ratio=increase,crop={CVW}:{CVH}",
                "-q:v", "3", cover], check=True)
shutil.copy(cover, os.path.join(folder, "Timelines", new_tl, "draft_cover.jpg"))

# meta
meta = load(os.path.join(folder, "draft_meta_info.json"))
draft_id = uid()
fold = folder.replace("\\", "/")
items = []
for path, mid in media.items():
    is_video = path.lower().endswith((".mov", ".mp4"))
    is_image = path.lower().endswith((".png", ".jpg", ".jpeg"))  # the closing poster: an image has no duration
    dur = 5_000_000 if is_image else probe_us(path)
    w_, h_ = (2160, 3840) if is_video else (0, 0)
    known = next(((c["w"], c["h"]) for c in plan["timeline"] if c.get("path") == path and c.get("w")), None)
    if is_video and known:
        w_, h_ = known
    if is_image:
        wh = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                            capture_output=True, text=True).stdout.strip().split(",")
        w_, h_ = int(wh[0]), int(wh[1])
    items.append({"ai_group_type": "", "create_time": int(os.path.getmtime(path)), "duration": dur, "enter_from": 0,
                  "extra_info": os.path.basename(path), "file_Path": path.replace("\\", "/"),
                  "height": h_, "id": mid, "import_time": NOW_US // 1_000_000,
                  "import_time_ms": NOW_US, "item_source": 1, "material_color_tag": "", "md5": "",
                  "metetype": "video" if is_video else ("photo" if is_image else "music"),
                  "roughcut_time_range": {"duration": dur, "start": 0}, "sub_time_range": {"duration": -1, "start": -1},
                  "type": 0, "width": w_})
for grp in meta["draft_materials"]:
    if grp["type"] == 0:
        grp["value"] = items
meta.update({"draft_fold_path": fold, "draft_id": draft_id, "draft_name": name,
             "draft_timeline_materials_size_": len(content.encode("utf-8")),
             "tm_draft_create": NOW_US, "tm_draft_modified": NOW_US, "tm_duration": plan["total_us"]})
dump(meta, os.path.join(folder, "draft_meta_info.json"))
open(os.path.join(folder, "draft_settings"), "w", encoding="utf-8", newline="").write(
    f"[General]\ndraft_create_time={NOW_US // 1_000_000}\ndraft_last_edit_time={NOW_US // 1_000_000}\n"
    f"real_edit_seconds=0\nreal_edit_keys=0\ncloud_last_modify_platform=windows\n")

if FUERA:  # built outside CapCut's list: nothing is registered
    print(f"OK armado fuera de CapCut (sin registrar): {folder}")
    print("pistas:", [(t["type"], len(t["segments"])) for t in draft_tracks])
    sys.exit(0)

# register in CapCut's project list (backup first)
root_p = os.path.join(DRAFTS, "root_meta_info.json")
backup = os.path.join(DRAFTS, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
shutil.copy(root_p, backup)
root = load(root_p)
entry = copy.deepcopy(next(e for e in root["all_draft_store"] if e["draft_name"] == SKELETON))
entry.update({"draft_cover": f"{fold}\\draft_cover.jpg", "draft_fold_path": fold, "draft_id": draft_id,
              "draft_json_file": f"{fold}\\draft_content.json", "draft_name": name,
              "draft_timeline_materials_size": len(content.encode("utf-8")),
              "tm_draft_create": NOW_US, "tm_draft_modified": NOW_US, "tm_duration": plan["total_us"]})
root["all_draft_store"].insert(0, entry)
root["draft_ids"] = int(root["draft_ids"]) + 1
dump(root, root_p)

print(f"OK proyecto: {name}")
print(f"carpeta: {folder}")
print(f"backup indice: {backup}")
print("pistas:", [(t["type"], len(t["segments"])) for t in draft_tracks])
print(f"duracion: {plan['total_us']/1e6:.2f}s | materiales: videos={len(MAT['videos'])} audios={len(MAT['audios'])} textos={len(MAT['texts'])}")
