"""Check every shot of a stories spec before building: first, middle and last frame of each shot (with its framing).

Usage: python verificar_cortes.py <spec.json> <out_dir> [story_id ...]
One image per story: one column per shot, rows = start / middle / end. Catches blinks, blur and bad in/out points.
"""
import json, os, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ritmos

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
ONLY = set(sys.argv[3:])
FF = shutil.which("ffmpeg")
FONT = __import__("plataforma").FUENTE_FFMPEG

TW, TH = 150, 266
os.makedirs(OUT, exist_ok=True)
tmp = tempfile.mkdtemp()
for h in SPEC["historias"]:
    if ONLY and h["id"] not in ONLY:
        continue
    ritmos.aplicar(SPEC, h)  # shots of a rhythm story get their "dur" from it
    cols = []
    for k, t in enumerate(h["tomas"]):
        z = sum(t.get("zoom", [1, 1])) / 2
        u, v = t.get("centro", [0.5, 0.5])
        # crop on the clip's real size (iw/ih), not a fixed 4K frame: phones also give 720p/1080p
        crop = (f"crop=iw/{z:.4f}:ih/{z:.4f}:min(max({u:.4f}*iw-iw/{z:.4f}/2\\,0)\\,iw-iw/{z:.4f}):"
                f"min(max({v:.4f}*ih-ih/{z:.4f}/2\\,0)\\,ih-ih/{z:.4f})")
        tiles = []
        for j, tt in enumerate((t["in"] + 0.03, t["in"] + t["dur"] / 2, t["in"] + t["dur"] - 0.05)):
            o = os.path.join(tmp, f"{k}_{j}.jpg")
            lab = f"{k + 1}  {t['clip'][4:8]} {tt:.1f}" if j == 0 else f"{tt:.1f}"
            subprocess.run([FF, "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", os.path.join(SPEC["carpeta"], t["clip"]),
                            "-frames:v", "1", "-vf",
                            f"{crop},scale={TW}:{TH},"
                            f"drawtext=fontfile='{FONT}':text='{lab}':x=3:y=3:fontsize=15:fontcolor=yellow:box=1:boxcolor=black@0.6",
                            "-q:v", "4", o], check=True)
            tiles.append(o)
        c = os.path.join(tmp, f"c{k}.jpg")
        subprocess.run([FF, "-v", "error", "-y", "-i", tiles[0], "-i", tiles[1], "-i", tiles[2], "-filter_complex",
                        "[0][1][2]vstack=inputs=3,pad=iw+4:ih:0:0:black", "-q:v", "4", c], check=True)
        cols.append(c)
    out = os.path.join(OUT, f"cortes_{h['id']}.jpg")
    cmd = [FF, "-v", "error", "-y"]
    for c in cols:
        cmd += ["-i", c]
    subprocess.run(cmd + ["-filter_complex", "".join(f"[{i}]" for i in range(len(cols))) + f"hstack=inputs={len(cols)}",
                          "-q:v", "4", out], check=True)
    print(out)
shutil.rmtree(tmp, ignore_errors=True)
