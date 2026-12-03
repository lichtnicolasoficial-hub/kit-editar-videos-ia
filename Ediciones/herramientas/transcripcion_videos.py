"""Baja videos de Instagram (o cualquier link que yt-dlp soporte) y les arma la ficha en "Transcripción de videos".

Uso: python transcripcion_videos.py <link> [<link> ...]
     python transcripcion_videos.py "<video.mp4>|<link>|<cuenta>"   (video bajado a mano; link y cuenta opcionales)
Los links se limpian de parámetros de rastreo (?utm_source=…&srtk=…) antes de bajar.

Por cada link crea la carpeta "NN - cuenta" con:
  video.mp4, info.json (datos del post), audio.wav,
  transcripcion_original.txt / .json (Whisper large-v3-turbo, idioma detectado solo),
  planos.jpg (un cuadro por plano, con su segundo), gancho.jpg (0 a 3 s cada medio segundo),
  cuadros/ (un cuadro por segundo, para leer el texto en pantalla), cortes.txt,
  ficha.md (la plantilla con los datos ya puestos; traducción, desglose y plantilla para recrear quedan para completar)
y agrega la fila en indice.md. Si el link ya se procesó, lo salta.
"""
import glob, json, os, re, shutil, subprocess, sys

import yt_dlp

BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Transcripción de videos")
HERR = os.path.dirname(os.path.abspath(__file__))
FF, FP = shutil.which("ffmpeg"), shutil.which("ffprobe")
FONT = __import__("plataforma").FUENTE_FFMPEG


def limpio(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", str(s or "")).strip()[:40] or "sin-nombre"


def ya_procesado(vid):
    for f in glob.glob(os.path.join(BASE, "*", "info.json")):
        try:
            if json.load(open(f, encoding="utf-8")).get("id") == vid:
                return os.path.dirname(f)
        except Exception:
            pass
    return None


def bajar(link, dst):
    base = {"outtmpl": os.path.join(dst, "video.%(ext)s"), "format": "bv*+ba/b", "merge_output_format": "mp4",
            "quiet": True, "no_warnings": True, "noplaylist": True}
    errores = []
    for navegador in (None, "chrome", "edge", "firefox"):
        opts = dict(base)
        if navegador:
            opts["cookiesfrombrowser"] = (navegador,)
        try:
            with yt_dlp.YoutubeDL(opts) as y:
                info = y.extract_info(link, download=True)
            if info.get("_type") == "playlist" and info.get("entries"):
                info = info["entries"][0]
            return info, navegador
        except Exception as e:
            errores.append(f"{navegador or 'sin cookies'}: {str(e).splitlines()[0][:160]}")
            for f in glob.glob(os.path.join(dst, "video.*")):
                os.remove(f)
    raise RuntimeError("no se pudo bajar:\n  " + "\n  ".join(errores))


_MODELO = None


def transcribir(wav):
    # 14-11-2026: con WhisperModel(device="cuda") directo faltaban las DLL de cuBLAS/cuDNN y caía al procesador
    # (~10 min por reel). whisper_gpu las registra; el modelo se carga una vez para todos los links.
    global _MODELO
    if _MODELO is None:
        sys.path.insert(0, HERR)
        from whisper_gpu import modelo
        _MODELO = modelo()
    segs, info = _MODELO.transcribe(wav, vad_filter=True, beam_size=5)
    segs = list(segs)
    return [{"ini": round(s.start, 2), "fin": round(s.end, 2), "texto": s.text.strip()} for s in segs], info.language


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def desde_archivo(arg, dst):
    """'video.mp4|link|cuenta' (link y cuenta opcionales): el video ya bajado a mano. Instagram bloquea las descargas
    sin sesión después de unas cuantas ("exceeded the rate-limit for accessing posts anonymously", 14-11-2026)."""
    ruta, link, cuenta = (arg.split("|") + ["", ""])[:3]
    link = link.split("?")[0]  # sin parámetros de rastreo
    shutil.copy2(ruta, os.path.join(dst, "video.mp4"))
    m = re.search(r"/(?:reel|p)/([\w-]+)", link)
    return {"id": m.group(1) if m else os.path.splitext(os.path.basename(ruta))[0], "webpage_url": link or ruta,
            "channel": cuenta or None, "uploader_id": None, "uploader": None}, "archivo local"


def procesar(link):
    os.makedirs(BASE, exist_ok=True)
    tmp = os.path.join(BASE, "_bajando")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    local = os.path.isfile(link.split("|")[0])
    if not local:
        link = link.split("?")[0]
    info, nav = desde_archivo(link, tmp) if local else bajar(link, tmp)
    if local:
        link = info["webpage_url"]
    previo = ya_procesado(info.get("id"))
    if previo:
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"ya estaba: {previo}")
        return previo
    nums = [int(m.group(1)) for d in os.listdir(BASE) if (m := re.match(r"(\d+) - ", d))]
    nn = max(nums, default=0) + 1
    cuenta = limpio(info.get("channel") or info.get("uploader_id") or info.get("uploader"))
    out = os.path.join(BASE, f"{nn:02d} - {cuenta}")
    os.rename(tmp, out)
    video = os.path.join(out, "video.mp4")
    if not os.path.exists(video):
        video = glob.glob(os.path.join(out, "video.*"))[0]
    claves = ("id", "webpage_url", "channel", "uploader", "uploader_id", "title", "description", "duration",
              "view_count", "like_count", "comment_count", "upload_date", "width", "height")
    datos = {k: info.get(k) for k in claves}
    datos["link"] = link
    json.dump(datos, open(os.path.join(out, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[{nn:02d}] bajado ({nav or 'sin cookies'}) -> {out}")

    # medidas reales del archivo
    p = json.loads(subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height:format=duration", "-of", "json", video],
                                  capture_output=True, text=True).stdout)
    w, h = p["streams"][0]["width"], p["streams"][0]["height"]
    dur = float(p["format"]["duration"])

    # audio + transcripción
    wav = os.path.join(out, "audio.wav")
    subprocess.run([FF, "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    segs, idioma = transcribir(wav)
    json.dump({"idioma": idioma, "segmentos": segs}, open(os.path.join(out, "transcripcion_original.json"), "w",
                                                          encoding="utf-8"), ensure_ascii=False, indent=1)
    lineas = [f"[{mmss(s['ini'])}–{mmss(s['fin'])}] {s['texto']}" for s in segs] or ["(sin voz detectada)"]
    open(os.path.join(out, "transcripcion_original.txt"), "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    print(f"[{nn:02d}] transcrito ({idioma}, {len(segs)} frases)")

    # cortes y hoja de planos (analizar_trailer.py)
    r = subprocess.run([sys.executable, os.path.join(HERR, "analizar_trailer.py"), video, out],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    open(os.path.join(out, "cortes.txt"), "w", encoding="utf-8").write(r.stdout + r.stderr)
    hoja = os.path.join(out, "video_planos.jpg")
    if os.path.exists(hoja):
        os.replace(hoja, os.path.join(out, "planos.jpg"))
    resumen = (r.stdout.splitlines() or [""])[0]
    m = re.search(r"\| (\d+) planos \| plano medio ([\d.]+)s .* (\d+) cortes/min", resumen)
    planos = f"{m.group(1)} · plano medio {m.group(2)} s · {m.group(3)} cortes/min" if m else "ver cortes.txt"
    # cambios finos: jump cuts con el mismo encuadre o textos que entran (el detector de planos no los ve)
    rf = subprocess.run([FF, "-hide_banner", "-i", video, "-vf", "scale=270:-2,select='gt(scene,0.04)',metadata=print",
                         "-an", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    finos = [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", rf.stderr)]
    with open(os.path.join(out, "cortes.txt"), "a", encoding="utf-8") as f:
        f.write(f"\ncambios finos (jump cuts o textos, revisar cuadro a cuadro): {len(finos)}\n"
                + " ".join(f"{t:.2f}" for t in finos) + "\n")
    planos += f" · {len(finos)} cambios finos (jump cuts o textos)"

    # gancho (0–3,5 s cada medio segundo) y un cuadro por segundo
    subprocess.run([FF, "-v", "error", "-y", "-t", "3.5", "-i", video, "-vf",
                    f"fps=2,scale=-2:480,drawtext=fontfile='{FONT}':text='%{{pts\\:flt}}':x=4:y=4:fontsize=22:"
                    "fontcolor=yellow:box=1:boxcolor=black@0.6,tile=7x1", "-frames:v", "1",
                    os.path.join(out, "gancho.jpg")], check=True)
    cu = os.path.join(out, "cuadros")
    os.makedirs(cu, exist_ok=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", video, "-vf", "fps=1,scale=-2:960", "-q:v", "3",
                    "-start_number", "0", os.path.join(cu, "s%03d.jpg")], check=True)

    # ficha.md desde la plantilla
    fecha = info.get("upload_date") or ""
    fecha = f"{fecha[6:8]}-{fecha[4:6]}-{fecha[:4]}" if len(fecha) == 8 else "?"
    caption = (info.get("description") or "(sin caption)").replace("\n", "\n> ")
    valores = {"NN": f"{nn:02d}", "CUENTA": cuenta, "LINK": info.get("webpage_url") or link, "FECHA": fecha,
               "DURACION": f"{dur:.1f}", "FORMATO": f"{w}×{h} ({'vertical' if h > w else 'horizontal'})",
               "IDIOMA": idioma, "VISTAS": info.get("view_count") or "?", "LIKES": info.get("like_count") or "?",
               "COMENTARIOS": info.get("comment_count") or "?", "PLANOS": planos, "CAPTION": caption,
               "TRANSCRIPCION": "\n".join(f"- {l}" for l in lineas)}
    ficha = open(os.path.join(BASE, "_plantilla.md"), encoding="utf-8").read()
    for k, v in valores.items():
        ficha = ficha.replace("{" + k + "}", str(v))
    open(os.path.join(out, "ficha.md"), "w", encoding="utf-8").write(ficha)

    # índice
    idx = os.path.join(BASE, "indice.md")
    with open(idx, "a", encoding="utf-8") as f:
        f.write(f"| {nn:02d} | @{cuenta} | | | | | | | | pendiente desglose | {valores['LINK']} |\n")
    print(f"[{nn:02d}] listo: {planos}")
    return out


if __name__ == "__main__":
    for l in sys.argv[1:]:
        try:
            procesar(l)
        except Exception as e:
            print(f"ERROR con {l}: {e}")
