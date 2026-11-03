"""Rename an event's camera clips by what they show, without moving or copying anything (reversible).

Usage:
  python renombrar_evento.py plan <clasificacion.json> <out_dir>      -> <out_dir>/renombres.csv (old -> new), checks only
  python renombrar_evento.py aplicar <out_dir>/renombres.csv           -> renames, writes <csv>.hecho.csv as it goes
  python renombrar_evento.py deshacer <out_dir>/renombres.csv.hecho.csv -> puts every name back

clasificacion.json: [{"ruta": "D:/.../C5909.MP4", "cam": "CAM2", "categoria": "Branding",
                      "descripcion": "pantalla marca salon", "vertical": false}, ...]
New name: "<CAM>-<original number>_<Categoria>_<descripcion-en-kebab>[_VERTICAL].MP4" (ASCII, no accents, <= 90 chars).
The original number stays first, so the clips still sort in shooting order and can be traced back. A Sony sidecar
"<name>M01.XML" next to the clip is renamed with it so the pair stays together.
"aplicar" also takes a csv whose new paths are in other folders on the same drive (e.g. organizing by moment): it
creates the folders and moves; "deshacer" puts the files back and removes the folders it left empty.
"""
import csv, json, os, re, sys, unicodedata

CATS = ["Montaje", "Branding", "Registro", "Llegada", "Escenario", "Publico", "Rostros", "Emocion", "Dinamica",
        "Testimonio", "Fiesta", "Otro-rodaje", "Descarte"]


def ascii_kebab(s, maxlen):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s[:maxlen].rstrip("-")


def numero(nombre):
    base = os.path.splitext(nombre)[0]
    m = re.search(r"(\d{4})$", base) or re.search(r"(\d+)", base)
    return m.group(1)


def sidecar(path):
    base, _ = os.path.splitext(path)
    x = base + "M01.XML"
    return x if os.path.exists(x) else None


modo = sys.argv[1]
if modo == "plan":
    clas = json.load(open(sys.argv[2], encoding="utf-8"))
    out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    filas, vistos, errores = [], set(), []
    for c in clas:
        if c["categoria"] not in CATS:
            errores.append(f"categoria desconocida {c['categoria']!r} en {c['ruta']}")
            continue
        old = c["ruta"]
        d, n = os.path.split(old)
        ext = os.path.splitext(n)[1]
        cab = f"{c['cam']}-{numero(n)}_{c['categoria']}_"
        cola = "_VERTICAL" if c.get("vertical") else ""
        desc = ascii_kebab(c["descripcion"], 90 - len(cab) - len(cola) - len(ext))
        new = os.path.join(d, cab + desc + cola + ext)
        if new.lower() in vistos or (os.path.exists(new) and new != old):
            errores.append(f"nombre repetido: {new}")
        vistos.add(new.lower())
        x = sidecar(old)
        filas.append([old, new, x or "", (os.path.splitext(new)[0] + "M01.XML") if x else ""])
    with open(os.path.join(out, "renombres.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["video_antes", "video_despues", "xml_antes", "xml_despues"])
        w.writerows(filas)
    print(f"{len(filas)} renombres planeados -> {os.path.join(out, 'renombres.csv')}")
    for e in errores:
        print("ERROR:", e)
    for r in filas[:5]:
        print(f"  {os.path.basename(r[0])}  ->  {os.path.basename(r[1])}")
elif modo == "aplicar":
    src = sys.argv[2]
    filas = list(csv.reader(open(src, encoding="utf-8-sig")))[1:]
    faltan = [r[0] for r in filas if not os.path.exists(r[0])]
    if faltan:
        sys.exit(f"no encuentro {len(faltan)} archivos (p. ej. {faltan[0]}); no se cambio nada")
    hecho = src + ".hecho.csv"
    n = 0
    with open(hecho, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["video_antes", "video_despues", "xml_antes", "xml_despues"])
        for va, vd, xa, xd in filas:
            if va == vd:
                continue
            os.makedirs(os.path.dirname(vd), exist_ok=True)  # the new name may also be a new folder (same drive = a move)
            os.rename(va, vd)
            if xa and os.path.exists(xa):
                os.rename(xa, xd)
            else:
                xa = xd = ""
            w.writerow([va, vd, xa, xd])
            f.flush()
            n += 1
    print(f"{n} videos renombrados; registro para deshacer: {hecho}")
elif modo == "deshacer":
    filas = list(csv.reader(open(sys.argv[2], encoding="utf-8-sig")))[1:]
    n = 0
    for va, vd, xa, xd in reversed(filas):
        if os.path.exists(vd):
            os.rename(vd, va)
            n += 1
        if xd and os.path.exists(xd):
            os.rename(xd, xa)
    for d in sorted({os.path.dirname(r[1]) for r in filas} - {os.path.dirname(r[0]) for r in filas}, reverse=True):
        try:
            os.rmdir(d)  # only folders the move created and left empty
        except OSError:
            pass
    print(f"{n} nombres devueltos")
