"""Trailer (9:16, music + kinetic text, no voice) from a spec: shots on the beat, caps text, logo, closing poster.

Usage: python trailer.py <spec.json> <workdir> [--hoja] [--preview]
spec: carpetas (where clips live), musica + musica_tramos [{t, src, hasta}] (song jumps), fuente (CapCut font),
      tomas [[clip, in_s, t_start, nota, u?]] (each shot lasts until the next one; the last until fin_video;
      u = horizontal position 0-1 of the subject in a landscape clip: it fills the 9:16 frame cropped around u),
      textos [[text, start, end, estilo]] estilo: palabra | grande | pequeña | grande_bajo,
      logos [{de_proyecto, t, dur}], cierre {imagen, t, dur, de_proyecto, escala}.
Writes <workdir>/plan.json for build_draft.py; --hoja = first/last frame of every shot; --preview = quick mp4.
"""
import json, os, shutil, subprocess, sys

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
W = sys.argv[2]
os.makedirs(W, exist_ok=True)
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
FPS = 30
ESTILOS = {"palabra": (3.2, 0.0), "grande": (2.4, 0.0), "pequeña": (1.3, 0.115), "grande_bajo": (2.8, -0.03),
           "pequeña_alta": (1.3, 0.2), "voz": (1.5, -0.35)}  # pequeña_alta: above a two-line "grande"; voz: spoken line


def fr(t):
    return round(t * FPS) / FPS


def find(clip):
    for c in SPEC["carpetas"]:
        p = os.path.join(c, clip)
        if os.path.exists(p):
            return p
    sys.exit(f"no encuentro {clip}")


def probe(p):
    out = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", p],
                         capture_output=True, text=True).stdout
    j = json.loads(out)
    st = j["streams"][0]
    w, h = st["width"], st["height"]
    rot = next((abs(int(sd.get("rotation", 0))) for sd in st.get("side_data_list", []) if "rotation" in sd), 0)
    if rot in (90, 270):
        w, h = h, w
    return w, h, float(j["format"]["duration"])


fin_cierre = SPEC["cierre"]["t"] + SPEC["cierre"]["dur"] if SPEC.get("cierre") else SPEC["fin_video"]
total = fr(fin_cierre)
timeline = []
tomas = SPEC["tomas"]
for k, (clip, src, t0, nota, *u) in enumerate(tomas):
    t1 = tomas[k + 1][2] if k + 1 < len(tomas) else SPEC["fin_video"]
    p = find(clip)
    w, h, d = probe(p)
    dur = fr(t1) - fr(t0)
    if src + dur > d - 0.05:
        sys.exit(f"toma {k} {clip}: {src}+{dur:.2f}s pasa del final ({d:.2f}s)")
    zoom, x = 1.0, 0.0
    if w / h > 9 / 16 + 0.02:
        if not u:
            print(f"AVISO toma {k} {clip} no es 9:16 ({w}x{h}) y no tiene u: queda con bandas")
        else:  # CapCut fits a landscape clip to the width; scale it to fill the height and slide it to the subject
            zoom = (w / h) / (9 / 16)
            x = max(-(zoom - 1), min(zoom - 1, (0.5 - u[0]) * 2 * zoom))
    f0, f1 = round(t0 * FPS), round(t1 * FPS)  # frame grid: each shot ends exactly where the next starts
    s_us, e_us = round(f0 * 1e6 / FPS), round(f1 * 1e6 / FPS)
    timeline.append({"shot": k, "cam": "A", "path": p, "w": w, "h": h, "t_start_us": s_us,
                     "t_dur_us": e_us - s_us, "src4225_start": fr(t0), "src_start_s": src,
                     "zoom": {"kind": "static", "value": round(zoom, 4)}, "x": round(x, 4), "y": 0.0, "words": [],
                     "range": k, "contiguous": False, "nota": nota, "u": u[0] if u else None})
textos = []
for text, a, b, est in SPEC["textos"]:
    sc, y = ESTILOS[est]
    textos.append({"text": text, "start": fr(a), "end": fr(b), "scale": sc, "x": 0.0, "y": y, "kfs": {},
                   "fuente": SPEC.get("fuente")})
segs = []
for tr in SPEC["musica_tramos"]:
    segs.append({"t_start": fr(tr["t"]), "t_end": fr(min(tr["hasta"], total)), "src_start": tr["src"],
                 "volume": tr.get("vol", SPEC.get("musica_volumen", 1.0)), "xf_in": tr.get("xf", 0.0), "xf_out": 0.0})
    if len(segs) > 1:  # xf = crossfade into this part of the song, centred on the jump (find jumps with empalme_musica.py)
        segs[-2]["xf_out"] = segs[-1]["xf_in"]
# extra sounds (real voice/ambience cut from the clips, SFX): modo "inicio" plays from t; otherwise its peak lands on t
sfx = []
for so in SPEC.get("sonidos", []):
    d = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", so["archivo"]],
                             capture_output=True, text=True).stdout)
    sfx.append({"name": os.path.basename(so["archivo"]), "path": so["archivo"], "dur": d, "land": fr(so["t"]),
                "modo": so.get("modo"), "pico": so.get("pico", d), "volume": so.get("vol", 1.0)})
silence = os.path.join(W, "silencio.wav")
if not os.path.exists(silence):
    subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(total + 1), silence], check=True)
cierre = None
if SPEC.get("cierre"):
    c = SPEC["cierre"]
    cierre = {"t": fr(c["t"]), "dur": fr(c["dur"]), "imagen": c["imagen"], "de_proyecto": c["de_proyecto"], "escala": c.get("escala")}
plan = {
    "fps": FPS, "total_us": round(total * 1e6), "cam_A": timeline[0]["path"], "cam_B": timeline[0]["path"],
    "timeline": timeline, "subtitles": [], "emphasis": [], "sfx": sfx,
    "music": SPEC["musica"], "music_duration": 0, "music_segments": segs, "music_offset": 0.0, "music_mode": "tramos",
    "music_fade_out_us": round(SPEC.get("musica_fade_s", 1.0) * 1e6), "broll": [], "cierre": cierre,
    "logo": ({"de_proyecto": SPEC["logos"][0]["de_proyecto"], "t": fr(SPEC["logos"][0]["t"]), "dur": fr(SPEC["logos"][0]["dur"]),
              "ajustes": SPEC["logos"][0].get("ajustes", {})} if SPEC.get("logos") else None),
    "voice": None,
    "lienzo_de": None, "escala_base": 1.0, "color_de": SPEC.get("color_de"), "estilo_subs": None,
    "titulo": None, "color_resaltado": None, "momentos_enfasis": [], "cortes_bruscos": [], "textos_animados": textos,
}
json.dump(plan, open(os.path.join(W, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
lens = [t["t_dur_us"] / 1e6 for t in timeline]
print(f"plan: {len(timeline)} tomas ({min(lens):.2f}-{max(lens):.2f}s), {len(textos)} textos, {total:.2f}s")

FONT = SPEC["fuente"]["path"].replace(":", "\\:") if SPEC.get("fuente") else "C\\:/Windows/Fonts/arialbd.ttf"
PW, PH = 540, 960


def vf_fill(c, w, h):  # same framing as in CapCut: fill 9:16, landscape clips cropped around their subject (u)
    if c.get("u") is not None:
        return f"scale=-2:{h},crop={w}:{h}:'min(max(0,iw*{c['u']}-{w}/2),iw-{w})':0"
    return f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"


def esc(s):
    return s.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%")


if "--hoja" in sys.argv:  # first and last frame of every shot, to catch blur and bad in/out points
    tmp = os.path.join(W, "_hoja")
    os.makedirs(tmp, exist_ok=True)
    tiles = []
    for c in timeline:
        d = c["t_dur_us"] / 1e6
        for j, tt in enumerate((c["src_start_s"] + 0.02, c["src_start_s"] + max(0.0, d - 0.05))):
            o = os.path.join(tmp, f"{c['shot']:02d}_{j}.jpg")
            lab = f"{c['shot']} {c['t_start_us'] / 1e6:.2f} {os.path.basename(c['path'])[-8:-4]}@{tt:.1f}" if j == 0 else f"{tt:.1f}"
            subprocess.run([FF, "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", c["path"], "-frames:v", "1", "-vf",
                            f"{vf_fill(c, 135, 240)},drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{lab}':x=2:y=2:"
                            f"fontsize=11:fontcolor=yellow:box=1:boxcolor=black@0.6", o], check=True)
            tiles.append(o)
    # pairs side by side, 12 pairs per row
    rows, per = [], 24
    for r in range(0, len(tiles), per):
        chunk = tiles[r:r + per]
        cmd = [FF, "-v", "error", "-y"]
        for t in chunk:
            cmd += ["-i", t]
        ro = os.path.join(tmp, f"fila{r:03d}.jpg")
        subprocess.run(cmd + ["-filter_complex", "".join(f"[{i}]" for i in range(len(chunk))) +
                              f"hstack=inputs={len(chunk)},pad={135 * per}:240:0:0:black", ro], check=True)
        rows.append(ro)
    cmd = [FF, "-v", "error", "-y"]
    for ro in rows:
        cmd += ["-i", ro]
    subprocess.run(cmd + ["-filter_complex", "".join(f"[{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}",
                          os.path.join(W, "hoja_tomas.jpg")], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(os.path.join(W, "hoja_tomas.jpg"))

if "--preview" in sys.argv:  # cuts + caps text + music (no grading, no CapCut text shadow)
    cmd, fl = [FF, "-v", "error", "-y"], []
    n = len(timeline)
    for i, c in enumerate(timeline):
        d = c["t_dur_us"] / 1e6
        cmd += ["-ss", f"{c['src_start_s']:.3f}", "-t", f"{d + 0.1:.3f}", "-i", c["path"]]
        fl.append(f"[{i}:v]{vf_fill(c, PW, PH)},setsar=1,fps={FPS},"
                  f"trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
    k = n
    if cierre:
        cmd += ["-loop", "1", "-t", f"{cierre['dur']:.3f}", "-i", cierre["imagen"]]
        fl.append(f"[{k}:v]scale={PW}:{PH}:force_original_aspect_ratio=decrease,pad={PW}:{PH}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS}[vc]")
        k += 1
    gap = fr(SPEC["cierre"]["t"]) - fr(SPEC["fin_video"]) if cierre else 0
    parts = "".join(f"[v{i}]" for i in range(n)) + ("[vc]" if cierre else "")
    fl.append(f"{parts}concat=n={n + (1 if cierre else 0)}:v=1:a=0[base]")
    draw = []
    for tx in textos:
        size = round(0.0498 * PW * tx["scale"])
        lines = tx["text"].split("\n")
        yc = PH / 2 - tx["y"] * PH / 2
        for li, line in enumerate(lines):
            yy = yc + (li - (len(lines) - 1) / 2) * size * 1.0
            draw.append(f"drawtext=fontfile='{FONT}':text='{esc(line)}':fontsize={size}:fontcolor=white:"
                        f"shadowcolor=black@0.45:shadowx=2:shadowy=2:x=(w-tw)/2:y={yy:.0f}-th/2:"
                        f"enable='between(t,{tx['start']:.3f},{tx['end'] - 0.001:.3f})'")
    lg = plan["logo"]
    pngs = []  # the real logo images at their CapCut size/position (fit to canvas x escala, offset in half-canvas)
    if lg and lg.get("ajustes") and SPEC.get("logo_carpeta"):
        from PIL import Image
        for name, a in lg["ajustes"].items():
            p = os.path.join(SPEC["logo_carpeta"], name)
            if os.path.exists(p):
                iw, ih = Image.open(p).size
                wd = round(iw * min(PW / iw, PH / ih) * a["escala"])
                ht = round(wd * ih / iw)
                x0 = PW / 2 + a["pos"][0] * PW / 2 - wd / 2
                y0 = PH / 2 - a["pos"][1] * PH / 2 - ht / 2
                cmd += ["-loop", "1", "-t", f"{total:.3f}", "-i", p]
                pngs.append((k, wd, ht, x0, y0))
                k += 1
    elif lg:
        draw.append(f"drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='A T M A':fontsize=70:fontcolor=white:"
                    f"x=(w-tw)/2:y=h*0.42:enable='between(t,{lg['t']:.3f},{lg['t'] + lg['dur']:.3f})',"
                    f"drawtext=fontfile='C\\:/Windows/Fonts/georgia.ttf':text='LOGO':fontsize=40:fontcolor=0xb9a6ff:"
                    f"x=(w-tw)/2:y=h*0.52:enable='between(t,{lg['t']:.3f},{lg['t'] + lg['dur']:.3f})'")
    last = "[vt]" if pngs else "[v]"
    fl.append("[base]" + (",".join(draw) or "null") + last)
    for j, (idx, wd, ht, x0, y0) in enumerate(pngs):
        out = "[v]" if j == len(pngs) - 1 else f"[vl{j}]"
        fl.append(f"[{idx}:v]scale={wd}:{ht},format=rgba[lg{j}]")
        fl.append(f"{last}[lg{j}]overlay=x={x0:.0f}:y={y0:.0f}:enable='between(t,{lg['t']:.3f},{lg['t'] + lg['dur']:.3f})'{out}")
        last = out
    # music with its jumps
    mi = k
    cmd += ["-i", SPEC["musica"]]
    afl = []
    for j, s in enumerate(segs):
        xi, xo = s["xf_in"], s["xf_out"]
        t0 = s["t_start"] - xi / 2
        d = (total if j == len(segs) - 1 else s["t_end"] + xo / 2) - t0
        fades = (f"afade=t=in:d={xi:.3f}," if xi else "") + (f"afade=t=out:st={d - xo:.3f}:d={xo:.3f}," if xo else "")
        afl.append(f"[{mi}:a]atrim=start={s['src_start'] - xi / 2:.3f}:duration={d:.3f},asetpts=PTS-STARTPTS,{fades}"
                   f"volume={s['volume']},adelay={round(t0 * 1000)}|{round(t0 * 1000)}[a{j}]")
    n_a = len(segs)
    for so in sfx:  # same placement rule as build_draft: "inicio" from the land, else peak on the land, tail +0.35 s
        cmd += ["-i", so["path"]]
        if so["modo"] == "inicio":
            start, src, dur = so["land"], 0.0, so["dur"]
        else:
            start, src, dur = so["land"] - so["pico"], 0.0, min(so["dur"], so["pico"] + 0.35)
            if start < 0:
                src, dur, start = -start, dur + start, 0.0
        afl.append(f"[{mi + 1 + n_a - len(segs)}:a]atrim=start={src:.3f}:duration={dur:.3f},asetpts=PTS-STARTPTS,"
                   f"volume={so['volume']},adelay={round(start * 1000)}|{round(start * 1000)}[a{n_a}]")
        n_a += 1
    afl.append("".join(f"[a{j}]" for j in range(n_a)) + f"amix=inputs={n_a}:normalize=0,"
               f"afade=t=out:st={total - SPEC.get('musica_fade_s', 1.0):.2f}:d={SPEC.get('musica_fade_s', 1.0):.2f}[a]")
    out = os.path.join(W, "preview.mp4")
    subprocess.run(cmd + ["-filter_complex", ";".join(fl + afl), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac",
                          "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)
