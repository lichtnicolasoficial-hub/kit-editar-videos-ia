"""Persona's subtitle style (reference "No todo lo que piensas de ti es verdad"): 1-3 words at a time on the chest,
Montserrat Light for the flow, Montserrat Bold for short key phrases, a big serif italic (Adobe Caslon) for the emphasis
words, Bebas Neue now and then; the hook is two lines of Bold with its key words in serif italic. No commas or periods
in the chunks (only the hook keeps them); ¿? and quotes stay.

Usage: python subtitulos_mixtos.py <workdir> [plan.json]
Reads <workdir>/subtitulos.txt, one line per phrase of the edit, in order:
    GANCHO: **Así construyes / un día** *10 de 10.*        (hook: "/" = line break, shown for the whole phrase)
    **6 a.m.** | te levantas | sin *negociar* | la *alarma*
chunks separated by "|"; **bold**, *serif italic*, ##bebas##, plain = light. The displayed text is the markup's; only
the NUMBER of words has to match the spoken words, which give the timing. Writes plan["subtitles"] with "runs".
"""
import json, os, re, sys
import texto_capcut as TC

W = os.path.abspath(sys.argv[1])
PLAN = os.path.join(W, sys.argv[2] if len(sys.argv) > 2 else "plan.json")
plan = json.load(open(PLAN, encoding="utf-8-sig"))
words = [w for c in plan["subtitles"] for w in c["words"] if w[0].strip()]
lines = [l.strip() for l in open(os.path.join(W, "subtitulos.txt"), encoding="utf-8-sig") if l.strip() and not l.startswith("#")]
RUN = re.compile(r"\*\*(.+?)\*\*|##(.+?)##|\*(.+?)\*|([^*#]+)")


def runs_of(chunk):
    out = []
    for m in RUN.finditer(chunk):
        bold, bebas, serif, light = m.groups()
        txt, est = next((t, e) for t, e in ((bold, "bold"), (bebas, "bebas"), (serif, "serif"), (light, "light")) if t)
        if txt.strip():
            out.append([txt, est])
    # spaces between runs belong to the text, not to a style
    return out


subs, wi = [], 0
for line in lines:
    hook = line.startswith("GANCHO:")
    chunks = [line[len("GANCHO:"):].strip()] if hook else [c.strip() for c in line.split("|")]
    for ch in chunks:
        runs = runs_of(ch)
        n = len(re.sub(r"[*#/]", " ", ch).split())
        ws = words[wi:wi + n]
        if len(ws) < n:
            raise SystemExit(f"faltan palabras para: {ch}")
        wi += n
        text, rr = "", []
        for k, (t, e) in enumerate(runs):
            t = t.replace(" / ", "\n").replace("/ ", "\n").replace(" /", "\n")
            # 01-12-2026 (1201 IMG_0673): "**nunca** nos" salia "nuncanos": el espacio del comienzo del run se borraba
            # con el strip de abajo y no se ponia otro. Entre runs siempre va un espacio (salvo un salto de linea)
            if k and not text.endswith(("\n", " ")) and not t.lstrip(" ").startswith("\n"):
                text += " "
            t = t.strip(" ") if not hook else t
            a = len(text)
            text += t.strip(" ")
            rr.append({"a": a, "b": len(text), "estilo": e})
        subs.append({"text": text.strip(), "start": ws[0][1], "end": ws[-1][2], "words": ws, "runs": rr, "gancho": hook,
                     "hl": None, "enf": False, "dichas": " ".join(w[0] for w in ws)})
if wi != len(words):
    raise SystemExit(f"sobran {len(words) - wi} palabras: {' '.join(w[0] for w in words[wi:wi + 8])}")
# inside the frame as CapCut really draws it (2026-10-14: hooks and long serif words went off screen at scale 2.1;
# the user's own size was 1.7, Persona asked for smaller/lower on 2026-10-14 -> 1.5): long chunks go on two lines
# ("sin / distracciones"), hooks split or shrink a little
ESC = (plan.get("estilo_subs") or {}).get("escala", 1.5)
for s in subs:
    g = s["gancho"]
    txt, sc = TC.ajustar(TC.contenido(s["text"], s["runs"], g), ESC, max_lineas=4 if g else 2, gancho=g,
                         escala_min=1.3 if g else 1.0)
    s["text"] = txt
    if abs(sc - ESC) > 1e-3:
        s["escala"] = sc
# each chunk stays until the next one starts (short pauses don't blink the text off); the last lingers 0.4 s
for k, s in enumerate(subs):
    nxt = subs[k + 1]["start"] if k + 1 < len(subs) else None
    s["end"] = nxt if nxt is not None and nxt - s["end"] < 0.8 else s["end"] + 0.35
plan["subtitles"] = subs
plan["estilo_caro"] = True
# her reference sits on black clothes; on light clothes the Light weight needs a firmer shadow to stay readable
plan["sombra_subtitulos"] = plan.get("sombra_subtitulos") or {"alpha": 0.65, "smoothing": 0.6, "distance": 3.0}
json.dump(plan, open(PLAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in subs:
    print(f"{s['start']:6.2f}-{s['end']:6.2f} {'[G] ' if s['gancho'] else ''}"
          + " ".join(f"{s['text'][r['a']:r['b']]!r}:{r['estilo']}" for r in s["runs"]) + f"   <- {s['dichas']}")
