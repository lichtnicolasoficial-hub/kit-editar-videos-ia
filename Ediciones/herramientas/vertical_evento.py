"""Vertical (9:16) highlight clip from LANDSCAPE event footage, as a plan.json for build_draft.py.

Usage: python vertical_evento.py <spec.json> <out_dir>
spec = {"duracion": 15.0, "color_de": "1011", "audio_lufs": -16,
        "cama": [{"clip": "D:/.../C5850.MP4", "in": 3.0}, ...],          # continuous event sound (crossfaded)
        "tomas": [
          {"tipo": "vertical", "clip": "D:/.../0950.MP4", "in": 2.0, "dur": 1.5, "centro": [0.55, 0.45],
           "zoom": [1.0, 1.08], "velocidad": 0.5},                          # one clip filling the frame
                                                                            # (velocidad 0.5 = slow motion, 60p clips)
          {"tipo": "trio", "dur": 2.0, "clips": [{"clip": "...", "in": 1.0}, {...}, {...}]}   # top, middle, bottom
        ]}
- "vertical": the landscape clip is scaled to COVER the 9:16 frame (x3.16 for 16:9) times "zoom" (start, end: slow
  push-in) and moved so "centro" (0..1 from left/top of the source) sits in the middle, never leaving an empty border.
- "trio": three landscape clips stacked edge to edge, each 1080x640 (scale 1.0535 of the fitted width, sides
  trimmed 29 px); the middle one on the main track, the top and bottom ones on overlay tracks (levels 1 and 2, muted).
- the last shot absorbs the rounding so the clip lasts exactly "duracion". Sound: one continuous bed of the event's own
  audio (equal-power crossfades), loudness-normalised; no music and no text (the user adds them).
"""
import json, os, subprocess, sys, wave
import numpy as np

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = os.path.abspath(sys.argv[2])
os.makedirs(OUT, exist_ok=True)
FPS, SR = 30, 48000
CW, CH = 1080, 1920
TOTAL = SPEC.get("duracion", 15.0)
TILE = 640 / (CW * 9 / 16)  # 1.0535: a fitted 16:9 clip is 1080x607.5; three tiles of 640 fill 1920
TILE_Y = 640 / (CH / 2)  # tile centres at +-640 px from the middle, in half-canvas units


def probe(p):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", p],
                                  capture_output=True, text=True).stdout)
    return r["streams"][0]["width"], r["streams"][0]["height"], float(r["format"]["duration"])


def decode(path, t0, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    n = int(round(dur * SR))
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def bed(pieces, total, xf=0.6):
    out, n_xf = np.zeros(0, np.float32), int(xf * SR)
    for pc in pieces:
        avail = probe(pc["clip"])[2] - pc["in"] - 0.05
        need = total - len(out) / SR + (xf if len(out) else 0)
        a = decode(pc["clip"], pc["in"], min(avail, pc.get("dur", avail), need))
        if len(out):
            k = min(n_xf, len(a), len(out))
            ramp = np.linspace(0, np.pi / 2, k, dtype=np.float32)
            out[-k:] = out[-k:] * np.cos(ramp) + a[:k] * np.sin(ramp)
            a = a[k:]
        out = np.concatenate([out, a])
        if len(out) >= total * SR:
            break
    n = int(round(total * SR))
    if len(out) < n:
        sys.exit(f"cama de sonido corta: {len(out) / SR:.1f}s de {total:.1f}s")
    out = out[:n].copy()
    f = int(0.25 * SR)
    out[:f] *= np.linspace(0, 1, f, dtype=np.float32)
    out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    return out


tomas = SPEC["tomas"]
frames_total = round(TOTAL * FPS)
lens = [max(1, round(t["dur"] * FPS)) for t in tomas]
lens[-1] = frames_total - sum(lens[:-1])
if lens[-1] < FPS // 2:
    sys.exit(f"la ultima toma queda en {lens[-1] / FPS:.2f}s; revisa duraciones")
timeline, broll, cursor, dims = [], [], 0, {}
for k, (t, n) in enumerate(zip(tomas, lens)):
    t0_us, t1_us = round(cursor * 1e6 / FPS), round((cursor + n) * 1e6 / FPS)
    dur = n / FPS
    if t.get("tipo", "vertical") == "vertical":
        w, h, _ = dims.setdefault(t["clip"], probe(t["clip"]))
        fit_h = CW * h / w  # height of the clip fitted to the canvas width
        cover = CH / fit_h
        z0, z1 = t.get("zoom", [1.0, 1.0])
        s = cover * min(z0, z1)
        u, v = t.get("centro", [0.5, 0.5])
        x = float(np.clip(-2 * (u - 0.5) * s, -(s - 1), s - 1))  # half-canvas-width units, right = +
        lim_y = (fit_h * s - CH) / CH
        y = float(np.clip((v - 0.5) * fit_h * s / (CH / 2), -lim_y, lim_y))  # half-canvas-height units, up = +
        zoom = ({"kind": "kf", "from": round(cover * z0, 4), "to": round(cover * z1, 4)} if abs(z1 - z0) > 1e-3
                else {"kind": "static", "value": round(cover * z0, 4)})
        main = {"path": t["clip"], "in": t["in"], "zoom": zoom, "x": x, "y": y, "w": w, "h": h,
                "velocidad": t.get("velocidad", 1.0)}
    else:
        top, mid, bot = t["clips"]
        w, h, _ = dims.setdefault(mid["clip"], probe(mid["clip"]))
        main = {"path": mid["clip"], "in": mid["in"], "zoom": {"kind": "static", "value": round(TILE, 4)}, "x": 0.0,
                "y": 0.0, "w": w, "h": h, "velocidad": 1.0}
        for lv, c, py in ((1, top, TILE_Y), (2, bot, -TILE_Y)):
            w, h, _ = dims.setdefault(c["clip"], probe(c["clip"]))
            broll.append({"path": c["clip"], "t": t0_us / 1e6, "dur": (t1_us - t0_us) / 1e6, "src": c["in"], "w": w,
                          "h": h, "escala": round(TILE, 4), "pos": [0.0, round(py, 4)], "nivel": lv})
    timeline.append({"shot": k, "cam": "A", "path": main["path"], "t_start_us": t0_us, "t_dur_us": t1_us - t0_us,
                     "src4225_start": t0_us / 1e6, "src_start_s": main["in"], "zoom": main["zoom"],
                     "x": round(main["x"], 4), "y": round(main["y"], 4), "w": main["w"], "h": main["h"],
                     "velocidad": main["velocidad"], "words": [], "range": k, "contiguous": False,
                     "nota": t.get("nota", "")})
    cursor += n
mix = bed(SPEC["cama"], frames_total / FPS)
raw_wav = os.path.join(OUT, "_cama_cruda.wav")
with wave.open(raw_wav, "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
wav = os.path.join(OUT, "sonido_evento.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw_wav, "-af",
                f"highpass=f=60,loudnorm=I={SPEC.get('audio_lufs', -16)}:TP=-1.5:LRA=11", "-ar", str(SR), wav], check=True)
os.remove(raw_wav)
plan = {"fps": FPS, "total_us": round(frames_total * 1e6 / FPS), "cam_A": timeline[0]["path"], "cam_B": timeline[0]["path"],
        "music": None, "music_duration": 0, "timeline": timeline, "subtitles": [], "emphasis": [], "sfx": [],
        "voice": {"path": wav, "measured_lufs": SPEC.get("audio_lufs", -16), "volume": 1.0, "shift_ms": 0.0},
        "music_segments": [], "music_offset": 0.0, "music_mode": None, "music_fade_out_us": 0, "broll": broll,
        "cierre": None, "lienzo_de": None, "escala_base": 1.0, "color_de": SPEC.get("color_de"), "estilo_subs": None,
        "titulo": None, "color_resaltado": None, "momentos_enfasis": [], "cortes_bruscos": []}
json.dump(plan, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"carpeta": os.path.dirname(timeline[0]["path"]), "camara_mic": timeline[0]["path"], "camara_b": None,
           "formato": "vertical de evento 9:16", "zoom_fijo": False},
          open(os.path.join(OUT, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(tomas)} tomas, {frames_total / FPS:.2f}s, {len(broll)} capas de trio | " +
      " + ".join(f"{t.get('tipo', 'vertical')[0]}{n / FPS:.1f}" for t, n in zip(tomas, lens)))
