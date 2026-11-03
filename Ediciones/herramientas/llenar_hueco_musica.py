"""Fill a gap of the music track with a piece of another song, in the SAME project (backup first, copiar_proyecto.actualizar).

Usage: python llenar_hueco_musica.py "<proyecto>" <cancion> <t0> <t1> <src_fin> [vol] [fade_in] [fade_out] [--prueba dir]
The gap is snapped to the music segments around it (the one ending at ~t0, the one starting at ~t1) and must be empty.
The new segment is cloned from the segment before the gap (same track, refs, shape); the song's piece ENDS at <src_fin>
(e.g. just before its big hit) so the cut lands where the next segment starts.
--prueba dir: write only dir/draft_content.json (render it with mezcla_proyecto.py "<dir>") and leave the project alone.
Made for the Trailer Marca 3 dias (22-10-2026): Mountains (Interstellar) in the day 1 build, 17.27-28.27 s.
"""
import copy, json, os, subprocess, sys, time, uuid

from copiar_proyecto import D, actualizar, cargar, capcut_cerrado, uid

args = sys.argv[1:]
PRUEBA = None
if "--prueba" in args:
    i = args.index("--prueba")
    PRUEBA = args[i + 1]
    del args[i:i + 2]
nombre, song = args[0], os.path.abspath(args[1])
t0, t1, src_fin = (float(x) for x in args[2:5])
vol = float(args[5]) if len(args) > 5 else 1.0
fi = float(args[6]) if len(args) > 6 else 0.0
fo = float(args[7]) if len(args) > 7 else 0.0

if not PRUEBA:
    capcut_cerrado()
d = cargar(nombre)
MAT = d["materials"]
M = {m["id"]: (c, m) for c, l in MAT.items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
fin = lambda s: s["target_timerange"]["start"] + s["target_timerange"]["duration"]

# ---------------------------------------------------------------- the music track and the gap's exact bounds
prev, track = None, None
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        if M[s["material_id"]][1].get("path", "").lower().endswith(".mp3") and abs(fin(s) / 1e6 - t0) < 0.1:
            prev, track = s, t
if prev is None:
    sys.exit(f"no hay un tramo de musica que termine en {t0} s")
T0 = fin(prev)
nxt = [s for s in track["segments"] if abs(s["target_timerange"]["start"] / 1e6 - t1) < 0.1]
T1 = nxt[0]["target_timerange"]["start"] if nxt else round(round(t1 * 30) * 1e6 / 30)
choca = [s for s in track["segments"] if s["target_timerange"]["start"] < T1 and fin(s) > T0]
if choca:
    sys.exit(f"el hueco {T0 / 1e6:.3f}-{T1 / 1e6:.3f} ya no esta vacio")
DUR = T1 - T0
src0 = int(round(src_fin * 1e6)) - DUR
dur_song = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", song],
                                    capture_output=True, text=True).stdout) * 1e6)
if src0 < 0 or src0 + DUR > dur_song:
    sys.exit("el tramo se sale de la cancion")

# ---------------------------------------------------------------- clone the segment before the gap
am = copy.deepcopy(M[prev["material_id"]][1])
am.update({"id": uid(), "path": song.replace("\\", "/"), "name": os.path.basename(song), "duration": dur_song,
           "unique_id": uuid.uuid4().hex})
MAT["audios"].append(am)
refs = []
for r in prev["extra_material_refs"]:
    c, m = M[r]
    nm = copy.deepcopy(m)
    nm["id"] = uid()
    if c == "audio_fades":
        nm.update({"fade_in_duration": int(fi * 1e6), "fade_out_duration": int(fo * 1e6)})
    MAT[c].append(nm)
    refs.append(nm["id"])
if (fi or fo) and not any(M[r][0] == "audio_fades" for r in prev["extra_material_refs"]):
    print("aviso: el tramo de al lado no tiene fundidos, el nuevo queda sin fundidos")
seg = copy.deepcopy(prev)
seg.update({"id": uid(), "material_id": am["id"], "volume": vol, "last_nonzero_volume": vol,
            "source_timerange": {"start": src0, "duration": DUR}, "target_timerange": {"start": T0, "duration": DUR},
            "extra_material_refs": refs, "common_keyframes": []})
track["segments"].append(seg)
track["segments"].sort(key=lambda s: s["target_timerange"]["start"])
print(f"{os.path.basename(song)} {src0 / 1e6:.3f}-{(src0 + DUR) / 1e6:.3f} s -> {T0 / 1e6:.3f}-{T1 / 1e6:.3f} s, "
      f"vol {vol}, fundidos {fi}/{fo} s")

if PRUEBA:
    os.makedirs(PRUEBA, exist_ok=True)
    json.dump(d, open(os.path.join(PRUEBA, "draft_content.json"), "w", encoding="utf-8"), ensure_ascii=False)
    sys.exit(0)
print("respaldo:", actualizar(nombre, d))

# ---------------------------------------------------------------- media panel: list the song as imported media
meta_p = os.path.join(D, nombre, "draft_meta_info.json")
meta = json.load(open(meta_p, encoding="utf-8"))
NOW = int(time.time() * 1e6)
for grp in meta.get("draft_materials", []):
    if grp.get("type") == 0:
        grp["value"].append({"ai_group_type": "", "create_time": int(os.path.getmtime(song)), "duration": dur_song,
                             "enter_from": 0, "extra_info": os.path.basename(song), "file_Path": song.replace("\\", "/"),
                             "height": 0, "id": str(uuid.uuid4()), "import_time": NOW // 1_000_000,
                             "import_time_ms": NOW, "item_source": 1, "material_color_tag": "", "md5": "",
                             "metetype": "music", "roughcut_time_range": {"duration": dur_song, "start": 0},
                             "sub_time_range": {"duration": -1, "start": -1}, "type": 0, "width": 0})
json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print(f"listo: {nombre}")
