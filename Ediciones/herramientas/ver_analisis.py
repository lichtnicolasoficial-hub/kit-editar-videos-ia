"""Print per-second quality (sharpness/motion/dB) of given clips from analisis_clips.py output.

Usage: python ver_analisis.py <analisis.json> 4403 4404 ...
Each second: N:sharpness/motion/dB, with ! when blurred (sharpness < 60% of the clip's best) or shaky (motion > 12).
"""
import json, sys

a = json.load(open(sys.argv[1], encoding="utf-8"))
for n in sys.argv[2:]:
    r = a[f"IMG_{n}.MOV"]["seg"]
    best = max(x["nitidez"] for x in r) or 1
    cells = []
    for x in r:
        bad = x["nitidez"] < 0.6 * best or x["movimiento"] > 12
        cells.append(f"{x['s']}:{x['nitidez']:.0f}/{x['movimiento']:.0f}/{x['audio_db']:.0f}{'!' if bad else ''}")
    print(n, " ".join(cells))
