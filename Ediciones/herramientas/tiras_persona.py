"""Filmstrips of several clips (one row per clip, one frame per second with its timestamp) to pick moments.

Usage: python tiras_persona.py <folder> <out.jpg> IMG_4403 IMG_4406 ...
Long clips are sampled more sparsely so every row has at most 20 frames.
"""
import os, shutil, subprocess, sys, tempfile

SRC, OUT, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
FONT = __import__("plataforma").FUENTE_FFMPEG
tmp = tempfile.mkdtemp()
rows = []
for n in NAMES:
    p = os.path.join(SRC, n if n.lower().endswith(".mov") else n + ".MOV")
    dur = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                               capture_output=True, text=True).stdout.strip())
    step = max(1.0, dur / 20)
    cols = int(dur // step) + 1
    o = os.path.join(tmp, f"{len(rows):02d}.jpg")
    vf = (f"fps=1/{step:.3f},scale=96:170,drawtext=fontfile='{FONT}':text='%{{eif\\:t*{step:.3f}\\:d}}s':x=3:y=3:"
          f"fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x1")
    subprocess.run([FF, "-v", "error", "-y", "-i", p, "-vf", vf, "-frames:v", "1", "-q:v", "4", o], check=True)
    lab = os.path.join(tmp, f"{len(rows):02d}_l.jpg")
    subprocess.run([FF, "-v", "error", "-y", "-i", o, "-vf",
                    f"pad=iw+110:ih:110:0:black,drawtext=fontfile='{FONT}':text='{os.path.splitext(os.path.basename(p))[0][4:]}':"
                    f"x=8:y=70:fontsize=30:fontcolor=white,pad=110+96*21:ih:0:0:black", "-q:v", "4", lab], check=True)
    rows.append(lab)
cmd = [FF, "-v", "error", "-y"]
for r in rows:
    cmd += ["-i", r]
cmd += ["-filter_complex", "".join(f"[{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}", "-q:v", "4", OUT]
subprocess.run(cmd, check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(OUT)
