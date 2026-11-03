"""Check that every video clip still has its voice segment at the same time (separate audio track can drift after ripple edits).

Usage: python check_sync.py "<project>" <workdir with config.json>
"""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
cfg = json.load(open(os.path.join(sys.argv[2], "config.json"), encoding="utf-8"))
auds = {m["id"]: m for m in d["materials"]["audios"]}
video = d["tracks"][0]["segments"]
voice = next(t for t in d["tracks"] if t["type"] == "audio" and any(auds[s["material_id"]]["name"].endswith("_voz.wav") for s in t["segments"]))["segments"]
CAM_B_OFFSET = cfg["offset_b"]
CAM_B_NAME = cfg["camara_b"]
print(f"clips video {len(video)} | voz {len(voice)}")
for i, (v, a) in enumerate(zip(video, voice)):
    dv = (a["target_timerange"]["start"] - v["target_timerange"]["start"]) / 1000
    # lip sync: the audio source time should match the video source time (minus the cam B clock offset)
    vsrc = v["source_timerange"]["start"] / 1e6
    vid_name = next(m for m in d["materials"]["videos"] if m["id"] == v["material_id"])["material_name"]
    vsrc_master = vsrc - (CAM_B_OFFSET if vid_name == CAM_B_NAME else 0)
    asrc = a["source_timerange"]["start"] / 1e6
    lip = (asrc - vsrc_master) * 1000
    flag = "  <-- revisar" if abs(dv) > 20 or abs(lip) > 40 else ""
    print(f"{i:2} video {v['target_timerange']['start']/1e6:6.2f}s voz {a['target_timerange']['start']/1e6:6.2f}s  desfase posicion {dv:+6.0f} ms  labios {lip:+6.0f} ms{flag}")
