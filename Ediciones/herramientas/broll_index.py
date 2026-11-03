"""Index a b-roll folder: probe every clip and build numbered contact sheets so each clip can be tagged by eye.

Usage: python broll_index.py <folder> <out_dir>
Writes <out_dir>/broll_index.json (n, path, duration, size) and <out_dir>/hoja_XX.jpg (30 thumbnails each).
"""
import glob, json, os, shutil, subprocess, sys

FFMPEG, FFPROBE = shutil.which("ffmpeg"), shutil.which("ffprobe")
folder, out = sys.argv[1], sys.argv[2]
thumbs = os.path.join(out, "_thumbs")
os.makedirs(thumbs, exist_ok=True)
files = sorted(f for f in glob.glob(os.path.join(folder, "**", "*"), recursive=True) if os.path.splitext(f)[1].lower() in (".mp4", ".mov"))
FONT = __import__("plataforma").FUENTE_FFMPEG
index = []
for n, f in enumerate(files, 1):
    info = json.loads(subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", f],
                                     capture_output=True, text=True).stdout or "{}")
    st = (info.get("streams") or [{}])[0]
    w, h = st.get("width", 0), st.get("height", 0)
    rot = next((abs(int(sd.get("rotation", 0))) for sd in st.get("side_data_list", []) if "rotation" in sd), 0)
    if rot in (90, 270):
        w, h = h, w
    dur = float((info.get("format") or {}).get("duration", 0) or 0)
    index.append({"n": n, "path": f, "dur": round(dur, 2), "w": w, "h": h})
    subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{dur * 0.4:.2f}", "-i", f, "-frames:v", "1", "-vf",
                    f"scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2,"
                    f"drawtext=fontfile='{FONT}':text='{n}':x=8:y=8:fontsize=34:fontcolor=yellow:box=1:boxcolor=black@0.7",
                    os.path.join(thumbs, f"t_{n:03d}.jpg")])
json.dump(index, open(os.path.join(out, "broll_index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
per = 30
for s in range(0, len(index), per):
    batch = index[s:s + per]
    # xstack with one input per thumbnail (the tile filter kept only the last 30 frames of the sequence)
    cmd = [FFMPEG, "-v", "error", "-y"]
    for it in batch:
        cmd += ["-i", os.path.join(thumbs, f"t_{it['n']:03d}.jpg")]
    layout = "|".join(f"{(k % 6) * 304}_{(k // 6) * 304}" for k in range(len(batch)))
    cmd += ["-filter_complex", f"xstack=inputs={len(batch)}:layout={layout}:fill=white" if len(batch) > 1 else "null",
            "-frames:v", "1", os.path.join(out, f"hoja_{s // per + 1:02d}.jpg")]
    subprocess.run(cmd)
print(f"{len(index)} clips indexados -> {out}")
