"""Compare the generated plan's video track with the project's current one (to see edits made in CapCut)."""
import json, os, sys

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
d = json.load(open(os.path.join(D, sys.argv[1], "draft_content.json"), encoding="utf-8"))
plan = json.load(open(sys.argv[2], encoding="utf-8"))
segs = d["tracks"][0]["segments"]
print(f"proyecto: {len(segs)} clips, {d['duration']/1e6:.2f}s | plan: {len(plan['timeline'])} clips, {plan['total_us']/1e6:.2f}s")
for i in range(max(len(segs), len(plan["timeline"]))):
    a = segs[i] if i < len(segs) else None
    b = plan["timeline"][i] if i < len(plan["timeline"]) else None
    pa = f"{a['target_timerange']['start']/1e6:6.2f}+{a['target_timerange']['duration']/1e6:4.2f} src {a['source_timerange']['start']/1e6:7.2f} kf{len((a.get('common_keyframes') or [{}])[0].get('keyframe_list', []))}" if a else "-"
    pb = f"{b['t_start_us']/1e6:6.2f}+{b['t_dur_us']/1e6:4.2f} src {b['src_start_s']:7.2f} {'PUNCH' if 'punch_at' in b['zoom'] else ''}" if b else "-"
    flag = "" if a and b and abs(a["source_timerange"]["start"] / 1e6 - b["src_start_s"]) < 0.05 and abs(a["target_timerange"]["duration"] - b["t_dur_us"]) < 40000 else "  <-- distinto"
    print(f"{i:2} proyecto {pa:42} | plan {pb}{flag}")
