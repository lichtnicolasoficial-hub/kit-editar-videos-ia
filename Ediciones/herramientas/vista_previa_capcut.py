"""Preview of a stretch of a CapCut draft close to what he sees in CapCut, to show a change before writing it:
- main video track: speed, zoom and position, scale keyframes (source time), black where the track has a gap;
- every text track: CapCut's font and size (texto_capcut.em_px), position, soft shadow (no in/out animations);
- every sound: his volumes, fades and volume keyframes (KFTypeVolume, source time; held before the first and after
  the last keyframe, like CapCut);
- grade: ffmpeg approximation of each shot's own adjust values (color_adaptativo.ffmpeg_vf).
Usage: python vista_previa_capcut.py "<proyecto>"|<draft_content.json> <desde> <hasta> <salida.mp4> [--ancho 1920]
       [--etiqueta "ANTES"]   (a label in the top-left corner)
Made for the day 3 hook (26-10-2026): the old renderers had no texts and no volume keyframes.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D
import color_adaptativo as ca
import texto_capcut as tc

args = [a for a in sys.argv[1:]]
opt = lambda k, dflt: args[args.index(k) + 1] if k in args else dflt
W = int(opt("--ancho", 1920)); H = W * 9 // 16
ETIQ = opt("--etiqueta", "")
NAME, A, B, OUT = args[0], float(args[1]), float(args[2]), args[3]
FPS, SR = 30, 48000
d = json.load(open(NAME if os.path.isfile(NAME) else os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
# the frame follows the project's canvas (9:16 reels too, 02-11-2026); the width option stays the canvas width
_cv = d.get("canvas_config") or {}
if _cv.get("width") and _cv.get("height"):
    H = round(W * _cv["height"] / _cv["width"] / 2) * 2
    if "--ancho" not in args and H > W:
        W, H = 1080, 1920
IX ={m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
st = lambda s: s["target_timerange"]["start"] / 1e6
du = lambda s: s["target_timerange"]["duration"] / 1e6
NF = round((B - A) * FPS)


def kf(s, prop):
    """[(source s, value)] of one keyframed property, sorted."""
    return sorted((p["time_offset"] / 1e6, p["values"][0]) for c in s.get("common_keyframes", []) if c["property_type"] == prop
                  for p in c["keyframe_list"])


def valor(puntos, x, base):
    if not puntos:
        return base
    return float(np.interp(x, [p[0] for p in puntos], [p[1] for p in puntos]))  # held outside, like CapCut


# ---------------------------------------------------------------- sound
cache = {}


def leer(p):
    if p not in cache:
        cache[p] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                                capture_output=True).stdout, np.float32).reshape(-1, 2)
    return cache[p]


mix = np.zeros((int((B - A) * SR), 2), np.float32)
for t in d["tracks"]:
    if t["type"] not in ("audio", "video"):
        continue
    for s in t["segments"]:
        if st(s) >= B or st(s) + du(s) <= A or s.get("volume", 1.0) < 1e-4:
            continue
        k, m = IX[s["material_id"]]
        if k not in ("audios", "videos") or m["path"].lower().endswith((".png", ".jpg", ".jpeg")) or "neg_" in m["path"]:
            continue
        s0 = s["source_timerange"]["start"] / 1e6
        x = leer(m["path"])[int(s0 * SR):][:int(du(s) * SR)].copy()
        if not len(x):
            continue
        vols = kf(s, "KFTypeVolume")
        g = np.full(len(x), s.get("volume", 1.0), np.float32) if not vols else \
            np.interp(s0 + np.arange(len(x)) / SR, [p[0] for p in vols], [p[1] for p in vols]).astype(np.float32)
        for r in s.get("extra_material_refs", []):
            if IX[r][0] == "audio_fades":
                fi, fo = int(IX[r][1]["fade_in_duration"] / 1e6 * SR), int(IX[r][1]["fade_out_duration"] / 1e6 * SR)
                if fi: g[:fi] *= np.linspace(0, 1, len(g[:fi]))
                if fo: g[-fo:] *= np.linspace(1, 0, len(g[-fo:]))
        x *= g[:, None]
        i0 = int((st(s) - A) * SR)
        j0 = max(0, -i0); i0 = max(0, i0)
        seg = x[j0:][:len(mix) - i0]
        mix[i0:i0 + len(seg)] += seg
pk = float(np.abs(mix).max()) if len(mix) else 0
wav = OUT[:-4] + "_audio.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav],
               input=(mix / max(1.0, pk / 0.98)).astype(np.float32).tobytes(), check=True)

# ---------------------------------------------------------------- texts
def capa(s):
    k, m = IX[s["material_id"]]
    c = json.loads(m["content"])
    sty = c["styles"][0]
    sc = s["clip"]["scale"]["x"]
    em = tc.em_px(sty["font"]["path"], sty.get("size", 10), sc, W)
    f = ImageFont.truetype(sty["font"]["path"], max(4, round(em)))
    lh = tc.LINEA * W * sty.get("size", 10) * sc
    col = tuple(int(255 * x) for x in sty.get("fill", {}).get("content", {}).get("solid", {}).get("color", [1, 1, 1]))
    lineas = c["text"].split("\n")
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = W / 2 + s["clip"]["transform"]["x"] * W / 2, H / 2 - s["clip"]["transform"]["y"] * H / 2
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(sombra), ImageDraw.Draw(img)
    for j, ln in enumerate(lineas):
        yy = cy + (j - (len(lineas) - 1) / 2) * lh
        ds.text((cx + em * 0.03, yy + em * 0.04), ln, font=f, fill=(0, 0, 0, 150), anchor="mm")
        dt.text((cx, yy), ln, font=f, fill=col + (255,), anchor="mm")
    sombra = sombra.filter(ImageFilter.GaussianBlur(max(2, em * 0.05)))
    return Image.alpha_composite(sombra, img)


textos = []
for t in d["tracks"]:
    if t["type"] != "text":
        continue
    for s in t["segments"]:
        if st(s) < B and st(s) + du(s) > A and IX[s["material_id"]][1].get("content"):     # los textos vacíos no se ven
            textos.append((round((st(s) - A) * FPS), round((st(s) + du(s) - A) * FPS), capa(s)))
etiq = None
if ETIQ:
    etiq = Image.new("RGBA", (W, H), (0, 0, 0, 0)); de = ImageDraw.Draw(etiq)
    fe = ImageFont.truetype(__import__("plataforma").FUENTE, W // 48)
    de.rectangle((0, 0, W // 4.2, W // 28), fill=(0, 0, 0, 150)); de.text((W // 96, W // 220), ETIQ, font=fe, fill=(255, 220, 0, 255))

# ---------------------------------------------------------------- video
def cuadros(s, f0, f1):
    """Frames f0..f1 (timeline frames) of one segment, one by one, as W x H RGB arrays (streamed: 4K frames are big)."""
    k, m = IX[s["material_id"]]
    sp = s.get("speed") or 1.0
    src = s["source_timerange"]["start"] / 1e6 + (f0 / FPS - st(s)) * sp
    n = f1 - f0
    vals = {IX[r][1]["type"]: IX[r][1].get("value", 0) for r in s.get("extra_material_refs", []) if IX[r][0] == "effects"}
    color = ca.ffmpeg_vf(vals) if vals and "neg_" not in m["path"] else "null"
    w2, h2 = W * 2, H * 2  # zoom from twice the size: no soft or jumpy crops
    es_foto = m.get("type") == "photo" or m["path"].lower().endswith((".png", ".jpg", ".jpeg"))
    cmd = ["ffmpeg", "-v", "error"] + (["-loop", "1"] if es_foto else ["-ss", f"{max(0, src):.4f}"]) + ["-i", m["path"]]
    vf = (f"setpts=PTS/{sp:.5f}," if abs(sp - 1) > 1e-3 and not es_foto else "") + f"fps={FPS}," +         f"scale={w2}:{h2}:force_original_aspect_ratio=decrease,pad={w2}:{h2}:(ow-iw)/2:(oh-ih)/2,setsar=1,{color}"
    pr = subprocess.Popen(cmd + ["-frames:v", str(n), "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    sc0 = s["clip"]["scale"]["x"]
    x, y = s["clip"]["transform"]["x"], s["clip"]["transform"]["y"]
    escalas = kf(s, "KFTypeScaleX")
    ult = np.zeros((h2, w2, 3), np.uint8)
    for i in range(n):
        buf = pr.stdout.read(w2 * h2 * 3)
        if len(buf) == w2 * h2 * 3:  # a clip that ends a hair early: hold its last frame
            ult = np.frombuffer(buf, np.uint8).reshape(h2, w2, 3)
        sc = valor(escalas, src + i / FPS * sp, sc0)
        u, v = 0.5 - x / (2 * sc), 0.5 + y / (2 * sc)
        if sc >= 1:
            cw, ch = w2 / sc, h2 / sc
            x0 = min(max(0.0, u * w2 - cw / 2), w2 - cw); y0 = min(max(0.0, v * h2 - ch / 2), h2 - ch)  # CapCut would show a black edge
            yield np.asarray(Image.fromarray(ult).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)))
        else:  # zoomed out: the picture inside a black frame
            img = Image.new("RGB", (W, H)); p = Image.fromarray(ult).resize((int(W * sc), int(H * sc)), Image.BICUBIC)
            img.paste(p, (int(W / 2 + x * W / 2 - p.width / 2), int(H / 2 - y * H / 2 - p.height / 2))); yield np.asarray(img)
    pr.stdout.close(); pr.wait()


V = sorted(next(t for t in d["tracks"] if t["type"] == "video")["segments"], key=st)


def todos_los_cuadros():
    i = round(A * FPS)
    for s in V + [None]:
        f0 = round(B * FPS) if s is None else max(round(A * FPS), round(st(s) * FPS))
        f1 = round(B * FPS) if s is None else min(round(B * FPS), round((st(s) + du(s)) * FPS))
        while i < min(f0, round(B * FPS)):  # gap in the track: black
            yield np.zeros((H, W, 3), np.uint8); i += 1
        if s is None or f1 <= i:
            continue
        yield from cuadros(s, i, f1)
        i = f1


# ---------------------------------------------------------------- pictures on the other video tracks (logos, flags)
# CapCut fits a picture inside the canvas at scale 1; scale / opacity keyframes are in source time (a picture starts at 0).
# Added 30-10-2026 for the Marca logo and the country flags of "Persona impacto". Overlay VIDEO clips are still not drawn.
fotos = []
for t in [t for t in d["tracks"] if t["type"] == "video"][1:]:
    for s in t["segments"]:
        m = IX[s["material_id"]][1]
        if (m.get("type") == "photo" or m.get("path", "").lower().endswith((".png", ".jpg", ".jpeg"))) and st(s) < B and st(s) + du(s) > A:
            im = Image.open(m["path"]).convert("RGBA")
            f = min(W / im.width, H / im.height)
            fotos.append((s, im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)))


def poner_fotos(img, t):
    for s, base in fotos:
        if not st(s) <= t < st(s) + du(s):
            continue
        local = s["source_timerange"]["start"] / 1e6 + (t - st(s))
        sc = valor(kf(s, "KFTypeScaleX"), local, s["clip"]["scale"]["x"])
        al = valor(kf(s, "KFTypeAlpha"), local, s["clip"].get("alpha", 1.0))
        if sc < 0.005 or al < 0.005:
            continue
        p = base.resize((max(1, round(base.width * sc)), max(1, round(base.height * sc))), Image.BICUBIC)
        if al < 0.999:
            p.putalpha(p.getchannel("A").point(lambda v: int(v * al)))
        cx, cy = W / 2 + s["clip"]["transform"]["x"] * W / 2, H / 2 - s["clip"]["transform"]["y"] * H / 2
        img.alpha_composite(p, (round(cx - p.width / 2), round(cy - p.height / 2)))
    return img


# ---------------------------------------------------------------- out
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", OUT], stdin=subprocess.PIPE)
for i, fr in enumerate(todos_los_cuadros()):
    capas = [c for a, b, c in textos if a <= i < b] + ([etiq] if etiq else [])
    t_i = A + i / FPS
    con_fotos = any(st(s) <= t_i < st(s) + du(s) for s, _ in fotos)
    if capas or con_fotos:
        img = Image.fromarray(fr).convert("RGBA")
        if con_fotos:
            img = poner_fotos(img, t_i)
        for c in capas:
            img = Image.alpha_composite(img, c)
        fr = np.asarray(img.convert("RGB"))
    enc.stdin.write(np.ascontiguousarray(fr).tobytes())
enc.stdin.close(); enc.wait()
os.remove(wav)
print(f"{OUT}: {A}-{B} s, {NF} cuadros, {len(textos)} textos, pico de la mezcla {20 * np.log10(pk + 1e-9):.1f} dBFS")
