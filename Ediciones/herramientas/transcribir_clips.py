"""Transcribe the audio of many event clips (to find voices worth using: lines, shouts, laughs). GPU if available.

Usage: python transcribir_clips.py <lista.json> <out.json> [--cpu]
lista.json: list of {"clip", "path"} (or plain paths). Output: {clip: [{"s", "e", "t", "p"}...]} with segment start/end
(seconds in the clip), text and mean log-probability. Clips already in out.json are skipped (resumable).
Whisper large-v3-turbo, Spanish, VAD on; audio straight from the clip with ffmpeg (16 kHz mono).
"""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, dst = sys.argv[1], sys.argv[2]
lista = json.load(open(src, encoding="utf-8"))
lista = [x if isinstance(x, dict) else {"clip": os.path.splitext(os.path.basename(x))[0], "path": x} for x in lista]
res = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else {}
if "--cpu" in sys.argv:
    model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
else:
    model = WhisperModel("large-v3-turbo", device=__import__("plataforma").WHISPER[0], compute_type=__import__("plataforma").WHISPER[1])
for i, c in enumerate(lista):
    if c["clip"] in res:
        continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", c["path"], "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs = []
    if len(x) > 16000 * 0.5:
        out, _ = model.transcribe(x, language="es", beam_size=1, vad_filter=True, condition_on_previous_text=False)
        segs = [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip(), "p": round(s.avg_logprob, 2)}
                for s in out]
    res[c["clip"]] = segs
    json.dump(res, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{i + 1}/{len(lista)} {c['clip']} {len(x) / 16000:.0f}s {len(segs)} frases", flush=True)
