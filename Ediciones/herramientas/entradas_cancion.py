"""Entradas fuertes de una canción (para que su momento caiga en un pico del video): la subida de los 3 s siguientes contra
los 3 s anteriores, cada 0,5 s, y la forma cada 10 s. Uso: python entradas_cancion.py <canción> [...]  (VSL 15-11-2026)"""
import subprocess, sys, numpy as np, os
sys.stdout.reconfigure(encoding="utf-8")
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout
    a = np.frombuffer(raw,np.int16).astype(np.float32)/32768
    hop = 4000  # 0.5 s
    n = len(a)//hop
    db = np.array([20*np.log10(np.sqrt((a[i*hop:(i+1)*hop]**2).mean())+1e-9) for i in range(n)])
    # entrada: nivel medio de los 3 s siguientes menos el de los 3 s anteriores (subida de sección)
    sal = []
    for i in range(6, n-6):
        antes, despues = db[i-6:i].mean(), db[i:i+6].mean()
        sal.append((despues-antes, i*0.5, antes, despues))
    sal.sort(reverse=True)
    elegidos = []
    for s in sal:
        if s[0] < 4: break
        if all(abs(s[1]-e[1]) > 12 for e in elegidos):
            elegidos.append(s)
        if len(elegidos) >= 5: break
    perfil = " ".join(f"{db[i:i+20].mean():.0f}" for i in range(0, n, 20))
    print(f"== {os.path.basename(f)} ({n*0.5:.0f}s) | cada 10s: {perfil}")
    print("   entradas: " + " | ".join(f"{t:.1f}s (+{d:.1f} dB: {x:.0f}->{y:.0f})" for d,t,x,y in sorted(elegidos,key=lambda e:e[1])))
