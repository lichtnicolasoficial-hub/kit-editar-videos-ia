"""Which camera recorded the good (close-mic) voice? Compare two synchronised recordings of the same take.

Usage: python cual_es_mic.py a.wav b.wav    (16 kHz mono PCM)
A close microphone hears the voice loud and dry: high speech-to-noise ratio, more low end (proximity effect)
and a sharp drop in level right after each word (little room reverb). A phone's built-in mic a few metres away
hears more room: the level decays slowly after every word.
"""
import sys, wave
import numpy as np


def load(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768, w.getframerate()


def stats(x, sr):
    hop = sr // 100
    n = len(x) // hop
    fr = x[: n * hop].reshape(n, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    speech = db > np.percentile(db, 70)
    noise = np.percentile(db, 10)
    # reverb: average level 80 ms after the end of each loud stretch, relative to the stretch level
    drops = []
    for i in range(5, n - 10):
        if speech[i - 1] and not speech[i]:
            drops.append(db[i - 3:i].mean() - db[i + 8])
    # proximity effect: share of speech energy below 300 Hz
    lows = []
    for i in np.where(speech)[0][::7]:
        seg = x[i * hop: i * hop + 1024]
        if len(seg) < 1024:
            continue
        sp = np.abs(np.fft.rfft(seg * np.hanning(1024))) ** 2
        f = np.fft.rfftfreq(1024, 1 / sr)
        lows.append(sp[(f > 80) & (f < 300)].sum() / sp[(f > 80) & (f < 4000)].sum())
    return {"voz_db": np.percentile(db, 95), "ruido_db": noise, "voz_menos_ruido": np.percentile(db, 95) - noise,
            "caida_tras_palabra_db": float(np.median(drops)), "graves_pct": 100 * float(np.median(lows))}


res = {}
for p in sys.argv[1:3]:
    x, sr = load(p)
    res[p] = stats(x, sr)
    s = res[p]
    print(f"{p}: voz {s['voz_db']:.1f} dB | ruido {s['ruido_db']:.1f} dB | voz-ruido {s['voz_menos_ruido']:.1f} dB | "
          f"caida tras palabra {s['caida_tras_palabra_db']:.1f} dB | graves {s['graves_pct']:.0f}%")
a, b = sys.argv[1:3]
# Decisive in every take so far (Reel 5/6 Persona, Videos 8-10 Persona): the external mic's file has an almost digital
# silence between words (noise ~ -87..-92 dB) while the phone mic hears the room (~ -56..-67 dB).
gap = res[a]["voz_menos_ruido"] - res[b]["voz_menos_ruido"]
print("MICROFONO:", a if gap > 0 else b, f"(voz sobre ruido {abs(gap):.0f} dB mejor)" + ("" if abs(gap) >= 15 else "  ** DUDOSO: confirmar con el usuario **"))
