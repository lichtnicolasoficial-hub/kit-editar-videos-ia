"""Fast contact sheets for a big event folder (hundreds of 4K clips): runs in parallel, reads only keyframes near each
sample point (-skip_frame nokey: no decoding up to the exact time; the drive is the bottleneck),
and records duration, size, orientation (rotation) and fps of every clip.

Usage: python hojas_rapidas.py <out_dir> <prefix> <folder> [folder2 ...] [--min 2] [--por 20] [--hilos 8]
Writes <out_dir>/<prefix>_NN.jpg (2 columns of clips, 3 frames each at 20/50/80 %, labelled "name  dur  HxV")
and <out_dir>/<prefix>_clips.json. Clips shorter than --min seconds are listed but not drawn."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
args = sys.argv[1:]
def opt(k, d):
    if k in args:
        i = args.index(k); v = args[i + 1]; del args[i:i + 2]; return type(d)(v)
    return d
MIN, POR, HILOS = opt("--min", 2.0), opt("--por", 20), opt("--hilos", 8)
OUT, PRE, FOLDERS = args[0], args[1], args[2:]
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)
FONT = __import__("plataforma").FUENTE_FFMPEG
TW, TH = 256, 144


def info(p):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,codec_name:stream_side_data=rotation:format=duration",
                                   "-of", "json", p], capture_output=True, text=True).stdout or "{}")
    st = (r.get("streams") or [{}])[0]
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = st.get("width", 0), st.get("height", 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    num, den = (st.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
    return {"dur": round(float(r.get("format", {}).get("duration", 0) or 0), 2), "w": w, "h": h, "rot": rot,
            "fps": round(int(num) / max(int(den), 1), 2), "codec": st.get("codec_name", "")}


def tile(c):
    p = c["ruta"]
    t = os.path.join(TMP, f"{c['id']}.jpg")
    if os.path.exists(t):  # already drawn by an earlier (interrupted) run
        return t
    parts = []
    for k, frac in enumerate((0.2, 0.5, 0.8)):
        o = os.path.join(TMP, f"{c['id']}_{k}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-skip_frame", "nokey", "-ss", f"{c['dur'] * frac:.2f}",
                        "-noaccurate_seek", "-i", p, "-frames:v", "1",
                        "-vf", f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2,format=yuvj420p",
                        "-q:v", "5", o])
        parts.append(o if os.path.exists(o) else None)
    if not all(parts):
        return None
    t = os.path.join(TMP, f"{c['id']}.jpg")
    label = f"{c['nombre'].rsplit('.', 1)[0]}  {c['dur']:.0f}s  {'V' if c['h'] > c['w'] else 'H'}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", parts[0], "-i", parts[1], "-i", parts[2], "-filter_complex",
                    f"[0][1][2]hstack=inputs=3,drawbox=y=0:w=iw:h=24:color=black@0.7:t=fill,"
                    f"drawtext=fontfile='{FONT}':text='{label}':x=6:y=4:fontsize=17:fontcolor=white", "-q:v", "5", t])
    for o in parts:
        os.remove(o)
    return t


clips = []
for fo in FOLDERS:
    for f in sorted(os.listdir(fo)):
        if f.lower().endswith((".mp4", ".mov")):
            clips.append({"nombre": f, "ruta": os.path.join(fo, f), "carpeta": os.path.basename(fo.rstrip("\/"))})
for i, c in enumerate(clips):
    c["id"] = f"{i:04d}"
with ThreadPoolExecutor(HILOS) as ex:
    for c, inf in zip(clips, ex.map(lambda c: info(c["ruta"]), clips)):
        c.update(inf)
dib = [c for c in clips if c["dur"] >= MIN]
with ThreadPoolExecutor(HILOS) as ex:
    tiles = list(ex.map(tile, dib))
ok = [(c, t) for c, t in zip(dib, tiles) if t]
for s in range(0, len(ok), POR):
    g = ok[s:s + POR]
    inputs = sum((["-i", t] for _, t in g), [])
    lay = "|".join(f"{'+'.join(['w0'] * (i % 2)) or '0'}_{'+'.join(['h0'] * (i // 2)) or '0'}" for i in range(len(g)))
    out = os.path.join(OUT, f"{PRE}_{s // POR + 1:02d}.jpg")
    if len(g) == 1:
        os.replace(g[0][1], out)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex",
                        f"{''.join(f'[{i}]' for i in range(len(g)))}xstack=inputs={len(g)}:layout={lay}:fill=black",
                        "-q:v", "4", out])
    for k, (c, _) in enumerate(g):
        c["hoja"] = f"{PRE}_{s // POR + 1:02d}"
for _, t in ok:
    if os.path.exists(t):
        os.remove(t)
json.dump(clips, open(os.path.join(OUT, f"{PRE}_clips.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
H = sum(c["dur"] for c in clips)
print(f"{len(clips)} clips ({H / 60:.0f} min), {len(ok)} dibujados en {(len(ok) + POR - 1) // POR} hojas")
