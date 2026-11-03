"""Visual lip-sync proof for a generated project: for some camera-B clips, show the B frame next to the mic-camera
frame of the same instant (computed from the voice segment that plays over that clip).

Usage: python check_sync_visual.py "<project>" <workdir with config.json> <out.jpg>
"""
import json, os, shutil, subprocess, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
cfg = json.load(open(os.path.join(sys.argv[2], "config.json"), encoding="utf-8"))
FFMPEG = shutil.which("ffmpeg")
vids = {m["id"]: m for m in d["materials"]["videos"]}
auds = {m["id"]: m for m in d["materials"]["audios"]}
video = d["tracks"][0]["segments"]
voice = next(t for t in d["tracks"] if t["type"] == "audio" and any(auds[s["material_id"]]["name"].endswith("_voz.wav") for s in t["segments"]))["segments"]
mic = os.path.join(cfg["carpeta"], cfg["camara_mic"])
cam_b = os.path.join(cfg["carpeta"], cfg["camara_b"])  # (bug fixed: the B frames used to come from the last material seen)
pairs = []
for v in video:
    m = vids[v["material_id"]]
    if m["material_name"] != cfg["camara_b"]:
        continue
    mid_t = v["target_timerange"]["start"] + v["target_timerange"]["duration"] // 2
    a = next(s for s in voice if s["target_timerange"]["start"] <= mid_t < s["target_timerange"]["start"] + s["target_timerange"]["duration"])
    t_b = (v["source_timerange"]["start"] + mid_t - v["target_timerange"]["start"]) / 1e6
    t_mic = (a["source_timerange"]["start"] + mid_t - a["target_timerange"]["start"]) / 1e6  # voice WAV = mic clock
    pairs.append((t_mic, t_b))
pairs = pairs[:: max(1, len(pairs) // 3)][:3]
cmd, filt = [FFMPEG, "-v", "error", "-y"], []
for k, (tm, tb) in enumerate(pairs):
    cmd += ["-ss", f"{tm:.3f}", "-i", mic, "-ss", f"{tb:.3f}", "-i", cam_b]
    filt += [f"[{2 * k}:v]scale=240:426,setsar=1[a{k}]", f"[{2 * k + 1}:v]scale=240:426,setsar=1[b{k}]"]
stack = "".join(f"[a{k}][b{k}]" for k in range(len(pairs)))
cmd += ["-filter_complex", ";".join(filt) + f";{stack}hstack=inputs={2 * len(pairs)}", "-frames:v", "1", sys.argv[3]]
subprocess.run(cmd, check=True)
print("pares (mic, camB):", [(round(a, 2), round(b, 2)) for a, b in pairs])
