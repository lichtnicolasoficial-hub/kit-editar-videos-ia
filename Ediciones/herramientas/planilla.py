"""Review sheet ("planilla") of a generated project: a light preview video of the cut (voice, music, SFX, zooms,
subtitles burned in), one thumbnail per clip and the data of every clip, for the review page in Ediciones/revision.

Usage: python planilla.py <workdir> "<project name>"
Writes Ediciones/revision/proyectos/<slug>/{preview.mp4, miniaturas.jpg, datos.json} and adds the project to
Ediciones/revision/proyectos/index.json. Doubtful decisions to flag go in <workdir>/dudas.json:
[{"buscar": "cobras", "nota": "..."}] (time of the first subtitle containing the word) or {"t": 12.3, "nota": ...}.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time, unicodedata, wave
import numpy as np

W, NAME = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "revision", "proyectos")
FF = shutil.which("ffmpeg")
FONT = os.path.join(HERE, "..", "estilo", "fuentes", "Montserrat-Bold.otf")
SR, FPS, PW, PH = 48000, 30, 360, 640  # preview: 360x640, light enough to stream in the page


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


SLUG = slugify(NAME)
OUT = os.path.join(ROOT, SLUG)
os.makedirs(OUT, exist_ok=True)
plan = json.load(open(os.path.join(W, "plan.json"), encoding="utf-8"))
cfg = json.load(open(os.path.join(W, "config.json"), encoding="utf-8"))
TL, TOTAL = plan["timeline"], plan["total_us"] / 1e6
CAMS = {"A": plan["cam_A"], "B": plan["cam_B"]}
SINGLE = not cfg.get("camara_b")
tmp = tempfile.mkdtemp(prefix="planilla_", dir=os.path.join(HERE, "..", "revision"))

# Canvas: 9:16 reels, or the format borrowed from one of the user's projects (testimonials: 3:4 from "1011").
DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
CW, CH = 1080, 1920
if plan.get("lienzo_de"):
    _cc = json.load(open(os.path.join(DRAFTS, plan["lienzo_de"], "draft_content.json"), encoding="utf-8"))["canvas_config"]
    CW, CH = _cc["width"], _cc["height"]
BASE = plan.get("escala_base") or 1.0
PH = int(round(PW * CH / CW / 2) * 2)
_fit = min(PW / 9, PH / 16)  # the vertical source as CapCut places it at scale 1 (fitted inside the canvas)
FIT_W, FIT_H = 9 * _fit, 16 * _fit
TW, TH = 108, int(round(108 * CH / CW / 2) * 2)  # thumbnail


def even(x):
    return int(round(x / 2) * 2)


def frame_filter(z, ow, oh, k=2.0):
    """Scale the source like CapCut (fit, x base, x z), keep the canvas-sized centre: supersampled by k."""
    sw, sh = even(FIT_W * BASE * z * k * ow / PW), even(FIT_H * BASE * z * k * ow / PW)
    W2, H2 = even(ow * k), even(oh * k)
    return (f"scale={sw}:{sh},crop='min(iw,{W2})':'min(ih,{H2})',pad={W2}:{H2}:(ow-iw)/2:(oh-ih)/2")


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def zoom_points(c):
    """Same scale keyframes build_draft.py writes (seconds within the clip, scale)."""
    z, dur = c["zoom"], c["t_dur_us"] / 1e6
    last = dur - 1 / FPS
    if z["kind"] == "static":
        pts = [(0, z["value"])]
        if "punch_at" in z:
            at = z["punch_at"]
            pts = [(0, z["value"]), (at, z["value"]), (min(at + 0.12, last), z["value"] + 0.12)]
    elif z["kind"] == "punch":
        pts = [(0, z["from"]), (max(0.01, min(last, z["secs"])), z["to"])]
    else:
        pts = [(0, z["from"]), (last, z["to"])]
        if "punch_at" in z:
            at = z["punch_at"]
            v = z["from"] + (z["to"] - z["from"]) * at / last
            pts = [(0, z["from"]), (at, v), (min(at + 0.12, last - 0.01), v + 0.12), (last, z["to"] + 0.12)]
    return pts


def zoom_expr(pts):
    T = f"(on/{FPS})"
    expr = f"{pts[-1][1]:.4f}"
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        seg = f"{v0:.4f}+({v1 - v0:.4f})*({T}-{t0:.4f})/{max(t1 - t0, 1e-3):.4f}"
        expr = f"if(lt({T},{t1:.4f}),{seg},{expr})"
    return expr


def zoom_label(c):
    z = c["zoom"]
    base = {"static": f"fijo x{z.get('value', 1):.2f}", "punch": f"golpe {z.get('from')}→{z.get('to')}",
            "kf": f"{'acerca' if z.get('to', 1) > z.get('from', 1) else 'aleja'} {z.get('from')}→{z.get('to')}"}[z["kind"]]
    return base + (" + énfasis" if "punch_at" in z else "")


# ------------------------------------------------------------------ video: one segment per clip, then concat
segs = []
for k, c in enumerate(TL):
    n = max(1, round(c["t_dur_us"] / 1e6 * FPS))
    out = os.path.join(tmp, f"v{k:03d}.mp4")
    vf = (f"fps={FPS},{frame_filter(1.0, PW, PH)},zoompan=z='{zoom_expr(zoom_points(c))}':x='iw*(0.5-({c.get("x", 0.0)})/(2*zoom))-iw/zoom/2':y='ih*(0.5+({c.get("y", 0.0)})/(2*zoom))-ih/zoom/2'"
          f":d=1:s={PW}x{PH}:fps={FPS},format=yuv420p")
    run([FF, "-v", "error", "-y", "-ss", f"{c['src_start_s']:.3f}", "-i", c.get("path") or CAMS[c["cam"]], "-vf", vf, "-frames:v", str(n),
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-video_track_timescale", "15360", out])
    segs.append(out)
if plan.get("cierre"):  # closing poster with a fade-in, like its "Desvanecimiento granulado de entrada"
    ci = plan["cierre"]
    out = os.path.join(tmp, "v_cierre.mp4")
    run([FF, "-v", "error", "-y", "-loop", "1", "-i", ci["imagen"], "-vf",
         f"scale={PW}:{PH}:force_original_aspect_ratio=increase,crop={PW}:{PH},fps={FPS},fade=in:0:{FPS // 2},format=yuv420p",
         "-frames:v", str(round(ci["dur"] * FPS)), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-video_track_timescale", "15360", out])
    segs.append(out)
with open(os.path.join(tmp, "lista.txt"), "w", encoding="utf-8") as f:
    f.writelines(f"file '{os.path.basename(s)}'\n" for s in segs)
run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "lista.txt", "-c", "copy", "video.mp4"], cwd=tmp)

# ------------------------------------------------------------------ thumbnails: middle frame of every clip, one strip
thumbs = []
for k, c in enumerate(TL):
    t = c["src_start_s"] + c["t_dur_us"] / 2e6
    z = zoom_points(c)[0][1]
    out = os.path.join(tmp, f"t{k:03d}.jpg")
    run([FF, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", c.get("path") or CAMS[c["cam"]], "-frames:v", "1",
         "-vf", f"{frame_filter(z, TW, TH)},scale={TW}:{TH}", "-q:v", "4", out])
    thumbs.append(out)
cmd = [FF, "-v", "error", "-y"]
for t in thumbs:
    cmd += ["-i", t]
cmd += ["-filter_complex", "".join(f"[{i}:v]" for i in range(len(thumbs))) + f"hstack=inputs={len(thumbs)}" if len(thumbs) > 1 else "null",
        "-q:v", "5", os.path.join(OUT, "miniaturas.jpg")]
run(cmd)


# ------------------------------------------------------------------ audio: voice + music + SFX, as CapCut mixes them
def decode(path):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


N = int(round(TOTAL * SR))
mix = np.zeros(N, np.float32)


def place(buf, at_s, src, vol, fade_out_s=0.0):
    a = int(round(at_s * SR))
    if a >= N or len(src) == 0:
        return
    src = src[: N - a].astype(np.float32) * vol
    if fade_out_s > 0:
        nf = min(len(src), int(fade_out_s * SR))
        src[-nf:] *= np.linspace(1, 0, nf, dtype=np.float32)
    buf[a: a + len(src)] += src


voice = decode(plan["voice"]["path"])
for c in TL:
    s0 = int(round(c["src4225_start"] * SR))
    place(mix, c["t_start_us"] / 1e6, voice[s0: s0 + int(round(c["t_dur_us"] / 1e6 * SR))], plan["voice"]["volume"])
if plan.get("music") and plan.get("music_segments"):
    song = decode(plan["music"])
    msegs = plan["music_segments"]
    for k, s in enumerate(msegs):
        s0 = int(round(s["src_start"] * SR))
        fade = plan.get("music_fade_out_us", 2_000_000) / 1e6 if k == len(msegs) - 1 else 0
        place(mix, s["t_start"], song[s0: s0 + int(round((s["t_end"] - s["t_start"]) * SR))], s["volume"], fade)
for s in plan["sfx"]:
    if not os.path.exists(s["path"]):
        continue
    x = decode(s["path"])
    full = len(x) / SR
    if s.get("modo") == "inicio":
        start, src0, dur = s["land"], 0.0, full
    else:
        pk = s.get("pico", full)
        start, src0, dur = s["land"] - pk, 0.0, min(full, pk + 0.35)
        if start < 0:
            src0, start, dur = -start, 0.0, dur + start
    place(mix, start, x[int(src0 * SR): int((src0 + dur) * SR)], s["volume"])
peak = np.abs(mix).max()
if peak > 0.98:
    mix *= 0.98 / peak
with wave.open(os.path.join(tmp, "mezcla.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ subtitles (ASS) burned into the preview
def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


os.makedirs(os.path.join(tmp, "fuentes"), exist_ok=True)
shutil.copy(FONT, os.path.join(tmp, "fuentes"))
lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {PW}", f"PlayResY: {PH}", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
         "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: Sub,Montserrat,26,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,1,1.6,1,5,20,20,0,1",  # shadow ~40 % like CapCut
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
_st = plan.get("estilo_subs") or {}
_k = _st.get("escala", 1.45) / 1.45  # subtitle size relative to the reels' 1.45
_sy = PH / 2 - _st.get("y", 0.0) * PH / 2  # CapCut y: +1 = top edge, 0 = centre
for ch in plan["subtitles"]:
    size = 46 if ch.get("big") else round((34 if ch.get("enf") else 26) * _k)
    lines.append(f"Dialogue: 0,{ts(ch['start'])},{ts(ch['end'])},Sub,,0,0,0,,{{\\fs{size}\\pos({PW // 2},{_sy:.0f})}}{ch['text']}")
for e in plan.get("emphasis", []):
    y = PH // 2 - e["y"] * PH / 2 - 18
    lines.append(f"Dialogue: 1,{ts(e['start'])},{ts(e['end'])},Sub,,0,0,0,,{{\\fs{round(26 * e['scale'])}\\pos({PW // 2},{y:.0f})}}{e['text']}")
with open(os.path.join(tmp, "subs.ass"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
run([FF, "-v", "error", "-y", "-i", "video.mp4", "-i", "mezcla.wav", "-vf", "ass=subs.ass:fontsdir=fuentes",
     "-c:v", "libx264", "-preset", "medium", "-crf", "29", "-profile:v", "main", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-shortest", "preview.mp4"], cwd=tmp)
shutil.move(os.path.join(tmp, "preview.mp4"), os.path.join(OUT, "preview.mp4"))

# ------------------------------------------------------------------ data for the page
notes = {i: r[2] for i, r in enumerate(cfg.get("keep", [])) if len(r) > 2}
subs = plan["subtitles"]
clips = []
for k, c in enumerate(TL):
    t0, t1 = c["t_start_us"] / 1e6, (c["t_start_us"] + c["t_dur_us"]) / 1e6
    closer = SINGLE and zoom_points(c)[0][1] >= 1.29  # single camera: the fake second angle is the x1.3 framing
    clips.append({
        "n": k + 1, "t0": round(t0, 2), "t1": round(t1, 2),
        "camara": ("Plano cerrado" if closer else "Plano abierto") if SINGLE else ("A · micro" if c["cam"] == "A" else "B · lateral"),
        "cam": c["cam"] if not SINGLE else ("B" if closer else "A"),
        "archivo": os.path.basename(c.get("path") or CAMS[c["cam"]]), "origen_s": round(c["src_start_s"], 2),
        "encuadre": zoom_label(c), "texto": " ".join(w["w"] for w in c["words"]),
        "subtitulos": [ch["text"] for ch in subs if t0 - 0.01 <= ch["start"] < t1 - 0.01],
        "efectos": [os.path.splitext(s["name"])[0][:40] for s in plan["sfx"] if t0 <= s["land"] < t1 and s["tipo"] == "subida"],
        "enfasis": [m["palabra"] for m in plan.get("momentos_enfasis", []) if t0 <= m["t"] < t1],
        "toma": notes.get(c["range"], ""),
    })
dudas = []
dpath = os.path.join(W, "dudas.json")
for d in (json.load(open(dpath, encoding="utf-8")) if os.path.exists(dpath) else []):
    t = d.get("t")
    if t is None and d.get("buscar"):
        t = next((ch["start"] for ch in subs if d["buscar"].lower() in ch["text"].lower()), None)
    if t is not None:
        dudas.append({"t": round(t, 2), "clip": next((x["n"] for x in clips if x["t0"] <= t < x["t1"]), len(clips)), "nota": d["nota"]})
datos = {
    "slug": SLUG, "nombre": NAME, "duracion": round(TOTAL, 2), "generado": time.strftime("%Y-%m-%d %H:%M"),
    "lienzo": {"w": CW, "h": CH}, "miniatura": {"w": TW, "h": TH}, "formato": cfg.get("formato"),
    "zoom_fijo": bool(cfg.get("zoom_fijo")),
    "cierre": ({"t": round(plan["cierre"]["t"], 2), "dur": plan["cierre"]["dur"],
                "imagen": os.path.basename(plan["cierre"]["imagen"])} if plan.get("cierre") else None),
    "carpeta": cfg["carpeta"], "una_camara": SINGLE,
    "voz": os.path.basename(plan["voice"]["path"]),
    "musica": {"archivo": os.path.basename(plan["music"] or ""), "modo": plan.get("music_mode"),
               "inicio_s": round(plan.get("music_offset") or 0, 1)},
    "cta": (cfg.get("cta") or {}).get("texto") or ((cfg.get("cta") or {}).get("palabra") or "").upper() or None,
    "efectos": [{"t": round(s["land"], 2), "nombre": os.path.splitext(s["name"])[0][:40], "tipo": s["tipo"]} for s in plan["sfx"]],
    "enfasis": plan.get("momentos_enfasis", []), "clips": clips, "dudas": dudas,
}
json.dump(datos, open(os.path.join(OUT, "datos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
idx_path = os.path.join(ROOT, "index.json")
idx = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else []
idx = [p for p in idx if p["slug"] != SLUG] + [{"slug": SLUG, "nombre": NAME, "duracion": round(TOTAL, 1), "generado": datos["generado"]}]
json.dump(idx, open(idx_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.rmtree(tmp, ignore_errors=True)
print(f"planilla lista: {OUT} | preview {os.path.getsize(os.path.join(OUT, 'preview.mp4')) / 1e6:.1f} MB | {len(clips)} clips | {len(dudas)} dudas")
