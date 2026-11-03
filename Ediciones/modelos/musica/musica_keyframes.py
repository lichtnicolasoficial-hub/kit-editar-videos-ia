# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Resumen Marca Dia 3 (26-10), INSIDE his project (backup first, CapCut closed): the music as volume keyframes, with
"Dios hace el resto" (Marca) instead of Experience.
User: "en lugar de hacer cortes a la musica no podemos jugar con los keyframes?" and then "pongamos ese entonces y hagamos
los cambios de volumen con keyframes, vamos a manejarlo asi a partir de ahora". para_capcut.py had split Experience into
37 stretches (steps at the duck edges). Now each piece is ONE segment (the bed 0-DIOS_FIN, the finale after it) with
KFTypeVolume keyframes (same format as day 2's aplicar_musica_v5.py, which CapCut reads and rewrites):
- the envelope is the preview's (montar_maqueta.py): every voice dips the song with 0.3 s ramps outside the voice;
  gaps under 0.6 s between voices stay down (no 0.1 s swells between the words of the burst)
- what he changed by hand in the stretches is kept: a stretch whose volume differs from para_capcut's plan
  sets the gain of the dip it sits in (26-10: 0.62 under v2 instead of 0.27)
- the song map (PIEZAS): the bed goes from 78.60 so the band comes back after the stop (132.5-133.7) on the cut to
  the night (55.10); the finale goes from 154.91 so the song sings "Dios hace el resto" (155.3) right after Persona's "Dios"
  and its hit (157.10) lands on the logo (76.93). Both at Experience's loudness (-15.1 vs -15.0 LUFS).
Also writes prueba_musica.wav: what CapCut will play (every audio track with its volumes, keyframes and fades), muxed
over maqueta_v7.mp4 as prueba_musica_opus.mp4.
Proves that video, texts, voices and SFX are identical to the project before writing.
Usage: python musica_keyframes.py [--escribir]   (without it: map, preview, nothing written)"""
import copy, json, os, subprocess, sys, uuid
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
HERR = os.path.join(AQUI, "..", "..", "herramientas")
sys.path.insert(0, HERR)
from copiar_proyecto import D, actualizar, capcut_cerrado

NOMBRE = "Resumen Marca Dia 3"
DIOS = os.path.abspath(os.path.join(AQUI, "..", "..", "dia1", "resumen", "musica", "dios_hace_el_resto.mp3")).replace("\\", "/")
PIEZAS = [{"archivo": DIOS, "src": 78.60, "base": 0.9, "fade_in": 0.8, "fade_out": 0.15},  # 0.8 in: it starts mid-line
          {"archivo": DIOS, "src": 154.91, "base": 1.0, "fade_out": 1.6, "entrada": (0.1, 0.24)}]  # up to full before "Dios"
RAMPA, PUENTE = 0.3, 0.6
US = lambda s: int(round(s * 1e6))
nid = lambda: str(uuid.uuid4()).upper()
d = json.load(open(os.path.join(D, NOMBRE, "draft_content.json"), encoding="utf-8"))
antes = copy.deepcopy(d)
M = json.load(open(os.path.join(AQUI, "montaje_v7.json"), encoding="utf-8"))
MC = json.load(open(os.path.join(AQUI, "montaje_v7_capcut.json"), encoding="utf-8"))
I = {m["id"]: (k, m) for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
ini = lambda s: s["target_timerange"]["start"] / 1e6
fin = lambda s: (s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / 1e6
es_musica = lambda s: "experience" in os.path.basename(I[s["material_id"]][1].get("path", "")).lower()
pistas = [t for t in d["tracks"] if t["type"] == "audio" and any(es_musica(s) for s in t["segments"])]
assert len(pistas) == 1, "la musica esta en varias pistas"
pista = pistas[0]
tramos = sorted(pista["segments"], key=ini)
assert len(tramos) == len(MC["musica"]), f"{len(tramos)} tramos en el proyecto, {len(MC['musica'])} en el plan: ya no es la musica que arme"


def fade(s):
    r = next((r for r in s.get("extra_material_refs", []) if I[r][0] == "audio_fades"), None)
    return I[r][1] if r else None


def duracion(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


# dips: the preview's ones, with his hand changes
zonas = [list(z) for z in sorted(M["duck"])]
for s, p in zip(tramos, MC["musica"]):
    assert abs(ini(s) - p["t"]) < 0.04 and abs(s["source_timerange"]["start"] / 1e6 - p["src"]) < 0.04, f"tramo {ini(s):.2f} movido"
    if abs(s.get("volume", 1.0) - p["vol"]) > 0.005:
        base = next(m["vol"] for m in M["musica"] if m["t"] - 0.04 <= ini(s) < m["hasta"])
        c = (ini(s) + fin(s)) / 2
        for z in zonas:
            if z[0] <= c <= z[1]:
                z[2] = s["volume"] / base
        print(f"tramo {ini(s):.2f}-{fin(s):.2f}: el lo dejo en {s['volume']:.3f} (plan {p['vol']:.3f}) -> se respeta ({s['volume'] / base:.2f} de la base)")
zonas += [[a[1], b[0], max(a[2], b[2])] for a, b in zip(zonas, zonas[1:]) if 0 < b[0] - a[1] < PUENTE]


def envolvente(tt):
    env = np.ones_like(tt)
    for d0, d1, g in zonas:
        r = np.clip(np.minimum((tt - (d0 - RAMPA)) / RAMPA, ((d1 + RAMPA) - tt) / RAMPA), 0, 1)
        env = np.minimum(env, 1 - (1 - g) * r)
    return env


def simplificar(t, v, eps=0.003):
    """Ramer-Douglas-Peucker: the fewest points whose straight lines stay within eps of the envelope."""
    keep = np.zeros(len(t), bool); keep[[0, -1]] = True
    pila = [(0, len(t) - 1)]
    while pila:
        a, b = pila.pop()
        if b - a < 2:
            continue
        lin = v[a] + (v[b] - v[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a])
        k = int(np.argmax(np.abs(v[a + 1:b] - lin)))
        if abs(v[a + 1 + k] - lin[k]) > eps:
            keep[a + 1 + k] = True
            pila += [(a, a + 1 + k), (a + 1 + k, b)]
    return t[keep], v[keep]


nuevos, rango = [], (ini(tramos[0]), max(fin(s) for s in tramos))  # para_capcut dropped a 1-frame stretch at 63.40: joining fills it
for p, cfg in zip(M["musica"], PIEZAS):  # the two pieces: one segment each, the first of its stretches with its refs
    mios = [s for s in tramos if p["t"] - 0.04 <= ini(s) < p["hasta"] - 0.04]
    s = mios[0]
    a, b = ini(mios[0]), fin(mios[-1])
    if not fade(s) and fade(mios[-1]):  # the kept stretch had no fade (finale): it takes the last one's
        s.setdefault("extra_material_refs", []).append(next(r for r in mios[-1]["extra_material_refs"] if I[r][0] == "audio_fades"))
    for x in mios[1:]:
        pista["segments"].remove(x)
    m = I[s["material_id"]][1]  # its own material (build_draft gives each stretch one): now the new song
    dur = duracion(cfg["archivo"])
    assert cfg["src"] + (b - a) <= dur, "pasa del final de la cancion"
    m.update({"path": cfg["archivo"], "name": os.path.basename(cfg["archivo"]), "duration": US(dur), "unique_id": "", "wave_points": []})
    s["target_timerange"] = {"start": US(a), "duration": US(b) - US(a)}
    s["source_timerange"] = {"start": US(cfg["src"]), "duration": US(b) - US(a)}
    fade(s).update({"fade_in_duration": US(cfg.get("fade_in", 0)), "fade_out_duration": US(cfg.get("fade_out", 0))})
    tt = np.append(np.arange(a, b, 0.001), b)
    if "entrada" in cfg:
        g0, rt = cfg["entrada"]
        env = np.clip(g0 + (1 - g0) * (tt - a) / rt, g0, 1)
    else:
        env = envolvente(tt)
    kt, kv = simplificar(tt, cfg["base"] * env)
    s["common_keyframes"] = [k for k in s.get("common_keyframes", []) if k.get("property_type") != "KFTypeVolume"]
    s["common_keyframes"].append({"id": nid(), "material_id": "", "property_type": "KFTypeVolume", "keyframe_list": [
        {"id": nid(), "curveType": "Line", "time_offset": US(cfg["src"] + t - a), "left_control": {"x": 0.0, "y": 0.0},
         "right_control": {"x": 0.0, "y": 0.0}, "values": [round(float(v), 4)], "string_value": "", "graphID": ""} for t, v in zip(kt, kv)]})
    s["volume"] = 1.0
    nuevos.append(s)
    print(f"{a:6.2f}-{b:6.2f}  {m['name']} desde {cfg['src']:.2f}: {len(mios)} tramos -> 1 segmento, {len(kt)} keyframes "
          f"{kv.min():.2f}-{kv.max():.2f}, fundidos {cfg.get('fade_in', 0)}/{cfg.get('fade_out', 0)} s")

assert abs(ini(nuevos[0]) - rango[0]) < 1e-3 and abs(fin(nuevos[-1]) - rango[1]) < 1e-3 and abs(fin(nuevos[0]) - ini(nuevos[1])) < 1e-3
otras = lambda x: json.dumps([t for t in x["tracks"] if t.get("id") != pista.get("id")], sort_keys=True)
assert otras(antes) == otras(d), "algo fuera de la musica cambio"

# what CapCut will play: every audio segment with its volume, volume keyframes and fades
SR = 48000
mix = np.zeros((int(d["duration"] / 1e6 * SR) + SR, 2), np.float32)
cache = {}
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        path = I[s["material_id"]][1]["path"]
        if path not in cache:
            cache[path] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-ac", "2", "-ar", str(SR),
                                                        "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
        a0, n = int(ini(s) * SR), int((fin(s) - ini(s)) * SR)
        x = cache[path][int(s["source_timerange"]["start"] / 1e6 * SR):][:n].copy()
        g = np.full(len(x), s.get("volume", 1.0), np.float32)
        kf = next((k["keyframe_list"] for k in s.get("common_keyframes", []) if k["property_type"] == "KFTypeVolume"), None)
        if kf:
            g *= np.interp(s["source_timerange"]["start"] / 1e6 + np.arange(len(x)) / SR,  # time_offset is in source time
                           [k["time_offset"] / 1e6 for k in kf], [k["values"][0] for k in kf])
        f = fade(s) or {}
        fi, fo = int(f.get("fade_in_duration", 0) / 1e6 * SR), int(f.get("fade_out_duration", 0) / 1e6 * SR)
        if fi: g[:fi] *= np.linspace(0, 1, len(g[:fi]))
        if fo: g[-fo:] *= np.linspace(1, 0, len(g[-fo:]))
        mix[a0:a0 + len(x)] += x * g[:, None]
mix = mix[:int(d["duration"] / 1e6 * SR)]
print(f"pico de la mezcla {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
mix /= max(1.0, float(np.abs(mix).max()) / 0.95)
wav, mp4 = os.path.join(AQUI, "prueba_musica.wav"), os.path.join(AQUI, "prueba_musica_opus.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=mix.tobytes(), check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AQUI, "maqueta_v7.mp4"), "-i", wav, "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "libopus", "-b:a", "192k", "-shortest", mp4], check=True)
print("vista previa:", mp4)
if "--escribir" not in sys.argv:
    sys.exit("prueba ok, el proyecto no se toco")

capcut_cerrado()
bk = actualizar(NOMBRE, d)
meta_p = os.path.join(D, NOMBRE, "draft_meta_info.json")  # the song in his media panel, next to Experience
meta = json.load(open(meta_p, encoding="utf-8"))
for lista in (x["value"] for x in meta["draft_materials"] if isinstance(x.get("value"), list)):
    modelo = next((e for e in lista if "experience" in e.get("file_Path", "")), None)
    if modelo and DIOS not in {e["file_Path"] for e in lista}:
        dur = US(duracion(DIOS))
        lista.append(dict(modelo, id=str(uuid.uuid4()), file_Path=DIOS, extra_info=os.path.basename(DIOS), duration=dur,
                          roughcut_time_range={"duration": dur, "start": 0}))
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"escrito en {NOMBRE} | respaldo: {bk}")
subprocess.run([sys.executable, os.path.join(HERR, "validate_draft.py"), NOMBRE], cwd=HERR)
