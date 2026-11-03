"""Pone en CapCut los proyectos molde que usan las herramientas y revisa las fuentes de los formatos.

Uso: python instalar_plantillas.py <carpeta plantillas-capcut> [--drafts <carpeta>] [--prueba]

- Copia cada plantilla que falte a la carpeta de proyectos de CapCut y la registra en root_meta_info.json
  (con respaldo antes). Las que ya existen no se tocan.
- Cambia la ruta del computador original por la de este en el registro y en draft_meta_info.json.
- Cambia la carpeta de usuario del computador original (C:\\Users\\USUARIO: la caché de CapCut, las fuentes) por la de
  este, en los moldes y en <EDICIONES>\\estilo y <EDICIONES>\\modelos (EDICIONES = dos carpetas arriba de la de plantillas).
- CapCut tiene que estar cerrado. Con --prueba solo dice lo que haria.
- Al final lista las fuentes de CapCut que faltan: se bajan usandolas una vez en un texto de CapCut.
"""
import json, os, re, shutil, subprocess, sys, time

ORIGEN = os.path.abspath(sys.argv[1])
EDICIONES = os.path.dirname(os.path.dirname(ORIGEN))
sys.path.insert(0, os.path.join(EDICIONES, "herramientas"))
import plataforma  # Windows o Mac: dónde está CapCut y si está abierto

CASA_VIEJA = "C:/Users/USUARIO"
APPDATA_VIEJA = CASA_VIEJA + "/AppData/Local"
CASA = os.path.expanduser("~").replace("\\", "/")
APPDATA = plataforma.APPDATA.replace("\\", "/")
TEXTO = (".json", ".py", ".tmp", "")  # "" = archivos sin extension de los moldes (loudness, etc.)


def cambiar_casa(txt):
    """C:/Users/USUARIO -> la carpeta de usuario de este computador, en sus tres formas (/, \\ y \\\\ de JSON)."""
    # C:/Users/USUARIO/AppData/Local (donde vive "CapCut/User Data", que en Mac es ~/Movies) va antes que
    # C:/Users/USUARIO; todo en UNA pasada, para que lo ya cambiado no se vuelva a cambiar
    return PATRON.sub(lambda m: CAMBIOS[m.group(1)], txt) if CAMBIOS else txt


CAMBIOS = {}
for _vieja, _nueva in ((APPDATA_VIEJA, APPDATA), (CASA_VIEJA, CASA)):
    if _vieja.lower() != _nueva.lower():
        for _sep in ("\\\\", "\\", "/"):
            CAMBIOS.setdefault(_vieja.replace("/", _sep), _nueva.replace("/", _sep))
PATRON = re.compile("(" + "|".join(re.escape(v) for v in sorted(CAMBIOS, key=len, reverse=True)) + r")(?=[\\/\"']|$)")


def cambiar_casa_en(carpeta):
    n = 0
    for raiz, _, archivos in os.walk(carpeta):
        for a in archivos:
            if os.path.splitext(a)[1].lower() not in TEXTO:
                continue
            p = os.path.join(raiz, a)
            try:
                txt = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            nuevo = cambiar_casa(txt)
            if nuevo != txt:
                open(p, "w", encoding="utf-8", newline="").write(nuevo)
                n += 1
    return n

PRUEBA = "--prueba" in sys.argv
D = sys.argv[sys.argv.index("--drafts") + 1] if "--drafts" in sys.argv else plataforma.DRAFTS
FX = os.path.join(plataforma.APPDATA, "CapCut", "User Data", "Cache", "effect")
FUENTES = [  # (id del recurso, archivo, nombre en CapCut, formatos que la usan)
    ("7483037248988990775", "74a69527a749d812702af1bff10b81ad/font.ttf", "Montserrat Light", "03, 10"),
    ("7415664293070343429", "166fa18cb4a14910b2f70db3d60274d6/Montserrat-Bold.otf", "Montserrat Bold", "03, 09, 12"),
    ("7215802689521717761", "871f158f061e68ff6d2043f5b5300b69/Adobe CaslonPro-Semibold.otf", "Adobe Caslon Pro", "03"),
    ("7202157258367570434", "7034e576e7eef84cd3f62da9113880f4/BebasNeue-Regular.ttf", "Bebas Neue", "03, 07, 08"),
    ("7540633113777540353", "22fcff44f7c0042554e0352f76f7111e/font.ttf", "Montserrat Bold (la del subtítulo del formato 02)", "02"),
]

if not os.path.isdir(D) or not os.path.isfile(os.path.join(D, "root_meta_info.json")):
    sys.exit(f"No encuentro los proyectos de CapCut en {D}.\n"
             "Abre CapCut una vez, crea un proyecto vacío, ciérralo y vuelve a correr esto.")
if not PRUEBA and "--drafts" not in sys.argv:
    if plataforma.capcut_abierto():
        sys.exit("CapCut está abierto: ciérralo y vuelve a correr esto.")

info = json.load(open(os.path.join(ORIGEN, "entradas.json"), encoding="utf-8"))
viejo = info["root_path"].replace("\\", "/")
nuevo = D.replace("\\", "/")


def cambiar_ruta(txt):
    # la ruta aparece con "/" y con "\\" (escapada en JSON) segun el campo
    for v, n in ((viejo, nuevo), (viejo.replace("/", "\\\\"), nuevo.replace("/", "\\\\"))):
        txt = txt.replace(v, n)
    return txt


root_p = os.path.join(D, "root_meta_info.json")
root = json.load(open(root_p, encoding="utf-8"))
registrados = {e["draft_name"] for e in root["all_draft_store"]}
puestas = []
for nombre, entrada in info["entradas"].items():
    carpeta = os.path.join(D, nombre)
    if os.path.exists(carpeta) and nombre in registrados:
        print(f"ya está: {nombre}")
        continue
    if os.path.exists(carpeta):
        sys.exit(f"Ya hay una carpeta '{nombre}' que CapCut no tiene registrada: revísala antes de seguir.")
    print(f"{'pondría' if PRUEBA else 'pongo'}: {nombre}")
    puestas.append(nombre)
    if PRUEBA:
        continue
    shutil.copytree(os.path.join(ORIGEN, nombre), carpeta)
    meta_p = os.path.join(carpeta, "draft_meta_info.json")
    txt = open(meta_p, encoding="utf-8").read()
    open(meta_p, "w", encoding="utf-8", newline="").write(cambiar_ruta(txt))
    cambiar_casa_en(carpeta)
    if nombre in registrados:  # registrada pero sin carpeta: se cambia su entrada vieja
        root["all_draft_store"] = [e for e in root["all_draft_store"] if e["draft_name"] != nombre]
    else:
        root["draft_ids"] = int(root["draft_ids"]) + 1
    root["all_draft_store"].append(json.loads(cambiar_casa(cambiar_ruta(json.dumps(entrada, ensure_ascii=False)))))

# la carpeta de usuario en los datos de estilo y los modelos (no hace nada si ya se cambió)
for sub in ("estilo", "modelos"):
    if not PRUEBA and os.path.isdir(os.path.join(EDICIONES, sub)):
        n = cambiar_casa_en(os.path.join(EDICIONES, sub))
        if n:
            print(f"rutas de este computador puestas en {n} archivos de {sub}")

if puestas and not PRUEBA:
    respaldo = os.path.join(D, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
    shutil.copy(root_p, respaldo)
    json.dump(root, open(root_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
    print(f"registro actualizado (respaldo: {respaldo})")

faltan = [(n, f) for i, a, n, f in FUENTES if not os.path.isfile(os.path.join(FX, i, a))]
if faltan:
    print("\nFuentes que faltan en CapCut (pon un texto, elige la fuente para que se baje, y borra el texto):")
    for n, f in faltan:
        print(f"  - {n}  (formatos {f})")
else:
    print("\nFuentes: todas están.")
print("\nprueba: no se cambió nada" if PRUEBA else "\nlisto")
