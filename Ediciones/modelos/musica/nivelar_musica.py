# MODELO: viene de un video real. Antes de usarlo, cambia NOMBRE, rutas, tiempos y textos por los de tu proyecto.
"""Music under the voice by what is heard: each music piece is moved so that, wherever the voice speaks, the voice is at
least MIN dB over it (10th percentile of 1.5 s windows) and not more than MAX (the music stays present).
Usage: python nivelar_musica.py   (reads/writes audio.json; montaje.json for the length)"""
import json, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
MIN, MAX, WIN = 8.0, 10.0, 1.5
A = json.load(open("audio.json", encoding="utf-8")); DUR = json.load(open("montaje.json", encoding="utf-8"))["duracion"]
SR = 16000
def render(a, vol=None):
    v = a["vol"] if vol is None else vol
    c = f"atrim={a['src']:.3f}:{a['src']+a['dur']:.3f},asetpts=PTS-STARTPTS,volume={v}"
    if a.get("fade_in"): c += f",afade=t=in:d={a['fade_in']}"
    if a.get("fade_out"): c += f",afade=t=out:st={max(0, a['dur']-a['fade_out']):.3f}:d={a['fade_out']}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a["path"], "-map", "0:a:0", "-af", c, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32); out = np.zeros(int(DUR * SR) + SR, np.float32)
    i = int(a["t"] * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out
voz = sum(render(a) for a in A["voz"])
n = int(WIN * SR); K = len(voz) // n
db = lambda y: 20 * np.log10(np.sqrt((y[:K*n].reshape(K, n) ** 2).mean(1)) + 1e-9)
V = db(voz)
for a in A["musica"]:
    m = db(render(a, 1.0))
    k0, k1 = int(a["t"] / WIN) + 1, int((a["t"] + a["dur"]) / WIN) - 1
    idx = [k for k in range(k0, k1) if V[k] > -32]           # windows where Persona is talking
    if not idx:
        continue
    diff = np.percentile(V[idx] - m[idx], 10)                 # voice over the music at vol 1.0
    vol_min = 10 ** ((diff - MAX) / 20); vol_max = 10 ** ((diff - MIN) / 20)
    nuevo = round(float(min(max(a["vol"], vol_min), vol_max)), 3)
    print(f"{a['t']:7.2f}-{a['t']+a['dur']:7.2f} {a['path'].split('/')[-1][:24]:24} vol {a['vol']} -> {nuevo}  (voz sobre música: {diff - 20*np.log10(nuevo):.1f} dB)")
    a["vol"] = nuevo
json.dump(A, open("audio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
