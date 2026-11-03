"""Join the plans of a video recorded in several clips (Persona's video 2: IMG_4339 + IMG_4340) into one timeline.

Usage: python unir_planes.py <workdir de salida> <workdir parte 1> <workdir parte 2> [...] [--musica "<mp3>" <inicio_s> <lufs>]
Each part is planned on its own with plan_edit.py (its own config/keep). The joined plan keeps each clip's camera file
("path") and processed voice ("voz") per timeline entry, shifts the second part's clips and subtitles after the first,
and (optional) lays one song under the whole video from <inicio_s>, at <lufs> effective loudness (2 s fade-out).
Then: subtitulos_mixtos.py / preview_mixtos.py / build_draft.py on the output workdir.
"""
import json, os, re, subprocess, sys

args = sys.argv[1:]
mus = None
if "--musica" in args:
    i = args.index("--musica")
    mus = (args[i + 1], float(args[i + 2]), float(args[i + 3]))
    args = args[:i]
OUT, parts = os.path.abspath(args[0]), [os.path.abspath(a) for a in args[1:]]
os.makedirs(OUT, exist_ok=True)
plans = [json.load(open(os.path.join(p, "plan.json"), encoding="utf-8-sig")) for p in parts]
merged = json.loads(json.dumps(plans[0]))
merged["timeline"], merged["subtitles"] = [], []
off = 0
for p in plans:
    for c in p["timeline"]:
        c = dict(c, path=c.get("path") or p["cam_A"], voz=c.get("voz") or p["voice"]["path"])
        c["t_start_us"] += off
        merged["timeline"].append(c)
    for s in p["subtitles"]:
        s = dict(s, start=s["start"] + off / 1e6, end=s["end"] + off / 1e6,
                 words=[[w[0], w[1] + off / 1e6, w[2] + off / 1e6] for w in s["words"]])
        merged["subtitles"].append(s)
    off += p["total_us"]
merged["total_us"] = off
merged["partes"] = parts
merged.pop("color", None)
if mus:
    path, start, target = mus
    tot = off / 1e6
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start}", "-t", f"{tot:.2f}", "-i", path,
                          "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    lu = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    vol = round(10 ** ((target - lu) / 20), 3)
    merged["music"] = path
    merged["music_segments"] = [{"t_start": 0, "t_end": tot, "src_start": start, "measured_lufs": lu, "volume": vol}]
    merged["music_fade_out_us"] = 2_000_000
    print(f"musica desde {start}s: {lu:.1f} LUFS -> volumen x{vol} (objetivo {target} LUFS)")
json.dump(merged, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(parts)} partes -> {off / 1e6:.1f}s, {len(merged['timeline'])} clips, {len(merged['subtitles'])} subtitulos -> {OUT}")
