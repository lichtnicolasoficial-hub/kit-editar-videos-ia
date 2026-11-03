"""Quick preview of a plan with keyword images over the head: cuts from camera A + images + subtitles (approximate
CapCut text size), 540x960, the camera's own audio. Usage: python preview_imagenes.py <workdir> [plan.json]"""
import json, os, shutil, subprocess, sys

W = os.path.abspath(sys.argv[1])
plan = json.load(open(os.path.join(W, sys.argv[2] if len(sys.argv) > 2 else "plan.json"), encoding="utf-8"))
FF = shutil.which("ffmpeg")
PW, PH = 540, 960
FONT = (__import__("plataforma").APPDATA.replace("\\", "/") + "/CapCut/User Data/Cache/effect/7540633113777540353/"
        "22fcff44f7c0042554e0352f76f7111e/font.ttf").replace(":", "\\:")  # any user's CapCut cache, colon escaped for drawtext
SUB = plan.get("estilo_subs") or {}
import color_adaptativo as CA  # HDR clips through the tone map + an approximation of the user's grade
_G = CA.cargar()
GRADE_VF = ("," + CA.ffmpeg_vf(plan.get("color") or CA.valores_para(plan, _G), _G)) if _G and not plan.get("sin_color") else ""
cmd, fl, n = [FF, "-v", "error", "-y"], [], 0
for c in plan["timeline"]:
    d = c["t_dur_us"] / 1e6
    cmd += ["-ss", f"{c['src_start_s']:.3f}", "-t", f"{d + 0.05:.3f}", "-i", plan["cam_A"]]
    fl.append(f"[{n}:v]{CA.vf_entrada(plan['cam_A'])}scale={PW}:{PH},setsar=1,fps=30,trim=duration={d:.4f},setpts=PTS-STARTPTS{GRADE_VF}[v{n}];"
              f"[{n}:a]atrim=duration={d:.4f},asetpts=PTS-STARTPTS[a{n}]")
    n += 1
fl.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[base][aud]")
last = "[base]"
for k, im in enumerate(plan.get("imagenes", [])):
    iw, ih = im.get("w", im["lado"]), im.get("h", im["lado"])
    if iw / ih >= PW / PH:  # fit to width, as CapCut does
        dw = round(im["escala"] * PW)
        dh = round(dw * ih / iw)
    else:
        dh = round(im["escala"] * PH)
        dw = round(dh * iw / ih)
    x = round(PW / 2 + im.get("x", 0) * PW / 2 - dw / 2)
    y = round(PH / 2 - im["y"] * PH / 2 - dh / 2)
    cmd += ["-loop", "1", "-t", f"{plan['total_us'] / 1e6:.2f}", "-i", im["path"]]
    fl.append(f"[{n}:v]scale={dw}:{dh}[im{k}]")
    fl.append(f"{last}[im{k}]overlay=x={x}:y={y}:enable='between(t,{im['t']:.3f},{im['t'] + im['dur'] - 0.001:.3f})'[o{k}]")
    last, n = f"[o{k}]", n + 1
size = round(0.0498 * PW * SUB.get("escala", 1.45) * 0.62)  # this font renders ~0.62 of the caps font's size
yc = PH / 2 - SUB.get("y", 0.0) * PH / 2
draws = []
for s in plan["subtitles"]:
    t = s["text"].replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%")
    draws.append(f"drawtext=fontfile='{FONT}':text='{t}':fontsize={size}:fontcolor=white:shadowcolor=black@0.4:"
                 f"shadowx=2:shadowy=2:x=(w-tw)/2:y={yc:.0f}-th/2:enable='between(t,{s['start']:.3f},{s['end'] - 0.001:.3f})'")
fl.append(f"{last}{','.join(draws) or 'null'}[v]")
aud = "[aud]"
if plan.get("music") and plan.get("music_segments"):  # the song under the voice, same parts and volumes as in CapCut
    cmd += ["-i", plan["music"]]
    for j, s in enumerate(plan["music_segments"]):
        d = s["t_end"] - s["t_start"]
        fl.append(f"[{n}:a]atrim=start={s['src_start']:.3f}:duration={d:.3f},asetpts=PTS-STARTPTS,volume={s['volume']},"
                  f"adelay={round(s['t_start'] * 1000)}|{round(s['t_start'] * 1000)}[m{j}]")
    k = len(plan["music_segments"])
    fade = plan.get("music_fade_out_us", 2_000_000) / 1e6
    tot = plan["total_us"] / 1e6
    fl.append("".join(f"[m{j}]" for j in range(k)) + f"amix=inputs={k}:normalize=0,afade=t=out:st={tot - fade:.2f}:d={fade:.2f}[mus]")
    fl.append("[aud][mus]amix=inputs=2:normalize=0[mix]")
    aud = "[mix]"
out = os.path.join(W, "preview.mp4")
# the graph goes in a file ("-/filter_complex"): a 70 s reel with 100+ subtitles passes Windows' 32k command-line limit
graph = os.path.join(W, "_preview_filtro.txt")
open(graph, "w", encoding="utf-8").write(";".join(fl))
subprocess.run(cmd + ["-/filter_complex", graph, "-map", "[v]", "-map", aud, "-t", f"{plan['total_us'] / 1e6:.3f}",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                      "-movflags", "+faststart", out], check=True)
print(out)
