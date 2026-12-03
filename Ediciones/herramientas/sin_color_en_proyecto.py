"""Quita el ajuste de color automático (color_adaptativo: brillo, contraste, saturación, nitidez, luces, sombras, blancos,
negros, claridad, HSL y curvas) de los clips de video de un proyecto, DENTRO del proyecto y con respaldo.

Uso: python sin_color_en_proyecto.py "<proyecto>" [--prueba]
- CapCut cerrado (salvo --prueba, que solo cuenta lo que quitaría).
- Trabaja sobre los archivos ACTUALES del proyecto: todo lo que él cambió en CapCut se queda igual. Solo se sacan de cada
  clip de video las referencias a materiales "effects" de esos tipos, "hsl" y "color_curves", y esos materiales si nadie
  más los usa. Los textos, logos, audio, keyframes y tiempos no se tocan.
- Respaldo completo en Ediciones\\backups (copiar_proyecto.actualizar).
Hecho el 14-11-2026 para el "VSL Evento online": él pidió el video sin color ("1": tal cual salió del iPhone).
"""
import json, sys
import copiar_proyecto as CP

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NOMBRE = sys.argv[1]
PRUEBA = "--prueba" in sys.argv
if not PRUEBA:
    CP.capcut_cerrado()
TIPOS = {"brightness", "contrast", "saturation", "sharpen", "highlight", "shadow", "white", "black", "clear",
         "temperature", "tone", "fade", "vignetting", "light_sensation", "particle"}
d = CP.cargar(NOMBRE)
cat_de = {m["id"]: (c, m) for c, l in d["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}


def es_color(r):
    c, m = cat_de.get(r, (None, None))
    return c in ("hsl", "color_curves") or (c == "effects" and m.get("type") in TIPOS)


quitados, clips = set(), 0
for t in d["tracks"]:
    if t["type"] != "video":
        continue
    for s in t["segments"]:
        c, m = cat_de.get(s["material_id"], (None, None))
        if c != "videos" or m.get("type") != "video":   # solo clips de video (no fotos ni el logo)
            continue
        fuera = [r for r in s.get("extra_material_refs", []) if es_color(r)]
        if fuera:
            clips += 1
            quitados.update(fuera)
            s["extra_material_refs"] = [r for r in s["extra_material_refs"] if r not in fuera]
usados = {r for t in d["tracks"] for s in t["segments"] for r in s.get("extra_material_refs", [])}
borrar = {r for r in quitados if r not in usados}
por_tipo = {}
for r in borrar:
    c, m = cat_de[r]
    k = m.get("type") if c == "effects" else c
    por_tipo[k] = por_tipo.get(k, 0) + 1
for c, l in d["materials"].items():
    if isinstance(l, list):
        d["materials"][c] = [m for m in l if not (isinstance(m, dict) and m.get("id") in borrar)]
print(f"{NOMBRE}: color quitado de {clips} clips | materiales fuera: {dict(sorted(por_tipo.items()))}")
if not PRUEBA:
    bk = CP.actualizar(NOMBRE, d)
    print("respaldo:", bk)
