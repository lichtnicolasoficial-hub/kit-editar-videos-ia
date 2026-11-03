"""Per-frame image quality of event clips, to pick the best moment(s) of each one (no audio).

Usage: python analisis_cortes.py <clips.json> <out_dir> [workers]
clips.json: a list of file paths, or {"enteros": [...], "cortados": [...]} (cortados go first).
For every clip, at 10 fps on a 480x270 copy:
  sharp  = variance of the Laplacian (focus; compare within the clip)
  bright = mean luma 0-255
  dx, dy = global camera shift vs the previous frame (phase correlation, px of a 240-wide frame)
  act    = mean abs difference after undoing that shift (people moving)
Writes <out_dir>/<name>.json (metrics) and <out_dir>/<name>.jpg (2 fps thumbnails, 320x180, 10 per row).
Skips clips already done. 4K 4:2:2 10-bit h264 (a6700) has no GPU decode (CPU bound, ~1.75x real time in total);
HEVC (CAM2) is decoded and scaled on the GPU (NVDEC).
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

FF = shutil.which("ffmpeg")
W, H = 480, 270
TW, TH, COLS = 320, 180, 10


def shift(a, b, win):
    """Integer translation that maps b onto a (phase correlation)."""
    fa, fb = np.fft.rfft2(a * win), np.fft.rfft2(b * win)
    r = fa * np.conj(fb)
    r /= np.abs(r) + 1e-6
    c = np.fft.irfft2(r, s=a.shape)
    y, x = np.unravel_index(np.argmax(c), c.shape)
    if y > a.shape[0] // 2: y -= a.shape[0]
    if x > a.shape[1] // 2: x -= a.shape[1]
    return int(x), int(y)


def analizar(path, out_dir):
    parts = os.path.splitext(os.path.basename(path))[0].split("_")
    # renamed clips "CAM1-0901_Categoria_..." -> CAM1-0901; raw Sony "20261018_a6700_6278" -> a6700-6278; "C5970" stays
    name = f"{parts[1]}-{parts[2]}" if parts[0].isdigit() and len(parts) >= 3 else parts[0]
    if parts[0] == "DJI" and len(parts) >= 3:  # drone "DJI_20261018160828_0006_D" -> DJI-0006
        name = f"DJI-{parts[2]}"
    js, jp = os.path.join(out_dir, name + ".json"), os.path.join(out_dir, name + ".jpg")
    if os.path.exists(js) and os.path.exists(jp):
        return name, "ya estaba"
    codec = subprocess.run([shutil.which("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=codec_name", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    if codec == "hevc" and __import__("plataforma").CUDA:  # CAM2: NVDEC decodes and scales on the GPU (h264 4:2:2 10-bit of CAM1 cannot)
        cmd = [FF, "-v", "error", "-hwaccel", "cuda", "-hwaccel_output_format", "cuda", "-i", path, "-an", "-vf",
               f"scale_cuda={W}:{H}:format=nv12,hwdownload,format=nv12,fps=10,format=rgb24", "-f", "rawvideo", "-"]
    else:
        cmd = [FF, "-v", "error", "-i", path, "-an", "-vf", f"fps=10,scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    hw, hh = W // 2, H // 2
    win = np.outer(np.hanning(hh), np.hanning(hw)).astype(np.float32)
    rows, thumbs, prev, k = [], [], None, 0
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        g = rgb.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
        lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
        small = g.reshape(hh, 2, hw, 2).mean(axis=(1, 3))
        dx = dy = 0
        act = 0.0
        if prev is not None:
            dx, dy = shift(small, prev, win)
            m = 12  # ignore the borders that the shift brings in
            a = small[m:-m, m:-m]
            b = np.roll(prev, (dy, dx), axis=(0, 1))[m:-m, m:-m]
            act = float(np.abs(a - b).mean())
        rows.append({"t": round(k / 10, 2), "sharp": round(float(lap.var()), 1), "bright": round(float(g.mean()), 1),
                     "dx": dx, "dy": dy, "act": round(act, 2)})
        if k % 5 == 0:
            thumbs.append(Image.fromarray(rgb).resize((TW, TH), Image.BILINEAR))
        prev, k = small, k + 1
    p.wait()
    if not thumbs:
        return name, "sin cuadros"
    nr = (len(thumbs) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TW, nr * TH))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))
    sheet.save(jp, quality=82)
    json.dump({"path": path, "fps": 10, "thumb_fps": 2, "frames": rows}, open(js, "w", encoding="utf-8"))
    return name, f"{len(rows) / 10:.1f} s"


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    os.makedirs(out, exist_ok=True)
    c = json.load(open(src, encoding="utf-8"))
    paths = c if isinstance(c, list) else c.get("cortados", []) + c.get("enteros", [])
    with ProcessPoolExecutor(workers) as ex:
        for i, (name, msg) in enumerate(ex.map(analizar, paths, [out] * len(paths))):
            print(f"{i + 1}/{len(paths)} {name} {msg}", flush=True)
