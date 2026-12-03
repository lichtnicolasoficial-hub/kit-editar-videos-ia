"""Lo que cambia entre Windows y Mac, en un solo lugar. Las herramientas del kit lo usan en vez de rutas de Windows.

- APPDATA: la carpeta que contiene "CapCut/User Data". Windows: %LOCALAPPDATA%. Mac: ~/Movies (o, con el CapCut de la
  App Store, ~/Library/Containers/com.lemon.lvoverseas/Data/Movies). CAPCUT_APPDATA la cambia (sirve para pruebas).
- DRAFTS: la carpeta de proyectos de CapCut.
- capcut_abierto() y tasklist_capcut(**kw): este último responde como subprocess.run(["tasklist", ...]); su .stdout
  dice "CapCut.exe" si CapCut está abierto.
- a_papelera(rutas): manda carpetas o archivos a la Papelera, sin borrar nada para siempre.
- FUENTE / FUENTE_FFMPEG: una fuente del sistema para las hojas de contacto (PIL / drawtext de ffmpeg).
- CUDA y WHISPER: si hay tarjeta NVIDIA (solo Windows) y con qué corre faster-whisper.
- espejo_mac(carpeta): en Mac, CapCut guarda el proyecto también como draft_info.json: se iguala a draft_content.json.

Uso: python plataforma.py   -> muestra lo que detectó en este computador.
"""
import os, shutil, subprocess, sys, time, types

MAC = sys.platform == "darwin" or os.environ.get("PLATAFORMA") == "mac"
WINDOWS = not MAC and os.name == "nt"
CASA = os.path.expanduser("~")


def _appdata():
    if os.environ.get("CAPCUT_APPDATA"):
        return os.environ["CAPCUT_APPDATA"]
    if MAC:
        for c in (os.path.join(CASA, "Movies"),
                  os.path.join(CASA, "Library", "Containers", "com.lemon.lvoverseas", "Data", "Movies")):
            if os.path.isdir(os.path.join(c, "CapCut", "User Data")):
                return c
        return os.path.join(CASA, "Movies")
    return os.environ.get("LOCALAPPDATA") or os.path.join(CASA, "AppData", "Local")


APPDATA = _appdata()
DRAFTS = os.path.join(APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")


def capcut_abierto():
    if MAC:
        try:
            r = subprocess.run(["pgrep", "-f", "CapCut.app/Contents/MacOS/"], capture_output=True, text=True)
        except FileNotFoundError:
            return False
        return bool(r.stdout.strip())
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True, errors="replace")
    return "CapCut.exe" in r.stdout


def tasklist_capcut(**kw):
    if not MAC:
        return subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], **kw)
    return types.SimpleNamespace(stdout="CapCut.exe" if capcut_abierto() else "", stderr="", returncode=0)


def a_papelera(rutas):
    """Devuelve las rutas que no se pudieron mover."""
    quedan = []
    if WINDOWS:
        import ctypes
        from ctypes import wintypes

        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT), ("pFrom", wintypes.LPCWSTR),
                        ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_uint16), ("fAnyOperationsAborted", wintypes.BOOL),
                        ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]

        for p in rutas:
            op = SHFILEOPSTRUCTW(wFunc=3, pFrom=os.path.abspath(p) + "\0\0", fFlags=0x40 | 0x10 | 0x4 | 0x400)
            rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
            if rc or os.path.exists(p):
                print(f"error {rc:#x} con {p}")
                quedan.append(p)
        return quedan
    for p in rutas:  # Mac: por el Finder (se puede "Devolver"); si no se puede, a ~/.Trash con la hora en el nombre
        ap = os.path.abspath(p).replace("\\", "\\\\").replace('"', '\\"')
        r = subprocess.run(["osascript", "-e", f'tell application "Finder" to delete (POSIX file "{ap}")'],
                           capture_output=True, text=True) if shutil.which("osascript") else None
        if os.path.exists(p):
            basura = os.path.join(CASA, ".Trash")
            os.makedirs(basura, exist_ok=True)
            destino = os.path.join(basura, f"{os.path.basename(p)} {time.strftime('%H.%M.%S')}")
            try:
                shutil.move(p, destino)
            except OSError as e:
                print(f"no se pudo mover {p}: {e}" + (f" ({r.stderr.strip()})" if r and r.stderr else ""))
                quedan.append(p)
    return quedan


def _fuente():
    if WINDOWS:
        return "C:/Windows/Fonts/arialbd.ttf"
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.isfile(f):
            return f
    return "/System/Library/Fonts/Helvetica.ttc"


FUENTE = _fuente()
FUENTE_FFMPEG = FUENTE.replace(":", "\\:")  # drawtext pide escapar los ":" (C\:/Windows/...)


def fuente_emoji(tam):
    """Fuente de emojis en color para la vista previa (Windows: Segoe UI Emoji). En Mac la de Apple solo abre en
    tamaños fijos: devuelve None y la vista previa usa la letra del texto (el emoji se ve como un cuadrito)."""
    if not WINDOWS:
        return None
    from PIL import ImageFont
    try:
        return ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", tam)
    except OSError:
        return None
CUDA = WINDOWS and shutil.which("nvidia-smi") is not None
WHISPER = ("cuda", "float16") if CUDA else ("cpu", "int8")


def espejo_mac(carpeta):
    if not MAC:
        return
    bases = [carpeta]
    tl = os.path.join(carpeta, "Timelines")
    if os.path.isdir(tl):
        bases += [os.path.join(tl, x) for x in os.listdir(tl) if os.path.isdir(os.path.join(tl, x))]
    n = 0
    for b in bases:
        src = os.path.join(b, "draft_content.json")
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(b, "draft_info.json"))
            n += 1
    if n:
        print(f"Mac: draft_info.json igualado a draft_content.json ({n})")


if __name__ == "__main__":
    print(f"sistema: {'Mac' if MAC else 'Windows' if WINDOWS else sys.platform}")
    print(f"proyectos de CapCut: {DRAFTS} ({'existe' if os.path.isdir(DRAFTS) else 'NO EXISTE: abre CapCut y crea un proyecto'})")
    print(f"CapCut abierto: {'sí' if capcut_abierto() else 'no'}")
    print(f"fuente de las hojas: {FUENTE} | tarjeta NVIDIA: {'sí' if CUDA else 'no'} | Whisper: {WHISPER[0]}")
