"""Turn repeated speech found by verify_cut.py into source-time exclusions for plan_edit.py.

Usage: python repeats_to_exclusions.py <plan.json> <verificacion.json> <exclusiones.json>
A repeat is a word sequence heard twice in a row in the cut ("ahí, ahí", "y no, y no"). Following the
"keep the last take" rule, the FIRST occurrence (and the pause after it) is excluded. Exclusions are appended.
"""
import json, os, re, sys

plan = json.load(open(sys.argv[1], encoding="utf-8"))
heard = json.load(open(sys.argv[2], encoding="utf-8"))["heard"]
out = sys.argv[3]
excl = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else []


def norm(t):
    return re.sub(r"[^\wáéíóúñü]", "", t.lower())


toks = [norm(w["w"]) for w in heard]
found = []
i = 0
while i < len(toks):
    hit = None
    for n in range(12, 0, -1):  # longest repeat first: whole restarted phrases ("esta es la única matemática que...")
        if i + 2 * n <= len(toks) and toks[i:i + n] == toks[i + n:i + 2 * n] and all(toks[i:i + n]):
            # a single short word repeated ("no, no es") is often intentional emphasis: only flag n==1 for content words
            if n == 1 and len(toks[i]) <= 2:
                continue
            # "...están esperando. Esperando a ver si..." is a deliberate echo across a sentence end, not a restart
            if re.search(r"[.?!…]$", heard[i + n - 1]["w"].strip()):
                continue
            hit = n
            break
    if hit:
        mid = (heard[i]["s"] + heard[i]["e"]) / 2
        home = next((c for c in plan["timeline"]
                     if c["t_start_us"] / 1e6 <= mid < (c["t_start_us"] + c["t_dur_us"]) / 1e6), None)
        # Whisper places word starts ~0.1 s late: in Video 2 v3 the user had to trim 0.1 s of a leftover "siempre"
        a = heard[i]["s"] - 0.12
        if home is not None:  # never reach back into the previous clip (it may hold the end of a word)
            a = max(a, home["t_start_us"] / 1e6)
        b = heard[i + hit]["s"] - 0.03
        found.append((a, b, " ".join(w["w"] for w in heard[i:i + hit])))
        i += hit
    else:
        i += 1

for a, b, text in found:
    for c in plan["timeline"]:
        t0 = c["t_start_us"] / 1e6
        t1 = t0 + c["t_dur_us"] / 1e6
        lo, hi = max(a, t0), min(b, t1)
        if hi - lo > 0.02:
            s0 = c["src4225_start"] + (lo - t0)
            s1 = c["src4225_start"] + (hi - t0)
            excl.append([round(s0, 3), round(s1, 3), text])
            print(f"repeticion '{text}' en {a:.2f}s del corte -> excluir {s0:.2f}-{s1:.2f}s del original")
json.dump(excl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(found)} repeticiones, {len(excl)} exclusiones en total")
