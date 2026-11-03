"""Quick preview of a Persona-style plan: cuts with the slow zoom of each clip + subtitles drawn with her fonts (Montserrat
Light/Bold, serif italic, Bebas) as PNG overlays, 540x960, the camera's audio.
Usage: python preview_mixtos.py <workdir> [<plan file>=plan.json] [<out>=preview.mp4]
(a project edited in CapCut: plan_desde_draft.py "<project>" <workdir> first, then plan_draft.json here)"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import texto_capcut as TC

W = os.path.abspath(sys.argv[1])
plan = json.load(open(os.path.join(W, sys.argv[2] if len(sys.argv) > 2 else "plan.json"), encoding="utf-8"))
OUT_NAME = sys.argv[3] if len(sys.argv) > 3 else "preview.mp4"
FF = shutil.which("ffmpeg")
PW, PH, FPS = 540, 960, 30
FX = TC.FX
SUB = plan.get("estilo_subs") or {}
tmp = os.path.join(W, "_subs_png")
os.makedirs(tmp, exist_ok=True)


def render(s, k):
    """One transparent canvas-size PNG with the subtitle, run by run, lines centred. Sizes as CapCut draws them
    (texto_capcut: every font sized by its line height), synthetic italic leaning from the baseline."""
    esc = s.get("escala") or SUB.get("escala", 1.5)
    yc = PH / 2 - s.get("y", SUB.get("y", 0.0)) * PH / 2
    lines = [[]]
    for r in s["runs"]:
        seg = s["text"][r["a"]:r["b"]]
        size = r.get("size") or TC.tamano_run(r["estilo"], seg, s.get("gancho"))
        for j, p in enumerate(seg.split("\n")):
            if j:
                lines.append([])
            if p:
                lines[-1].append([p, r["estilo"], size])
    for ln in lines:  # spaces at the edges of a line take no room
        if ln:
            ln[0][0] = ln[0][0].lstrip()
            ln[-1][0] = ln[-1][0].rstrip()
    img = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    rows = []
    for ln in lines:
        row = []
        for p, est, size in ln:
            path = os.path.join(FX, TC.ESTILOS[est][0])
            f = ImageFont.truetype(path, max(1, round(TC.em_px(path, size, esc, PW))))
            a_, d_ = f.getmetrics()
            row.append((p, f, TC.ESTILOS[est][2], a_, d_))
        rows.append(row)
    heights = [max((a_ + d_ for *_, a_, d_ in r), default=0) for r in rows]
    y = yc - sum(heights) / 2
    for row, h in zip(rows, heights):
        asc = max((a_ for *_, a_, _ in row), default=0)
        widths = [f.getlength(p) for p, f, *_ in row]
        x = PW / 2 - sum(widths) / 2
        for (p, f, ital, a_, d_), w in zip(row, widths):
            pad = round(f.size * 0.4)
            tile = Image.new("RGBA", (round(w) + 2 * pad, a_ + d_ + 2), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((pad, a_), p, font=f, fill="white", anchor="ls")
            if ital:  # CapCut's synthetic italic: lean right above the baseline
                tile = tile.transform(tile.size, Image.AFFINE, (1, 0.2, -0.2 * a_, 0, 1, 0), Image.BICUBIC)
            img.alpha_composite(tile, (round(x - pad), round(y + asc - a_)))
            x += w
        y += h
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sa = (plan.get("sombra_subtitulos") or {}).get("alpha", 0.4)
    shadow.putalpha(img.getchannel("A").point(lambda a: int(a * sa)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(2))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (2, 2))
    out.alpha_composite(img)
    p = os.path.join(tmp, f"{k:03d}.png")
    out.save(p)
    return p


import color_adaptativo as CA  # HDR clips through the tone map + an approximation of the user's grade
_G = CA.cargar()
GRADE_VF = ("," + CA.ffmpeg_vf(plan.get("color") or CA.valores_para(plan, _G), _G)) if _G and not plan.get("sin_color") else ""
cmd, fl, n = [FF, "-v", "error", "-y"], [], 0
for c in plan["timeline"]:
    d = c["t_dur_us"] / 1e6
    z = c["zoom"]
    z0, z1 = (z.get("from", z.get("value", 1.0)), z.get("to", z.get("value", 1.0)))
    nf = max(1, round(d * FPS))
    # stage 1: one small clip at a time (25 4K HDR decoders in one graph ran Windows out of memory / stack)
    part = os.path.join(tmp, f"clip_{n:03d}.mp4")
    src = c.get("path") or plan["cam_A"]  # a video recorded in two clips (unir_planes.py)
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{c['src_start_s']:.3f}", "-t", f"{d + 0.05:.3f}", "-i", src,
                    "-vf", f"{CA.vf_entrada(src)}fps={FPS},scale=1080:1920,setsar=1,trim=duration={d:.4f},setpts=PTS-STARTPTS,"
                           f"zoompan=z='{z0}+({z1}-{z0})*on/{nf}':d=1:s={PW}x{PH}:fps={FPS}:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'{GRADE_VF}",
                    "-af", f"atrim=duration={d:.4f},asetpts=PTS-STARTPTS", "-t", f"{d:.4f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000",
                    "-ac", "2", part], check=True)
    n += 1
# stage 2: join the clips
lst = os.path.join(tmp, "lista.txt")
open(lst, "w", encoding="utf-8").write("".join(f"file '{os.path.join(tmp, f'clip_{i:03d}.mp4')}'\n".replace("\\", "/") for i in range(n)))
base = os.path.join(tmp, "base.mp4")
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base], check=True)
# stage 3: images and subtitles over the joined video
cmd, fl, n = [FF, "-v", "error", "-y", "-i", base], [], 1
fl.append("[0:v]null[base]")
last = "[base]"
# collage images (collage.py): lower levels first so the later cards and the wide stills sit on top
for k, im in enumerate(sorted(plan.get("imagenes") or [], key=lambda x: (x.get("nivel", 0), x["t"]))):
    iw, ih = im["w"], im["h"]
    if iw / ih >= PW / PH:
        dw = round(im["escala"] * PW); dh = round(dw * ih / iw)
    else:
        dh = round(im["escala"] * PH); dw = round(dh * iw / ih)
    x = round(PW / 2 + im.get("x", 0) * PW / 2 - dw / 2)
    y = round(PH / 2 - im["y"] * PH / 2 - dh / 2)
    cmd += ["-loop", "1", "-t", f"{plan['total_us'] / 1e6:.2f}", "-i", im["path"]]
    fl.append(f"[{n}:v]scale={dw}:{dh}[im{k}]")
    fl.append(f"{last}[im{k}]overlay=x={x}:y={y}:enable='between(t,{im['t']:.3f},{im['t'] + im['dur'] - 0.001:.3f})'[io{k}]")
    last, n = f"[io{k}]", n + 1
for k, s in enumerate(plan["subtitles"]):
    cmd += ["-i", render(s, k)]
    fl.append(f"{last}[{n}:v]overlay=0:0:enable='between(t,{s['start']:.3f},{s['end'] - 0.001:.3f})'[o{k}]")
    last, n = f"[o{k}]", n + 1
aud = "0:a"
if plan.get("music") and plan.get("music_segments"):  # the song under the voice, same parts, volumes and fade as in CapCut
    tot = plan["total_us"] / 1e6
    for j, s in enumerate(plan["music_segments"]):
        d = min(s["t_end"], tot) - s["t_start"]
        cmd += ["-ss", f"{s['src_start']:.3f}", "-t", f"{d:.3f}", "-i", plan["music"]]
        fl.append(f"[{n}:a]volume={s['volume']},adelay={round(s['t_start'] * 1000)}|{round(s['t_start'] * 1000)}[m{j}]")
        n += 1
    k = len(plan["music_segments"])
    fade = plan.get("music_fade_out_us", 2_000_000) / 1e6
    fl.append("".join(f"[m{j}]" for j in range(k)) + f"amix=inputs={k}:normalize=0,afade=t=out:st={tot - fade:.2f}:d={fade:.2f}[mus]")
    fl.append("[0:a][mus]amix=inputs=2:normalize=0[mix]")
    aud = "[mix]"
out = os.path.join(W, OUT_NAME)
fscript = os.path.join(tmp, "filtro.txt")  # long collages overflow the Windows command line: the graph goes in a file
open(fscript, "w", encoding="utf-8").write(";\n".join(fl))
# ffmpeg 9: "-/option file" reads the option's value from the file
subprocess.run(cmd + ["-/filter_complex", fscript, "-map", last, "-map", aud, "-t", f"{plan['total_us'] / 1e6:.3f}",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                      "-movflags", "+faststart", out], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(out)
