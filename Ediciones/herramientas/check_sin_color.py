"""Confirm a project has no coloured text left and that the title / emphasis features are still there."""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
texts = {m["id"]: m for m in d["materials"]["texts"]}
colored, title, big = 0, None, 0
for t in (x for x in d["tracks"] if x["type"] == "text"):
    for s in t["segments"]:
        c = json.loads(texts[s["material_id"]]["content"])
        for st in c["styles"]:
            col = st["fill"]["content"]["solid"]["color"]
            if any(abs(v - 1) > 0.01 for v in col):
                colored += 1
        if s["clip"]["transform"]["y"] > 0.5:
            title = c["text"]
        if 1.8 < s["clip"]["scale"]["x"] < 2.0:
            big += 1
punches = sum(1 for s in d["tracks"][0]["segments"] if len((s.get("common_keyframes") or [{}])[0].get("keyframe_list", [])) >= 3)
woosh = sum(1 for m in d["materials"]["audios"] if m.get("name") == "Woosh Effect 19.wav")
print(f"textos con color: {colored} | titulo: {title!r} | subtitulos de enfasis agrandados: {big} | zooms de enfasis: {punches} | whooshes: {woosh}")
