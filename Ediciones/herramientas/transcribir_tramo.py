"""Transcribe short stretches of a WAV on their own (Whisper merges restarts inside long segments).

Usage: python transcribir_tramo.py <wav> <start>-<end> [<start>-<end> ...]   (seconds)
"""
import sys, wave
import numpy as np
from faster_whisper import WhisperModel

w = wave.open(sys.argv[1]); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
for span in sys.argv[2:]:
    a, b = map(float, span.split("-"))
    segs, _ = model.transcribe(x[int(a * sr): int(b * sr)], language="es", word_timestamps=True, beam_size=5,
                               condition_on_previous_text=False,
                               initial_prompt="Transcripción literal con repeticiones y frases empezadas de nuevo.")
    words = [f"{wd.word.strip()}[{a + wd.start:.2f}-{a + wd.end:.2f}]" for s in segs for wd in s.words]
    print(f"== {a}-{b}: " + " ".join(words))
