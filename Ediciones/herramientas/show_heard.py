"""Print the verbatim words heard in the cut around given times. Usage: show_heard.py verificacion.json plan.json t1 t2 ..."""
import json, sys

v = json.load(open(sys.argv[1], encoding="utf-8"))
plan = json.load(open(sys.argv[2], encoding="utf-8"))
for t in map(float, sys.argv[3:]):
    ws = [w for w in v["heard"] if t - 1.5 <= w["s"] <= t + 2.0]
    print(f"== {t}s: " + " ".join(f"{w['w']}[{w['s']:.2f}-{w['e']:.2f}]" for w in ws))
    for c in plan["timeline"]:
        a, b = c["t_start_us"] / 1e6, (c["t_start_us"] + c["t_dur_us"]) / 1e6
        if a - 1.0 <= t <= b + 1.0:
            print(f"   clip {a:6.2f}-{b:6.2f} cam {c['cam']} src4225 {c['src4225_start']:.2f}-{c['src4225_start'] + c['t_dur_us']/1e6:.2f}: "
                  + " ".join(w["w"] for w in c["words"]))
