"""Volume keyframes for songs under voices. User, 26-10-2026: "hagamos los cambios de volumen con keyframes, vamos a manejarlo
asi a partir de ahora". One segment per song with KFTypeVolume keyframes, never a song split into stretches (steps, and a
stretch under 0.05 s was dropped and left a 1-frame hole in the music).
zonas: [(t0, t1, g)] = the song at g of its volume between t0 and t1 (a voice), with RAMPA ramps outside the zone; voices
closer than PUENTE stay down (no 0.1 s swells between the words of a burst).
  envolvente(zonas, tt)    -> gain 0..1 at each second of tt (the preview mixes with it: montar_maqueta.py)
  puntos(zonas, a, b, base) -> [[second, volume]] for build_draft's music segment "volumen_kf"
"""
import numpy as np

RAMPA, PUENTE = 0.3, 0.6


def con_puentes(zonas):
    z = [list(x) for x in sorted(zonas)]
    return z + [[x[1], y[0], max(x[2], y[2])] for x, y in zip(z, z[1:]) if 0 < y[0] - x[1] < PUENTE]


def envolvente(zonas, tt):
    env = np.ones_like(tt, dtype=np.float64)
    for d0, d1, g in con_puentes(zonas):
        r = np.clip(np.minimum((tt - (d0 - RAMPA)) / RAMPA, ((d1 + RAMPA) - tt) / RAMPA), 0, 1)
        env = np.minimum(env, 1 - (1 - g) * r)
    return env


def simplificar(t, v, eps=0.003):
    """Ramer-Douglas-Peucker: the fewest points whose straight lines stay within eps of the curve."""
    keep = np.zeros(len(t), bool); keep[[0, -1]] = True
    pila = [(0, len(t) - 1)]
    while pila:
        a, b = pila.pop()
        if b - a < 2:
            continue
        lin = v[a] + (v[b] - v[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a])
        k = int(np.argmax(np.abs(v[a + 1:b] - lin)))
        if abs(v[a + 1 + k] - lin[k]) > eps:
            keep[a + 1 + k] = True
            pila += [(a, a + 1 + k), (a + 1 + k, b)]
    return t[keep], v[keep]


def puntos(zonas, a, b, base, eps=0.003):
    tt = np.append(np.arange(a, b, 0.001), b)
    kt, kv = simplificar(tt, base * envolvente(zonas, tt), eps)
    return [[round(float(t), 4), round(float(v), 4)] for t, v in zip(kt, kv)]
