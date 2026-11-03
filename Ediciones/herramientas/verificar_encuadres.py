"""Render the middle frame of every shot of a stories spec with its framing, one grid row per story.

Usage: python verificar_encuadres.py <spec.json> <out_dir> [persona]
Each tile is what the 9:16 story shows halfway through the shot (scale = mean of the shot's zoom).
"""
import json, os, shutil, subprocess, sys, tempfile
import numpy as np

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else None
FF = shutil.which("ffmpeg")
FONT = __import__("plataforma").FUENTE_FFMPEG
W, H = 2160, 3840
TW, TH = 216, 384
os.makedirs(OUT, exist_ok=True)
tmp = tempfile.mkdtemp()
by_person = {}
for h in SPEC["historias"]:
    if ONLY and h["persona"] != ONLY:
        continue
    tiles = []
    for k, t in enumerate(h["tomas"]):
        z0, z1 = t.get("zoom", [1, 1])
        u, v = t.get("centro", [0.5, 0.5])
        s_min = min(z0, z1)
        x = float(np.clip(-2 * (u - 0.5) * s_min, -(s_min - 1), s_min - 1))
        y = float(np.clip(2 * (v - 0.5) * s_min, -(s_min - 1), s_min - 1))
        s = (z0 + z1) / 2
        uc, vc = 0.5 - x / (2 * s), 0.5 + y / (2 * s)
        cw, ch = W / s, H / s
        left = min(max(uc * W - cw / 2, 0), W - cw)
        top = min(max(vc * H - ch / 2, 0), H - ch)
        o = os.path.join(tmp, f"{h['id']}_{k}.jpg")
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t['in'] + t['dur'] / 2:.2f}", "-i", os.path.join(SPEC["carpeta"], t["clip"]),
                        "-frames:v", "1", "-vf",
                        f"crop={int(cw)}:{int(ch)}:{int(left)}:{int(top)},scale={TW}:{TH},"
                        f"drawtext=fontfile='{FONT}':text='{t['clip'][4:8]} {t['in']:.0f}s':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6",
                        "-q:v", "4", o], check=True)
        tiles.append(o)
    row = os.path.join(tmp, f"{h['id']}.jpg")
    cmd = [FF, "-v", "error", "-y"]
    for t in tiles:
        cmd += ["-i", t]
    n = len(tiles)
    flt = "".join(f"[{i}]" for i in range(n)) + f"hstack=inputs={n}," if n > 1 else "[0]"
    flt += f"pad={TW * 4 + 150}:{TH}:150:0:black,drawtext=fontfile='{FONT}':text='{h['id']}':x=6:y={TH // 2}:fontsize=22:fontcolor=white"
    subprocess.run(cmd + ["-filter_complex", flt, "-q:v", "4", row], check=True)
    by_person.setdefault(h["persona"], []).append(row)
for p, rows in by_person.items():
    out = os.path.join(OUT, f"encuadres_{p.replace(' ', '_').lower()}.jpg")
    cmd = [FF, "-v", "error", "-y"]
    for r in rows:
        cmd += ["-i", r]
    subprocess.run(cmd + ["-filter_complex", "".join(f"[{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}", "-q:v", "4", out], check=True)
    print(out)
shutil.rmtree(tmp, ignore_errors=True)
