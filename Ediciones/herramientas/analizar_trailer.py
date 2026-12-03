"""Reverse-engineer an exported trailer: cut times, shot lengths, contact sheet (one frame per shot), loudness per second.

Usage: python analizar_trailer.py <video> <out_dir>
Writes <out_dir>/<name>_planos.jpg (frame from the middle of every shot, labelled with its start) and prints the cut list.
"""
import os, re, shutil, subprocess, sys
import numpy as np

FF = shutil.which("ffmpeg")
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
name = os.path.splitext(os.path.basename(src))[0]
dur = float(subprocess.run([shutil.which("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
r = subprocess.run([FF, "-hide_banner", "-i", src, "-vf", "scale=320:-2,select='gt(scene,0.28)',metadata=print", "-an", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
cuts, t = [], None
for line in r.stderr.splitlines():
    m = re.search(r"pts_time:([\d.]+)", line)
    if m:
        t = float(m.group(1))
    if "scene_score" in line and t is not None:
        cuts.append(round(t, 2))
bounds = [0.0] + [c for c in cuts if c > 0.15] + [dur]
shots = [(a, b) for a, b in zip(bounds, bounds[1:]) if b - a > 0.08]
lens = [b - a for a, b in shots]
print(f"{name}: {dur:.1f}s | {len(shots)} planos | plano medio {np.mean(lens):.2f}s | mediana {np.median(lens):.2f}s | "
      f"{len(shots) / dur * 60:.0f} cortes/min")
print("cortes:", " ".join(f"{a:.2f}" for a, _ in shots))
# contact sheet: middle frame of each shot
tiles = []
tmp = os.path.join(out, "_t")
os.makedirs(tmp, exist_ok=True)
FONT = __import__("plataforma").FUENTE_FFMPEG
for i, (a, b) in enumerate(shots):
    o = os.path.join(tmp, f"{i:03d}.jpg")
    # 14-11-2026: el cuadro del medio de un último plano muy corto caía después del final (ffmpeg no escribía nada)
    ss = max(0.0, min((a + b) / 2, dur - 0.3))
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{ss:.2f}", "-i", src, "-frames:v", "1", "-vf",
                    f"scale=-2:240,drawtext=fontfile='{FONT}':text='{a:.1f}':x=3:y=3:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6",
                    o], check=True)
    tiles.append(o)
cols = 10
rows = []
for k in range(0, len(tiles), cols):
    chunk = tiles[k:k + cols]
    ro = os.path.join(tmp, f"r{k:03d}.jpg")
    cmd = [FF, "-v", "error", "-y"]
    for c in chunk:
        cmd += ["-i", c]
    flt = "".join(f"[{j}]" for j in range(len(chunk))) + (f"hstack=inputs={len(chunk)}" if len(chunk) > 1 else "null")
    subprocess.run(cmd + ["-filter_complex", flt, ro], check=True)
    rows.append(ro)
sheet = os.path.join(out, f"{name}_planos.jpg")
cmd = [FF, "-v", "error", "-y"]
for ro in rows:
    cmd += ["-i", ro]
w = max(int(subprocess.run([shutil.which("ffprobe"), "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0", ro],
                           capture_output=True, text=True).stdout) for ro in rows)
flt = ";".join(f"[{j}]pad={w}:ih[p{j}]" for j in range(len(rows))) + ";" + "".join(f"[p{j}]" for j in range(len(rows))) + \
      (f"vstack=inputs={len(rows)}" if len(rows) > 1 else "null")
subprocess.run(cmd + ["-filter_complex", flt, sheet], check=True)
shutil.rmtree(tmp, ignore_errors=True)
# loudness per second (music/voice dynamics)
raw = subprocess.run([FF, "-v", "error", "-i", src, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
db = [20 * np.log10(np.sqrt(np.mean(x[i:i + 8000] ** 2)) + 1e-9) for i in range(0, len(x) - 8000 + 1, 8000)]
print("dB por segundo:", " ".join(f"{v:.0f}" for v in db))
print(sheet)
