"""Are the subtitles of a CapCut project on the voice? Rebuilds the voice exactly as the project plays it (every
*_voz.wav segment at its place), transcribes it with word times and lines each subtitle up with the word heard.
Catches subtitles left behind by hand edits (a clip lengthened or trimmed in CapCut moves the picture and the
voice, but not the text track) and subtitles whose words are not what is said.

Usage: python revisar_subs_voz.py "<project>" [<workdir for the files> = scratch] [--umbral 0.15]
Prints every subtitle that starts more than the threshold before/after its first word, and a summary.
"""
import difflib, json, os, re, subprocess, sys, unicodedata
import numpy as np

D = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
NAME = sys.argv[1]
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else os.path.join(
    os.environ.get("TEMP", "."), "revisar_subs_voz")
UMBRAL = float(sys.argv[sys.argv.index("--umbral") + 1]) if "--umbral" in sys.argv else 0.15
os.makedirs(OUT, exist_ok=True)
SR = 16000
d = json.load(open(os.path.join(D, NAME, "draft_content.json"), encoding="utf-8"))
M = {m["id"]: m for k, v in d["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}

# 1) the voice as the project plays it
total = d["duration"] / 1e6
mix = np.zeros(int(total * SR) + SR, np.float32)
cache = {}
for t in d["tracks"]:
    if t["type"] != "audio":
        continue
    for s in t["segments"]:
        m = M[s["material_id"]]
        if not m.get("path", "").endswith("_voz.wav"):
            continue
        if m["path"] not in cache:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", m["path"], "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                                 capture_output=True).stdout
            cache[m["path"]] = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        src = cache[m["path"]]
        a, n = int(s["target_timerange"]["start"] / 1e6 * SR), int(s["target_timerange"]["duration"] / 1e6 * SR)
        b = int(s["source_timerange"]["start"] / 1e6 * SR)
        piece = src[b:b + n] * s.get("volume", 1.0)
        mix[a:a + len(piece)] += piece
wav = os.path.join(OUT, re.sub(r"[^\w-]+", "_", NAME) + "_voz.wav")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=pcm, check=True)

# 2) what is heard, word by word
tr = wav[:-4] + ".json"
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "transcribe.py"), wav, tr],
               check=True, capture_output=True)
heard = [(w["w"], w["s"]) for s in json.load(open(tr, encoding="utf-8"))["segments"] for w in s["words"]]
# Whisper pulls a word's start back into the pause before it: after a pause, the word starts at the real onset
HOP = SR // 100
nfr = len(mix) // HOP
db = 20 * np.log10(np.sqrt((mix[:nfr * HOP].reshape(nfr, HOP) ** 2).mean(axis=1)) + 1e-9)
VOZ = float(np.percentile(db, 95)) - 30


def onset(t):
    i = max(0, int(t * 100) - 5)
    quiet = 0
    for j in range(i, min(nfr, i + 90)):
        if db[j] < VOZ:
            quiet += 1
        elif quiet >= 8 or j == i:  # speech after >= 80 ms of silence (or already speaking)
            return j / 100 if quiet >= 8 else t
        else:
            quiet = 0
    return t


heard = [(w, max(s, onset(s)) if db[min(nfr - 1, max(0, int(s * 100)))] < VOZ else s) for w, s in heard]


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


# 3) the subtitles, in time order, word by word
subs = []
for t in d["tracks"]:
    if t["type"] == "text":
        for s in t["segments"]:
            txt = json.loads(M[s["material_id"]]["content"])["text"]
            subs.append((s["target_timerange"]["start"] / 1e6, txt))
subs.sort()
sw, owner = [], []
for k, (a, txt) in enumerate(subs):
    for w in txt.split():
        if norm(w):
            sw.append(norm(w))
            owner.append(k)
hw = [norm(w) for w, _ in heard]
match = {}
for blk in difflib.SequenceMatcher(None, sw, hw, autojunk=False).get_matching_blocks():
    for i in range(blk.size):
        match[blk.a + i] = blk.b + i
malos, sin = [], 0
first_word = {}
for i, k in enumerate(owner):
    first_word.setdefault(k, i)
for k, (a, txt) in enumerate(subs):
    i = first_word.get(k)
    if i is None:
        continue
    if i not in match:
        sin += 1
        continue
    dt = a - heard[match[i]][1]
    if abs(dt) > UMBRAL:
        malos.append((a, dt, txt.replace("\n", " / ")))
print(f"== {NAME}: {len(subs)} subtitulos | {len(malos)} corridos (> {UMBRAL:.2f} s) | {sin} sin palabra reconocida")
for a, dt, txt in malos:
    print(f"  {a:6.2f}s  {'tarde' if dt > 0 else 'antes'} {abs(dt):.2f}s  '{txt}'")
