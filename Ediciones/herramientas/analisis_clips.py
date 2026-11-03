"""Per-second quality of every clip in a folder, to pick the best moments for stories/b-roll.

Usage: python analisis_clips.py <folder> <out.json>
For each clip and each second: sharpness (variance of the Laplacian; low = blurred), camera/scene motion
(mean frame difference at 10 fps; high = shaky or whip pan), and sound level (dB, laughter/speech peaks).
"""
import json, os, shutil, subprocess, sys
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
res = {}
for f in sorted(os.listdir(SRC)):
    if not f.lower().endswith((".mov", ".mp4")):
        continue
    p = os.path.join(SRC, f)
    W, H = 90, 160
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-vf", f"fps=10,scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    W2, H2 = 270, 480
    raw2 = subprocess.run([FF, "-v", "error", "-i", p, "-vf", f"fps=2,scale={W2}:{H2},format=gray", "-f", "rawvideo", "-"],
                          capture_output=True).stdout
    fr2 = np.frombuffer(raw2, np.uint8).reshape(-1, H2, W2).astype(np.float32)
    lap = [float((f2[1:-1, 1:-1] * 4 - f2[:-2, 1:-1] - f2[2:, 1:-1] - f2[1:-1, :-2] - f2[1:-1, 2:]).var()) for f2 in fr2]
    mot = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)) if len(fr) > 1 else np.zeros(1)
    a = subprocess.run([FF, "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    au = np.frombuffer(a, np.float32)
    secs = int(len(fr) / 10)
    rows = []
    for s in range(max(1, secs)):
        m = float(mot[s * 10: s * 10 + 10].mean()) if len(mot) > s * 10 else 0.0
        sh = float(np.mean(lap[s * 2: s * 2 + 2])) if len(lap) > s * 2 else 0.0
        seg = au[s * 8000: (s + 1) * 8000]
        db = float(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)) if len(seg) else -90.0
        rows.append({"s": s, "nitidez": round(sh, 1), "movimiento": round(m, 2), "audio_db": round(db, 1)})
    res[f] = {"dur": round(len(fr) / 10, 1), "seg": rows}
    print(f"{f}: {len(rows)} s | nitidez media {np.mean([r['nitidez'] for r in rows]):.0f} | mov medio {np.mean([r['movimiento'] for r in rows]):.1f}", flush=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=1)
