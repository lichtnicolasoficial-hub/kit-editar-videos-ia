"""Contact sheets of a folder of clips: 3 frames per clip (25/50/75 %), labelled with name and duration.

Usage: python hoja_contactos.py <folder> <out_dir> [clips_per_sheet]
Writes <out_dir>/hoja_01.jpg ... and <out_dir>/clips.json (name, duration, size, has_audio).
"""
import json, os, shutil, subprocess, sys

SRC, OUT = sys.argv[1], sys.argv[2]
PER = int(sys.argv[3]) if len(sys.argv) > 3 else 12
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
FONT = __import__("plataforma").FUENTE_FFMPEG
os.makedirs(OUT, exist_ok=True)
clips = []
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith((".mov", ".mp4")):
        continue
    p = os.path.join(SRC, f)
    dur = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                               capture_output=True, text=True).stdout.strip() or 0)
    clips.append({"nombre": f, "dur": round(dur, 1), "mb": round(os.path.getsize(p) / 1e6)})
tiles = []
for c in clips:
    p = os.path.join(SRC, c["nombre"])
    parts = []
    for k, frac in enumerate((0.25, 0.5, 0.75)):
        o = os.path.join(OUT, f"_{c['nombre']}_{k}.jpg")
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{c['dur'] * frac:.2f}", "-i", p, "-frames:v", "1",
                        "-vf", "scale=-2:300", "-q:v", "5", o], check=True)
        parts.append(o)
    t = os.path.join(OUT, f"_{c['nombre']}.jpg")
    label = f"{c['nombre'][:-4]}  {c['dur']:.0f}s"
    subprocess.run([FF, "-v", "error", "-y", "-i", parts[0], "-i", parts[1], "-i", parts[2], "-filter_complex",
                    f"[0][1][2]hstack=inputs=3,drawbox=y=0:w=iw:h=34:color=black@0.7:t=fill,"
                    f"drawtext=fontfile='{FONT}':text='{label}':x=8:y=6:fontsize=24:fontcolor=white", "-q:v", "5", t], check=True)
    tiles.append(t)
    for o in parts:
        os.remove(o)
for s in range(0, len(tiles), PER):
    group = tiles[s:s + PER]
    cols = 2
    rows = (len(group) + cols - 1) // cols
    inputs = []
    for t in group:
        inputs += ["-i", t]
    layout = "|".join(f"{(i % cols)}*w0_{0}".replace("*w0_0", "") for i in range(len(group)))
    # xstack layout: tiles are equal-sized, so positions are multiples of the first tile's size
    lay = "|".join(f"{'+'.join(['w0'] * (i % cols)) or '0'}_{'+'.join(['h0'] * (i // cols)) or '0'}" for i in range(len(group)))
    out = os.path.join(OUT, f"hoja_{s // PER + 1:02d}.jpg")
    if len(group) == 1:
        shutil.copy(group[0], out)
    else:
        subprocess.run([FF, "-v", "error", "-y", *inputs, "-filter_complex",
                        f"{''.join(f'[{i}]' for i in range(len(group)))}xstack=inputs={len(group)}:layout={lay}:fill=black",
                        "-q:v", "4", out], check=True)
for t in tiles:
    os.remove(t)
json.dump(clips, open(os.path.join(OUT, "clips.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(clips)} clips, {sum(c['dur'] for c in clips):.0f}s en total -> {(len(tiles) + PER - 1) // PER} hojas en {OUT}")
