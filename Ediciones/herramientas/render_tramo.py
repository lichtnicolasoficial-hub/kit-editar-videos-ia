"""Quick render of a stretch of a CapCut project, read from its draft (main video track + every audio track, with his
volumes; no texts, no grade): to check cuts against the music in a project the user is editing.
Usage: python render_tramo.py "<proyecto>" | <draft_content.json> <desde s> <hasta s> <out.mp4>
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copiar_proyecto import D

NAME, A, B, OUT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
d = json.load(open(NAME if os.path.isfile(NAME) else os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
W, H = 540, 960
st = lambda s: s["target_timerange"]["start"] / 1e6
du = lambda s: s["target_timerange"]["duration"] / 1e6
inputs, vf, af = [], [], []
V = sorted(next(t for t in d["tracks"] if t["type"] == "video")["segments"], key=st)
t, k = A, 0
for s in V + [None]:
    a = B if s is None else min(B, max(A, st(s)))  # a black gap never runs past the end of the stretch
    if s is not None and st(s) + du(s) <= A + 0.02:  # less than a frame inside the stretch: skip (ffmpeg -t 0.0003 reads the whole clip)
        continue
    if a > t + 1e-3:  # gap = black screen
        vf.append(f"color=black:s={W}x{H}:r=30,trim=end_frame={round((a - t) * 30)}[v{k}]"); k += 1
    if s is None or st(s) >= B:
        break
    b = min(B, st(s) + du(s))
    m = M[s["material_id"]]
    src = s["source_timerange"]["start"] / 1e6 + (a - st(s)) * (s.get("speed") or 1)
    if m.get("path", "").lower().endswith(".png"):
        inputs += ["-loop", "1", "-t", f"{b - a:.4f}", "-i", m["path"]]
    else:
        inputs += ["-ss", f"{src:.4f}", "-t", f"{b - a:.4f}", "-i", m["path"]]
    n = len([x for x in inputs if x == "-i"]) - 1
    vf.append(f"[{n}:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
              f"setsar=1,trim=end_frame={round((b - a) * 30)},setpts=PTS-STARTPTS[v{k}]"); k += 1  # whole frames: no drift
    t = b
vf.append("".join(f"[v{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0[vout]")
na = 0
for tr in d["tracks"]:
    if tr["type"] != "audio":
        continue
    for s in tr["segments"]:
        a, b = max(A, st(s)), min(B, st(s) + du(s))
        if b - a < 0.02:
            continue
        m = M[s["material_id"]]
        src = s["source_timerange"]["start"] / 1e6 + (a - st(s))
        inputs += ["-ss", f"{src:.4f}", "-t", f"{b - a:.4f}", "-i", m["path"]]
        n = len([x for x in inputs if x == "-i"]) - 1
        af.append(f"[{n}:a:0]aresample=48000,volume={s.get('volume', 1):.3f},adelay={int((a - A) * 1000)}:all=1[a{na}]"); na += 1
af.append("".join(f"[a{i}]" for i in range(na)) + f"amix=inputs={na}:normalize=0:duration=longest,atrim=0:{B - A:.3f}[aout]")
r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(vf + af), "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "160k", OUT],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print(r.stderr[-800:] if r.returncode else f"listo: {OUT} ({B - A:.1f} s, {k} cortes de imagen, {na} audios)")
