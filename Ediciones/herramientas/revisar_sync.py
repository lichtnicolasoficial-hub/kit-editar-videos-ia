"""Lip sync of a CapCut project, segment by segment: is each piece of voice playing the same source moment as the
picture above it? Works with any number of clips/voice files (video in two clips, hand edits, retocar_proyecto.py).

Usage: python revisar_sync.py "<project>" ["<project>" ...]
For every voice segment (audio material *_voz.wav) it finds the video under it and prints the offset
(voice source time - video source time at the same timeline instant): 0 ms = in sync; > 40 ms is visible on lips.
It also lists video stretches with no voice under them and voice that runs past its clip.
"""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")


def rango(s):
    a = s["target_timerange"]["start"]
    return a, a + s["target_timerange"]["duration"]


for name in sys.argv[1:]:
    d = json.load(open(os.path.join(D, name, "draft_content.json"), encoding="utf-8"))
    M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
    video = d["tracks"][0]["segments"]
    voz = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]
           if M[s["material_id"]].get("name", "").endswith("_voz.wav") or M[s["material_id"]].get("path", "").endswith("_voz.wav")]
    malos, huecos = [], []
    for a in voz:
        a0, a1 = rango(a)
        src_a = a["source_timerange"]["start"]
        clip_a = os.path.basename(M[a["material_id"]]["path"]).replace("_voz.wav", "").lower()
        for v in video:
            v0, v1 = rango(v)
            if v1 <= a0 or v0 >= a1:
                continue
            clip_v = os.path.splitext(os.path.basename(M[v["material_id"]]["path"]))[0].lower()
            off = ((src_a - a0) - (v["source_timerange"]["start"] - v0)) / 1000  # ms
            t = max(a0, v0) / 1e6
            if clip_v != clip_a:
                malos.append(f"  {t:6.2f}s  voz de {clip_a} sobre imagen de {clip_v}")
            elif abs(off) > 20:
                malos.append(f"  {t:6.2f}s  {off:+6.0f} ms  (voz {a0 / 1e6:.2f}-{a1 / 1e6:.2f} / clip {v0 / 1e6:.2f}-{v1 / 1e6:.2f})")
    for v in video:  # picture with no voice under it
        v0, v1 = rango(v)
        cubierto = sum(max(0, min(v1, rango(a)[1]) - max(v0, rango(a)[0])) for a in voz)
        if v1 - v0 - cubierto > 40_000:
            huecos.append(f"  {v0 / 1e6:6.2f}s  {(v1 - v0 - cubierto) / 1e6:.2f}s sin voz debajo")
    print(f"== {name}: {len(video)} clips, {len(voz)} tramos de voz -> "
          + ("SINCRONIZADO" if not malos and not huecos else f"{len(malos)} desfases, {len(huecos)} huecos"))
    for line in malos + huecos:
        print(line)
