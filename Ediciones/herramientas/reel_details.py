"""Per-camera framing, SFX placement, emphasis texts, music and enhancement values of finished reels."""
import json, os, sys
from collections import Counter, defaultdict

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
US = 1e6

for name in sys.argv[1].split("|"):
    d = json.load(open(os.path.join(DRAFTS, name, "draft_content.json"), encoding="utf-8"))
    idx = {}
    for cat, lst in d["materials"].items():
        if isinstance(lst, list):
            for m in lst:
                if isinstance(m, dict) and "id" in m:
                    idx[m["id"]] = (cat, m)
    print("=" * 70, name, f"{d['duration']/US:.1f}s")
    tracks = d["tracks"]

    # Per camera framing + cut pattern
    main = next(t for t in tracks if t["type"] == "video")
    per_cam = defaultdict(list)
    seq = []
    enh = Counter()
    for s in main["segments"]:
        c, m = idx[s["material_id"]]
        cam = m.get("material_name")
        seq.append(cam[-8:-4])
        kf = [k for k in s.get("common_keyframes", []) if k["property_type"] == "KFTypeScaleX"]
        per_cam[cam].append((round(s["clip"]["scale"]["x"], 2), round(s["clip"]["transform"].get("x", 0), 2),
                             round(s["clip"]["transform"].get("y", 0), 2), "kf" if kf else ""))
        for ref in s.get("extra_material_refs", []):
            cc, em = idx.get(ref, (None, {}))
            if cc == "effects" and em.get("type") in ("sharpen", "clear", "saturation", "temperature", "brightness", "contrast"):
                enh[(em["type"], round(em.get("value", 0), 2))] += 1
    print("  secuencia de camaras:", " ".join(seq))
    for cam, v in per_cam.items():
        print(f"  {cam}: {len(v)} clips | (escala, x, y, kf): {v}")
    print("  mejoras de imagen:", dict(enh))

    # Emphasis texts (non-main text tracks) and SFX timing
    ttracks = [t for t in tracks if t["type"] == "text"]
    for t in ttracks[1:]:
        for s in t["segments"]:
            c, m = idx[s["material_id"]]
            txt = json.loads(m["content"]).get("text", "")
            print(f"  ENFASIS {s['target_timerange']['start']/US:6.2f}s +{s['target_timerange']['duration']/US:.2f}s  "
                  f"scale={round(s['clip']['scale']['x'],2)} y={round(s['clip']['transform'].get('y',0),2)}  '{txt}'")
    main_subs = ttracks[0]["segments"]
    sub_times = [(s["target_timerange"]["start"] / US, json.loads(idx[s["material_id"]][1]["content"]).get("text", "")) for s in main_subs]
    for t in [t for t in tracks if t["type"] == "audio"]:
        for s in t["segments"]:
            c, m = idx[s["material_id"]]
            if m.get("type") == "video_original_sound":
                continue
            st = s["target_timerange"]["start"] / US
            du = s["target_timerange"]["duration"] / US
            src = (s.get("source_timerange") or {}).get("start", 0) / US
            # What is being said when the sound ends (risers usually land on a phrase)
            landing = next((txt for (ts, txt) in sub_times if ts >= st + du - 0.3), "")
            print(f"  AUDIO {st:6.2f}-{st+du:6.2f}s src@{src:6.1f}s vol={round(s.get('volume',1),2)}  {m.get('name')[:50]:50} -> cae en: '{landing}'")
