"""Transcribe a WAV with word timestamps, chunk by chunk. Usage: python transcribe.py in.wav out.json [model]

The audio is split at pauses (>= 0.6 s of silence) into chunks of at most ~20 s and each chunk is transcribed on
its own. Transcribing the whole take at once let Whisper merge restarts ("Esta es la única matemática...
[pause] Esta es la única matemática...") into one sentence with a stretched word, hiding repeated takes.
"""
import json, sys, time, wave
import numpy as np
from whisper_gpu import modelo

src, dst = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else "large-v3-turbo"
PROMPT = "Eh... bueno, o sea, no, no, este... la, la gente. Así que, así que no. Transcripción literal con repeticiones."

with wave.open(src) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = sr // 100
n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-9)
active = db > -45

# speech islands separated by >= 0.6 s of silence
islands, start, last = [], None, -100
for i, a in enumerate(active):
    if a:
        if start is None:
            start = i
        elif i - last > 60:
            islands.append((start, last + 1)); start = i
        last = i
if start is not None:
    islands.append((start, last + 1))
# group islands into chunks <= 20 s, always cutting inside a pause
chunks = []
for s0, s1 in islands:
    if chunks and (s1 - chunks[-1][0]) <= 2000 and s0 - chunks[-1][1] < 150:
        chunks[-1] = (chunks[-1][0], s1)
    else:
        chunks.append((s0, s1))
# each restart sits after a pause: split chunks at every pause >= 0.6 s so a retake starts its own chunk
final = []
for c0, c1 in chunks:
    inner = [isl for isl in islands if isl[0] >= c0 and isl[1] <= c1]
    for isl in inner:
        final.append(isl)

t0 = time.time()
model = modelo(model_name)          # GPU si se puede (12-11-2026: 2,4 min en vez de ~1 h), si no el procesador
print(f"model loaded in {time.time()-t0:.0f}s | {len(final)} tramos de voz", flush=True)
out = []
for s0, s1 in final:
    a = max(0, s0 / 100 - 0.25)
    b = min(len(x) / sr, s1 / 100 + 0.25)
    if b - a < 0.3:
        continue
    segs, _ = model.transcribe(x[int(a * sr): int(b * sr)], language="es", word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False, initial_prompt=PROMPT)
    for s in segs:
        words = [{"w": w.word, "s": round(a + w.start, 3), "e": round(a + w.end, 3), "p": round(w.probability, 3)} for w in s.words]
        if not words:
            continue
        out.append({"start": words[0]["s"], "end": words[-1]["e"], "text": s.text.strip(), "words": words})
        print(f"[{words[0]['s']:7.2f} - {words[-1]['e']:7.2f}] {s.text.strip()}", flush=True)

json.dump({"duration": len(x) / sr, "segments": out}, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"done in {time.time()-t0:.0f}s", flush=True)
