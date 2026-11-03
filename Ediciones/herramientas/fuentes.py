"""List where the media of each recent project lives (to group projects by client)."""
import json, os, sys, time
from collections import Counter

DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
since = time.time() - int(sys.argv[1]) * 86400
root = json.load(open(os.path.join(DRAFTS, "root_meta_info.json"), encoding="utf-8"))
for e in root["all_draft_store"]:
    if e.get("tm_draft_modified", 0) / 1e6 < since:
        continue
    try:
        d = json.load(open(os.path.join(DRAFTS, e["draft_name"], "draft_content.json"), encoding="utf-8"))
    except Exception:
        continue
    if d.get("duration", 0) < 3e6:
        continue
    dirs = Counter(os.path.dirname(m.get("path", "")).replace("\\", "/") for m in d["materials"].get("videos", []) if m.get("type") == "video")
    vids = Counter(m.get("material_name", "") for m in d["materials"].get("videos", []) if m.get("type") == "video")
    texts = [json.loads(m.get("content") or "{}").get("text", "") for m in d["materials"].get("texts", [])[:6]]
    print(f"{e['draft_name']:22} {time.strftime('%m-%d', time.localtime(e['tm_draft_modified']/1e6))} {d['duration']/1e6:6.1f}s "
          f"{d['canvas_config']['width']}x{d['canvas_config']['height']} | {dict(dirs.most_common(2))} | {list(vids)[:3]} | {' '.join(texts)[:70]}")
