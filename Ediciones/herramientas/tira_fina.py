"""Contact pages of clips at a fixed step, big enough to judge expressions, labelled with the real source time.

Usage: python tira_fina.py <folder> <out_prefix> <step_s> 4408 4413:0-3 ...
Each clip starts a new row block (8 frames per row, 180x320); pages hold up to 6 rows -> <out_prefix>_1.jpg, _2.jpg ...
"""
import os, shutil, subprocess, sys, tempfile

SRC, OUT, STEP, ITEMS = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4:]
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
FONT = __import__("plataforma").FUENTE_FFMPEG
W, H, COLS, ROWS_PAGE = 180, 320, 8, 6
tmp = tempfile.mkdtemp()
rows = []  # (image path, label)
for it in ITEMS:
    name, _, rng = it.partition(":")
    p = os.path.join(SRC, name if "." in name else f"IMG_{name}.MOV")  # a full file name or an IMG number
    name = os.path.splitext(name)[0].replace("IMG_", "")[-8:]
    dur = float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                               capture_output=True, text=True).stdout.strip())
    t0, t1 = (float(x) for x in rng.split("-")) if rng else (0.0, dur)
    t1 = min(t1, dur - 0.05)
    times = []
    t = t0
    while t <= t1 + 1e-6:
        times.append(round(t, 2)); t += STEP
    for r in range(0, len(times), COLS):
        chunk = times[r:r + COLS]
        o = os.path.join(tmp, f"{len(rows):03d}.jpg")
        # one input per frame (fast seek), then hstack
        cmd = [FF, "-v", "error", "-y"]
        for tt in chunk:
            cmd += ["-ss", f"{tt:.2f}", "-i", p]
        fl = []
        for i, tt in enumerate(chunk):
            fl.append(f"[{i}:v]trim=end_frame=1,scale={W}:{H},drawtext=fontfile='{FONT}':text='{name} {tt:.1f}':"
                      f"x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6[f{i}]")
        pad = COLS - len(chunk)
        fl.append("".join(f"[f{i}]" for i in range(len(chunk))) +
                  (f"hstack=inputs={len(chunk)}" if len(chunk) > 1 else "null") +
                  (f",pad={W * COLS}:{H}:0:0:black" if pad else "") + "[o]")
        cmd += ["-filter_complex", ";".join(fl), "-map", "[o]", "-frames:v", "1", "-q:v", "4", o]
        subprocess.run(cmd, check=True)
        rows.append(o)
pages = [rows[i:i + ROWS_PAGE] for i in range(0, len(rows), ROWS_PAGE)]
for k, pg in enumerate(pages, 1):
    out = f"{OUT}_{k}.jpg"
    cmd = [FF, "-v", "error", "-y"]
    for r in pg:
        cmd += ["-i", r]
    cmd += ["-filter_complex", "".join(f"[{i}]" for i in range(len(pg))) + (f"vstack=inputs={len(pg)}" if len(pg) > 1 else "null"),
            "-q:v", "4", out]
    subprocess.run(cmd, check=True)
    print(out)
shutil.rmtree(tmp, ignore_errors=True)
