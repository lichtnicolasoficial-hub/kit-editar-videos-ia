"""Instagram stories (9:16, exact length) from event clips: one plan.json per story, ready for build_draft.py.

Usage: python historias.py <spec.json> <out_dir>
spec = {"carpeta": "...", "duracion": 15.0, "color_de": "1011", "audio_lufs": -20,
        "historias": [{"id": "persona-1", "nombre": "Historia Persona 1", "persona": "Persona",
                       "tomas": [{"clip": "IMG_4431.MOV", "in": 1.0, "dur": 4.0, "zoom": [1.10, 1.20],
                                  "centro": [0.5, 0.42], "nota": "..."}, ...]}]}
- "centro" = where the person is in the source frame (0..1 from left/top); the shot is reframed on it,
  never leaving an empty border. "zoom" = scale at the start and end of the shot (slow push-in).
- The last shot is stretched or trimmed so the story lasts exactly "duracion".
- Natural sound of the dinner: each shot's own audio, 40 ms fades at every cut, loudness-normalised.
  With "cama": [{"clip": "IMG_4409.MOV", "in": 0.0}, ...] (per story or for the whole spec) the sound is instead one
  continuous ambience bed (murmur clips chained with 0.6 s crossfades) -- right for fast cuts of 1-2 s, where
  each shot's own audio would sound chopped.
- "ritmo": "rafaga-12" (per story or for the whole spec; a name in estilo/ritmos_historias.json or a list of seconds)
  gives every shot its "dur" in order, and the story lasts the sum of the rhythm (ritmos.py).
- "audio": false -> no sound at all: no audio track (the clips stay muted in CapCut, their sound can be turned up).
"""
import json, os, shutil, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ritmos

SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
FF = shutil.which("ffmpeg")
FPS, SR = 30, 48000
SRC = SPEC["carpeta"]
TOTAL = SPEC.get("duracion", 15.0)
os.makedirs(OUT, exist_ok=True)


def decode(path, t0, dur):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", path, "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    n = int(round(dur * SR))
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def bed(pieces, total, xf=0.6):
    """Continuous ambience: the pieces one after another with equal-power crossfades, exactly `total` seconds."""
    out = np.zeros(0, np.float32)
    n_xf = int(xf * SR)
    for pc in pieces:
        p = os.path.join(SRC, pc["clip"])
        avail = float(subprocess.run([shutil.which("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                                      "-of", "csv=p=0", p], capture_output=True, text=True).stdout) - pc["in"] - 0.05
        need = total - len(out) / SR + (xf if len(out) else 0)
        a = decode(p, pc["in"], min(avail, pc.get("dur", avail), need))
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
        sys.exit(f"cama de ambiente corta: {len(out) / SR:.1f}s de {total:.1f}s")
    out = out[:n].copy()
    f = int(0.3 * SR)  # soft in/out so the story does not start or stop on a hard edge
    out[:f] *= np.linspace(0, 1, f, dtype=np.float32)
    out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
    return out


for h in SPEC["historias"]:
    tomas = h["tomas"]
    cama = h.get("cama", SPEC.get("cama"))
    sin_audio = h.get("audio", SPEC.get("audio", True)) is False
    frames_total = round((ritmos.aplicar(SPEC, h) or TOTAL) * FPS)
    lens = [max(1, round(t["dur"] * FPS)) for t in tomas]
    lens[-1] = frames_total - sum(lens[:-1])  # the last shot absorbs the rounding so the story is exact
    if lens[-1] < FPS:
        sys.exit(f"{h['id']}: la ultima toma queda en {lens[-1] / FPS:.2f}s; revisa duraciones")
    timeline, audio, cursor = [], [], 0
    for k, (t, n) in enumerate(zip(tomas, lens)):
        path = os.path.join(SRC, t["clip"])
        dur = n / FPS
        z0, z1 = t.get("zoom", [1.0, 1.0])
        u, v = t.get("centro", [0.5, 0.5])
        s = min(z0, z1)  # the offset must keep the frame covered at the smallest scale
        x = float(np.clip(-2 * (u - 0.5) * s, -(s - 1), s - 1))
        y = float(np.clip(2 * (v - 0.5) * s, -(s - 1), s - 1))
        zoom = {"kind": "kf", "from": z0, "to": z1} if abs(z1 - z0) > 1e-3 else {"kind": "static", "value": z0}
        t0_us, t1_us = round(cursor * 1e6 / FPS), round((cursor + n) * 1e6 / FPS)
        timeline.append({"shot": k, "cam": "A", "path": path, "t_start_us": t0_us, "t_dur_us": t1_us - t0_us,
                         "src4225_start": t0_us / 1e6, "src_start_s": t["in"], "zoom": zoom, "x": round(x, 4),
                         "y": round(y, 4), "words": [], "range": k, "contiguous": False, "nota": t.get("nota", "")})
        if not cama and not sin_audio:
            a = decode(path, t["in"], dur)
            f = int(0.04 * SR)
            a[:f] *= np.linspace(0, 1, f, dtype=np.float32)
            a[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
            audio.append(a)
        cursor += n
    if sin_audio:
        mix = None
    else:
        mix = np.concatenate(audio) if not cama else bed(cama, frames_total / FPS)
    if cama and not sin_audio:  # shots marked "sonido": their own sound (laughs, a toast) comes up over the bed
        start = 0
        for t, n in zip(tomas, lens):
            if t.get("sonido"):
                pre = min(0.15, t["in"])
                a0 = int(round((start / FPS - pre) * SR))
                seg = decode(os.path.join(SRC, t["clip"]), t["in"] - pre, n / FPS + pre + 0.15)
                seg = seg[:max(0, min(len(seg), len(mix) - max(a0, 0)))]
                if a0 < 0:
                    seg, a0 = seg[-a0:], 0
                env = np.ones(len(seg), np.float32)
                f = int(0.15 * SR)
                env[:f] = np.linspace(0, 1, f, dtype=np.float32)
                env[-f:] = np.linspace(1, 0, f, dtype=np.float32)
                mix[a0:a0 + len(seg)] = mix[a0:a0 + len(seg)] * (1 - 0.7 * env) + seg * env * t.get("sonido_gain", 1.0)
            start += n
    voice = None
    if mix is not None:
        raw_wav = os.path.join(OUT, f"_{h['id']}_crudo.wav")
        import wave
        with wave.open(raw_wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        wav = os.path.join(OUT, f"{h['id']}_ambiente.wav")
        subprocess.run([FF, "-v", "error", "-y", "-i", raw_wav, "-af",
                        f"highpass=f=70,loudnorm=I={SPEC.get('audio_lufs', -20)}:TP=-2:LRA=11", "-ar", str(SR), wav], check=True)
        os.remove(raw_wav)
        voice = {"path": wav, "measured_lufs": SPEC.get("audio_lufs", -20), "volume": 1.0, "shift_ms": 0.0}
    plan = {
        "fps": FPS, "total_us": round(frames_total * 1e6 / FPS), "cam_A": timeline[0]["path"], "cam_B": timeline[0]["path"],
        "music": None, "music_duration": 0, "timeline": timeline, "subtitles": [], "emphasis": [], "sfx": [],
        "voice": voice,
        "music_segments": [], "music_offset": 0.0, "music_mode": None, "music_fade_out_us": 0, "broll": [],
        "cierre": None, "lienzo_de": None, "escala_base": 1.0, "color_de": SPEC.get("color_de"), "estilo_subs": None,
        "titulo": None, "color_resaltado": None, "momentos_enfasis": [], "cortes_bruscos": [],
        "historia": {"id": h["id"], "nombre": h["nombre"], "persona": h["persona"]},
    }
    d = os.path.join(OUT, h["id"])
    os.makedirs(d, exist_ok=True)
    json.dump(plan, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"carpeta": SRC, "camara_mic": tomas[0]["clip"], "camara_b": None, "formato": f"historia 9:16 · {h['persona']}",
               "zoom_fijo": False}, open(os.path.join(d, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{h['id']}: {len(timeline)} tomas, {frames_total / FPS:.2f}s | " +
          " + ".join(f"{t['clip'][4:8]}@{t['in']:.1f}({n / FPS:.1f}s)" for t, n in zip(tomas, lens)))
