"""Story rhythms: named lists of shot lengths in Ediciones/estilo/ritmos_historias.json, applied to a stories spec.

Used by historias.py and verificar_cortes.py. A story (or the whole spec) with "ritmo": "rafaga-12" (or a list of
seconds) gets each shot's "dur" from the rhythm, in order; the number of shots must match. The story then lasts the sum
of the rhythm unless it sets "duracion".
"""
import json, os, sys

RITMOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "ritmos_historias.json")


def duraciones(ritmo):
    if isinstance(ritmo, list):
        return [float(d) for d in ritmo]
    r = json.load(open(RITMOS, encoding="utf-8"))
    if ritmo not in r:
        sys.exit(f"ritmo desconocido: {ritmo} (hay: {', '.join(k for k in r if not k.startswith('_'))})")
    return r[ritmo]["duraciones"]


def aplicar(spec, h):
    """Fill t["dur"] of every shot of story h from its rhythm; return the story length (None = spec default)."""
    ritmo = h.get("ritmo", spec.get("ritmo"))
    if not ritmo:
        return h.get("duracion")
    ds = duraciones(ritmo)
    if len(ds) != len(h["tomas"]):
        sys.exit(f"{h['id']}: el ritmo tiene {len(ds)} planos y la historia {len(h['tomas'])} tomas")
    for t, d in zip(h["tomas"], ds):
        t["dur"] = d
    return h.get("duracion", round(sum(ds), 3))
