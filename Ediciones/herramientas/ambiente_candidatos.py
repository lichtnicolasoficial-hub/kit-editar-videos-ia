"""Which clips make a good continuous ambience bed? Transcribes each clip and reports how much clear, close speech it has.

Usage: python ambiente_candidatos.py <folder> 4464 4483 ...
A good bed has dinner murmur but few intelligible words (they would not match the picture).
"""
import os, sys
from faster_whisper import WhisperModel

SRC = sys.argv[1]
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
for n in sys.argv[2:]:
    p = os.path.join(SRC, f"IMG_{n}.MOV")
    segs, info = m.transcribe(p, language="es", vad_filter=True, word_timestamps=True)
    segs = list(segs)
    words = [w for s in segs for w in (s.words or [])]
    clear = [w for w in words if w.probability > 0.6]
    print(f"{n} dur {info.duration:.1f}s | palabras {len(words)} (claras {len(clear)}) | "
          f"{len(clear) / max(info.duration, 1):.1f} claras/s")
    for s in segs:
        print(f"   {s.start:5.1f}-{s.end:5.1f} {s.text.strip()[:90]}")
