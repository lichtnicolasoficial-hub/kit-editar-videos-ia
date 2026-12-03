"""Check an edit for repeated/extra speech: transcribe the cut audio verbatim and diff it against the subtitles.

Usage: python verify_cut.py <plan.json> <voice_16k.wav aligned to the master camera> <out.json>
Whisper tends to drop disfluencies ("no, no...", restarts), so the plan can keep audio that the subtitles don't
show. Here the edited audio is re-transcribed with a prompt that encourages verbatim output, then aligned to the
intended words: insertions are speech that is in the cut but not in the script.
"""
import difflib, json, os, re, sys, wave
import numpy as np
from faster_whisper import WhisperModel

plan = json.load(open(sys.argv[1], encoding="utf-8"))
with wave.open(sys.argv[2]) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)

parts = [x[int(c["src4225_start"] * sr): int(c["src4225_start"] * sr) + int(c["t_dur_us"] / 1e6 * sr)] for c in plan["timeline"]]
cut = np.concatenate(parts)
cut_path = sys.argv[3].replace(".json", ".wav")
with wave.open(cut_path, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(cut.tobytes())

# 16-11-2026: en la GPU (RTX 3050) con whisper_gpu.modelo(), que vuelve solo al procesador si falla; antes iba siempre
# a "cpu"/int8 y era lo más lento de procesar.sh (anuncios 17-22)
from whisper_gpu import modelo
model = modelo("large-v3-turbo")
segs, _ = model.transcribe(
    cut_path, language="es", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
    initial_prompt="Eh... bueno, o sea, no, no, este... la, la gente. Así que, así que no. Transcripción literal con repeticiones.",
)
heard = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]


def norm(t):
    return re.sub(r"[^\wáéíóúñü]", "", t.lower())


script = [w["w"] for c in plan["timeline"] for w in c["words"]]  # everything spoken, incl. words shown as emphasis texts
a = [norm(w) for w in script]
b = [norm(w["w"]) for w in heard]
sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
issues = []
for op, i0, i1, j0, j1 in sm.get_opcodes():
    if op == "equal":
        continue
    issues.append({
        "tipo": {"insert": "extra en el audio", "delete": "falta en el audio", "replace": "distinto"}[op],
        "t": round(heard[j0]["s"], 2) if j0 < len(heard) else None,
        "guion": " ".join(script[i0:i1]), "audio": " ".join(w["w"] for w in heard[j0:j1]),
    })
json.dump({"heard": heard, "issues": issues}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# timeline-timed words of the final audio: plan_edit.py uses them for the subtitles when present
sig = [[round(c["src4225_start"], 3), c["t_dur_us"]] for c in plan["timeline"]]
json.dump({"timeline_sig": sig, "words": heard},
          open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[3])),
                            os.path.basename(sys.argv[3]).replace("verificacion", "palabras")), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"palabras guion={len(a)} audio={len(b)} similitud={sm.ratio():.3f}")
for it in issues:
    print(f"  {it['t']}s [{it['tipo']}] guion: '{it['guion']}' | audio: '{it['audio']}'")
