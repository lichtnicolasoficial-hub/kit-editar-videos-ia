"""Quick review video of a story plan (cuts, framing and sound as in CapCut; without the CapCut colour grade).

Usage: python preview_historia.py <plan.json> <out.mp4> [width]
"""
import json, shutil, subprocess, sys

plan = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 720
H = W * 16 // 9
FF = shutil.which("ffmpeg")
cmd, fl = [FF, "-v", "error", "-y"], []
for i, c in enumerate(plan["timeline"]):
    dur = c["t_dur_us"] / 1e6
    cmd += ["-ss", f"{c['src_start_s']:.3f}", "-t", f"{dur + 0.1:.3f}", "-i", c["path"]]
    z = c["zoom"]["value"] if c["zoom"]["kind"] == "static" else (c["zoom"]["from"] + c["zoom"]["to"]) / 2
    # x/y are CapCut offsets in half-canvas units (x right, y up) applied after scaling by z
    crop = (f"crop=iw/{z:.4f}:ih/{z:.4f}:(iw-iw/{z:.4f})/2-({c['x']:.4f})*iw/(2*{z:.4f}):"
            f"(ih-ih/{z:.4f})/2+({c['y']:.4f})*ih/(2*{z:.4f}),") if abs(z - 1) > 1e-3 else ""
    fl.append(f"[{i}:v]{crop}scale={W}:{H},setsar=1,fps=30,trim=duration={dur:.4f},setpts=PTS-STARTPTS[v{i}]")
n = len(plan["timeline"])
fl.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
audio = []
if plan.get("voice"):  # a story with "audio": false has no sound
    cmd += ["-i", plan["voice"]["path"]]
    audio = ["-map", f"{n}:a", "-c:a", "aac", "-b:a", "160k", "-shortest"]
cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-c:v", "libx264", "-crf", "21", "-preset", "veryfast",
        "-pix_fmt", "yuv420p"] + audio + ["-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print(OUT)
