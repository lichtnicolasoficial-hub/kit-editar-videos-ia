"""Quick review video of a vertical_evento.py plan (landscape event clips on a 9:16 canvas), framed as CapCut shows it:
clip scale is relative to the clip FITTED in the canvas, x/y in half-canvas units (x right, y up); the trio's top and
bottom clips come from the plan's broll (levels 1 and 2). A zoom with keyframes is previewed at its mid value;
"velocidad" (slow motion) is applied.
No colour grade. Usage: python preview_vertical.py <plan.json> <out.mp4> [width=720]"""
import json, subprocess, sys

plan = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 720
H = W * 16 // 9
dims = {}


def size(p):
    if p not in dims:
        r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height", "-of", "json", p], capture_output=True, text=True).stdout)
        dims[p] = (r["streams"][0]["width"], r["streams"][0]["height"])
    return dims[p]


def framed(i, p, s, x, y, ow, oh, dur, sp=1.0):
    """Filter for input i: the part of the source that CapCut shows in an ow x oh box (the canvas or a trio tile)."""
    w, h = size(p)
    f = min(W / w, H / h) * s  # source px -> preview px
    cx, cy = W / 2 + x * W / 2, H / 2 - y * H / 2  # where the clip's centre lands on the canvas
    bx, by = (W - ow) / 2, (H - oh) / 2  # the box (whole canvas, or the tile when called for a trio level)
    sx0 = (bx - (cx - w * f / 2)) / f
    sy0 = (by - (cy - h * f / 2)) / f
    return (f"[{i}:v]setpts=(PTS-STARTPTS)/{sp:.4f},crop={ow / f:.2f}:{oh / f:.2f}:{max(sx0, 0):.2f}:{max(sy0, 0):.2f},scale={ow}:{oh},setsar=1,fps=30,"
            f"trim=duration={dur:.4f},setpts=PTS-STARTPTS")


cmd, fl, n_in = ["ffmpeg", "-v", "error", "-y"], [], 0
br = plan.get("broll", [])
labs = []
for k, c in enumerate(plan["timeline"]):
    dur = c["t_dur_us"] / 1e6
    t0 = c["t_start_us"] / 1e6
    z = c["zoom"]["value"] if c["zoom"]["kind"] == "static" else (c["zoom"]["from"] + c["zoom"]["to"]) / 2
    sp = c.get("velocidad", 1.0)
    cmd += ["-ss", f"{c['src_start_s']:.3f}", "-t", f"{dur * sp + 0.1:.3f}", "-i", c["path"]]
    mid, n_in = n_in, n_in + 1
    capas = [b for b in br if abs(b["t"] - t0) < 0.02]
    if not capas:
        fl.append(framed(mid, c["path"], z, c["x"], c["y"], W, H, dur, sp) + f"[s{k}]")
    else:  # trio: top (level 1), middle (main track), bottom (level 2), each a third of the height
        th = H // 3
        parts = {}
        for b in capas:
            cmd += ["-ss", f"{b['src']:.3f}", "-t", f"{dur + 0.1:.3f}", "-i", b["path"]]
            parts[b["nivel"]] = n_in
            n_in += 1
            fl.append(framed(n_in - 1, b["path"], b["escala"], 0, 0, W, th, dur) + f"[t{k}_{b['nivel']}]")
        fl.append(framed(mid, c["path"], z, 0, 0, W, th, dur) + f"[t{k}_0]")
        fl.append(f"[t{k}_1][t{k}_0][t{k}_2]vstack=inputs=3,scale={W}:{H},setsar=1[s{k}]")
    labs.append(f"[s{k}]")
cmd += ["-i", plan["voice"]["path"]]
fl.append("".join(labs) + f"concat=n={len(labs)}:v=1:a=0[v]")
cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-map", f"{n_in}:a", "-c:v", "libx264", "-crf", "20",
        "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
        OUT]
subprocess.run(cmd, check=True)
print(OUT)
