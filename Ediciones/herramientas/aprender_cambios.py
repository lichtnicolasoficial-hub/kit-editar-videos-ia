"""What did the user change by hand in CapCut after a project was generated? (to learn from their corrections)

Usage: python aprender_cambios.py <workdir> "<project name>"
Compares the project as it is now with the plan it was built from: clips (cut points, cameras, zoom),
subtitles (text, timing, size), voice/music/SFX levels and anything added or removed.
"""
import json, os, sys
from collections import Counter

W, NAME = sys.argv[1], sys.argv[2]
D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
plan = json.load(open(os.path.join(W, "plan.json"), encoding="utf-8"))
M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
out = []

vid = next(t for t in d["tracks"] if t["type"] == "video")["segments"]
tl = plan["timeline"]
if len(vid) != len(tl) or abs(d["duration"] / 1e6 - plan["total_us"] / 1e6) > 0.04:
    out.append(f"VIDEO: {len(tl)} clips / {plan['total_us'] / 1e6:.2f}s en el plan -> {len(vid)} clips / {d['duration'] / 1e6:.2f}s ahora")
for k, (s, c) in enumerate(zip(vid, tl)):
    a = s["source_timerange"]["start"] / 1e6
    da, dc = s["target_timerange"]["duration"] / 1e6, c["t_dur_us"] / 1e6
    if abs(a - c["src_start_s"]) > 0.02 or abs(da - dc) > 0.02:
        out.append(f"  clip {k + 1}: inicio {c['src_start_s']:.2f}->{a:.2f}s, dura {dc:.2f}->{da:.2f}s  '{' '.join(w['w'] for w in c['words'])[:40]}'")
    sc = (s.get("clip") or {}).get("scale", {}).get("x")
    kfs = len((s.get("common_keyframes") or [{}])[0].get("keyframe_list", [])) if s.get("common_keyframes") else 0
    if s.get("volume", 0) > 0.001:
        out.append(f"  clip {k + 1}: subió el volumen del audio de cámara a {s['volume']:.2f}")

texts = [(s, M.get(s["material_id"], {})) for t in d["tracks"] if t["type"] == "text" for s in t["segments"]]
now = [json.loads(m.get("content", "{}")).get("text", "") for _, m in texts]
was = [ch["text"] for ch in plan["subtitles"]] + [e["text"] for e in plan.get("emphasis", [])]
if Counter(now) != Counter(was):
    gone, new = Counter(was) - Counter(now), Counter(now) - Counter(was)
    if gone:
        out.append("TEXTOS quitados/cambiados: " + " | ".join(gone.elements()))
    if new:
        out.append("TEXTOS nuevos/editados: " + " | ".join(new.elements()))
scales = Counter(round((s.get("clip") or {}).get("scale", {}).get("x", 0), 2) for s, _ in texts)
out.append(f"tamaños de texto ahora: {dict(scales.most_common(4))}")

for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        m = M.get(s["material_id"], {})
        name = m.get("name", "")
        if name.endswith("_voz.wav") and abs(s.get("volume", 1) - plan["voice"]["volume"]) > 0.01:
            out.append(f"VOZ: volumen {plan['voice']['volume']} -> {s['volume']:.2f}")
            break
music = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
         if plan.get("music") and os.path.basename(M.get(s["material_id"], {}).get("path", "")) == os.path.basename(plan["music"])]
mv = [round(s.get("volume", 0), 3) for s in music]
pv = [m["volume"] for m in plan.get("music_segments", [])]
if mv != pv:
    out.append(f"MUSICA: volúmenes {pv} -> {mv}" + ("" if music else " (quitada o cambiada)"))
sfx_now = Counter(M.get(s["material_id"], {}).get("name", "") for t in d["tracks"] if t["type"] == "audio" for s in t["segments"])
sfx_plan = Counter(s["name"] for s in plan["sfx"])
for name, n in sfx_plan.items():
    if sfx_now.get(name, 0) < n:
        out.append(f"SFX quitado: {name}")
known = set(sfx_plan) | {os.path.basename(plan["voice"]["path"]), os.path.basename(plan.get("music") or "")}
extra = [n for n in sfx_now if n not in known and not n.endswith("_voz.wav") and n != os.path.basename(plan.get("music") or "")]
if extra:
    out.append("AUDIO añadido: " + ", ".join(extra))
other = Counter(t["type"] for t in d["tracks"])
out.append(f"pistas ahora: {dict(other)} | efectos/filtros: {len(d['materials'].get('effects', []))}/{len(d['materials'].get('filters', []))}")
print(f"== {NAME}")
print("\n".join(out) if out else "sin cambios")
