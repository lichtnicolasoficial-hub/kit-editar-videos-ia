# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Mide, cuadro a cuadro, donde estan la cara de Persona y las cartas del collage en un reel ya armado (19-10-2026).

Uso:  python medir_cara.py "<proyecto>" <workdir>       (CapCut puede estar abierto: solo lee el draft)
1. plan_desde_draft -> <workdir>/plan_v5base.json (el proyecto tal como esta, con los retoques a mano).
2. Dos vistas previas sin subtitulos: _limpio.mp4 (solo ella, con el zoom suave) y _cartas.mp4 (con el collage).
3. A 10 cuadros por segundo: menton y frente con MediaPipe Face Landmarker sobre la limpia, y las cartas por
   diferencia entre las dos. Todo en fraccion del alto (0 = arriba, 1 = abajo).
Sale <workdir>/cara_v5.json: [{"t", "menton", "frente", "carta_arriba"}] (carta_arriba: borde de arriba de la carta
mas alta en la franja central del cuadro, o null si no hay cartas).
"""
import json, os, subprocess, sys
import numpy as np

H = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "herramientas")
MODELO = os.path.join(H, "modelos", "face_landmarker.task")
PROY, W = sys.argv[1], os.path.abspath(sys.argv[2])
PW, PH, FPS = 540, 960, 10


def correr(*a):
    subprocess.run([sys.executable, *a], check=True, cwd=H)


def cuadros(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={PW}:{PH}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, PH, PW, 3)


def main():
    correr(os.path.join(H, "plan_desde_draft.py"), PROY, W, "plan_v5base.json")
    plan = json.load(open(os.path.join(W, "plan_v5base.json"), encoding="utf-8"))
    limpio = dict(plan, subtitles=[], imagenes=[], emphasis=[])
    cartas = dict(plan, subtitles=[], emphasis=[])
    json.dump(limpio, open(os.path.join(W, "_plan_limpio.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(cartas, open(os.path.join(W, "_plan_cartas.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for plan_f, mp4 in (("_plan_limpio.json", "_limpio.mp4"), ("_plan_cartas.json", "_cartas.mp4")):
        if "--reusar" in sys.argv and os.path.exists(os.path.join(W, mp4)):
            continue  # misma vista previa de antes (el proyecto no cambio)
        correr(os.path.join(H, "preview_mixtos.py"), W, plan_f, mp4)
    a, b = cuadros(os.path.join(W, "_limpio.mp4")), cuadros(os.path.join(W, "_cartas.mp4"))
    n = min(len(a), len(b))

    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODELO), num_faces=1, running_mode=vision.RunningMode.VIDEO))
    filas = []
    x0, x1 = int(PW * 0.12), int(PW * 0.88)  # franja central, donde va el subtitulo
    for i in range(n):
        r = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a[i])),
                                 int(i * 1000 / FPS))
        menton = frente = None
        if r.face_landmarks:
            ys = [p.y for p in r.face_landmarks[0]]
            menton, frente = round(max(ys), 4), round(min(ys), 4)
        dif = np.abs(a[i].astype(np.int16) - b[i].astype(np.int16)).max(axis=2)[:, x0:x1] > 40
        filas_carta = np.where(dif.mean(axis=1) > 0.04)[0]
        # solo las cartas del pecho: las escenas de pelicula van arriba de la cabeza y no estorban al subtitulo
        filas_carta = filas_carta[filas_carta > (menton or 0.45) * PH]
        carta = round(float(filas_carta.min()) / PH, 4) if len(filas_carta) else None
        filas.append({"t": round(i / FPS, 2), "menton": menton, "frente": frente, "carta_arriba": carta})
    json.dump(filas, open(os.path.join(W, "cara_v5.json"), "w", encoding="utf-8"), indent=0)
    m = [f["menton"] for f in filas if f["menton"] is not None]
    sin = sum(f["menton"] is None for f in filas)
    print(f"{PROY}: {n} cuadros, menton min {min(m):.3f} / mediana {np.median(m):.3f} / p99 {np.percentile(m, 99):.3f}"
          f" / max {max(m):.3f}, sin cara {sin}")


if __name__ == "__main__":
    main()
