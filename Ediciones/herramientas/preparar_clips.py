"""Prepare raw clips for editing: 16 kHz mono wav + transcription (faster-whisper, chunked) per clip, one after another.

Usage: python preparar_clips.py <workdir> <clip.MOV> [<clip.MOV> ...]
Writes <workdir>/<clip>.wav and <workdir>/transcripcion_<clip>.json (the first clip also as transcripcion.json).
"""
import os, subprocess, sys

W = os.path.abspath(sys.argv[1])
os.makedirs(W, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
for k, clip in enumerate(sys.argv[2:]):
    name = os.path.splitext(os.path.basename(clip))[0]
    wav = os.path.join(W, name + ".wav")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)
    out = os.path.join(W, f"transcripcion_{name}.json")
    if not os.path.exists(out):
        subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "transcribe.py"), wav, out], check=True)
    if k == 0:
        import shutil
        shutil.copy(out, os.path.join(W, "transcripcion.json"))
    print("listo", name, flush=True)
