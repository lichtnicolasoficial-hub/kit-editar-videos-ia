"""Pone UNA canción bajo la voz de un reel con keyframes de volumen que siguen una curva de sonoridad (regla del 26-10:
un solo segmento por canción, cambios de volumen con keyframes).

Uso: python musica_curva.py <carpeta> "<canción>" <desde_s> "<t:lufs,t:lufs,...>" [--golpe <s_cancion>@<s_video>]
- <desde_s>: segundo de la canción que suena en el cuadro 0 del video. Con --golpe 119.5@26.23 se calcula solo:
  el segundo 119,5 de la canción cae en el segundo 26,23 del video (la subida grande sobre la frase fuerte).
- La curva dice a qué sonoridad (LUFS) debe quedar la música en cada momento del video (entre puntos, lineal; el
  último punto se mantiene hasta el final). Persona: unos -29 bajo la voz (reels 01), algo más arriba en la frase fuerte.
- Mide el nivel de la canción en ventanas de 3 s (RMS, calibrado con el LUFS integrado del tramo), suaviza la
  ganancia en 4 s (la canción conserva su respiración, solo se doma la tendencia) y la simplifica a pocos keyframes.
- Escribe plan["music"] y plan["music_segments"] (un segmento, "volumen_kf", entrada 0,3 s, fundido final 2 s que
  termina con la imagen). Respaldo en plan_antes_musica.json la primera vez.
"""
import json, os, re, shutil, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from volumen_kf import simplificar

W, SONG = sys.argv[1], sys.argv[2]
CURVA = [tuple(map(float, x.split(":"))) for x in sys.argv[4].split(",")]
p_path = os.path.join(W, "plan.json")
bk = os.path.join(W, "plan_antes_musica.json")
if not os.path.exists(bk):
    shutil.copy(p_path, bk)
p = json.load(open(p_path, encoding="utf-8"))
total = p["total_us"] / 1e6
if "--golpe" in sys.argv:
    s_song, s_vid = map(float, sys.argv[sys.argv.index("--golpe") + 1].split("@"))
    DESDE = round(s_song - s_vid, 3)
else:
    DESDE = float(sys.argv[3])
dur_song = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SONG],
                                capture_output=True, text=True).stdout)
assert DESDE >= 0 and DESDE + total <= dur_song - 0.2, f"la canción no alcanza: {DESDE}+{total:.1f} > {dur_song:.1f}"

# nivel de la canción: LUFS integrado del tramo + RMS en ventanas de 3 s para la forma
err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{DESDE}", "-t", f"{total:.2f}", "-i", SONG,
                      "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
lu_tramo = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
SR = 8000
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{DESDE}", "-t", f"{total:.2f}", "-i", SONG, "-ac", "1", "-ar", str(SR),
                      "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
tt = np.arange(0, total + 1e-9, 0.1)
win = int(1.5 * SR)
rms = np.array([20 * np.log10(np.sqrt(np.mean(x[max(0, int(t * SR) - win): int(t * SR) + win] ** 2)) + 1e-9) for t in tt])
pot = 10 ** (rms / 10)
nivel = lu_tramo + rms - 10 * np.log10(pot.mean())  # LUFS aproximado de la canción en cada instante

ct, cv = zip(*CURVA)
objetivo = np.interp(tt, ct, cv)
gan_db = objetivo - nivel
k = 40  # 4 s
gan_db = np.convolve(np.pad(gan_db, k // 2, mode="edge"), np.ones(k) / k, mode="valid")[: len(tt)]
vol = np.clip(10 ** (gan_db / 20), 0.02, 6.0)
kt, kv = simplificar(tt, vol, eps=0.01)
kf = [[round(float(t), 3), round(float(v), 4)] for t, v in zip(kt, kv)]

p["music"] = SONG
p["music_segments"] = [{"t_start": 0.0, "t_end": total, "src_start": DESDE, "measured_lufs": lu_tramo, "volume": 1.0,
                        "volumen_kf": kf, "fade_in_s": 0.3, "fade_out_s": 2.0}]
p["music_fade_out_us"] = 2_000_000
p["music_offset"] = DESDE
p["music_mode"] = "curva"
json.dump(p, open(p_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{os.path.basename(SONG)} desde {DESDE:.2f}s ({lu_tramo:.1f} LUFS en el tramo), {len(kf)} keyframes, {total:.1f}s")
for t, v in kf:
    print(f"  {t:6.2f}s  x{v:.3f} ({20 * np.log10(v):+.1f} dB)  -> canción {DESDE + t:6.1f}s")
