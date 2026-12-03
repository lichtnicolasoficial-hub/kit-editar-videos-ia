"""Phase A: build the edit plan (clips, cameras, zooms, subtitles, SFX, b-roll, music) for one video.

Usage: python plan_edit.py <workdir> [corta]
<workdir>/config.json describes the video (cameras, sync offset, paper edit, text fixes, SFX landings, CTA,
b-roll, music); <workdir> also holds the mic WAV and transcripcion.json. Optional: notas.json (hook title,
keyword overrides), exclusiones.json (repeats), palabras[_corta].json (verified cut words).
"corta" builds the short version from config["keep_corta"]. Writes plan.json / plan_corta.json.
"""
import json, os, re, shutil, subprocess, sys, wave
from collections import Counter
import numpy as np

WORK = sys.argv[1]
VARIANT = sys.argv[2] if len(sys.argv) > 2 else ""
SUFFIX = f"_{VARIANT}" if VARIANT else ""
CFG = json.load(open(os.path.join(WORK, "config.json"), encoding="utf-8"))
FPS = 30
SRC_DIR = CFG["carpeta"]
CAM_MIC = os.path.join(SRC_DIR, CFG["camara_mic"])  # master clock + audio
SINGLE_CAM = not CFG.get("camara_b")  # only one angle recorded (Video 6): the "B" shots become a closer framing
CAM_B = CAM_MIC if SINGLE_CAM else os.path.join(SRC_DIR, CFG["camara_b"])
CAM_B_OFFSET = 0.0 if SINGLE_CAM else CFG["offset_b"]  # t_camB = t_mic + offset (audio cross-correlation)
CLOSE_UP = CFG.get("plano_cerrado", 1.3)  # single camera: extra zoom of the fake second angle (4K source stays sharp)
MUSIC = CFG.get("musica")
FFMPEG = shutil.which("ffmpeg")

# Paper edit in master (mic camera) time: last take of every repeated line.
KEEP = [tuple(r[:2]) for r in CFG["keep_corta" if VARIANT == "corta" else "keep"]]

# ---------------------------------------------------------------- audio energy
# Cut points are measured on the audio the viewer hears. When the external mic is on camera B ("voz_camara"),
# camera A's own audio is a room mic ~8 dB quieter whose word endings sink under the threshold (Reel 5 Persona
# lost the end of "existen", "clientes"): analyse B's audio shifted onto A's clock instead.
ANALYSIS_WAV = os.path.join(WORK, CFG["wav_mic"])
if CFG.get("voz_camara") and CFG.get("camara_b") and CFG["voz_camara"] == CFG["camara_b"]:
    ANALYSIS_WAV = os.path.join(WORK, f"{os.path.splitext(CFG['voz_camara'])[0]}_en_{os.path.splitext(CFG['camara_mic'])[0]}.wav")
    if not os.path.exists(ANALYSIS_WAV):
        _off = CFG["offset_b"]
        _pre = ["-ss", f"{_off:.4f}"] if _off > 0 else []
        _af = ["-af", f"aresample=16000,adelay={round(-_off * 16000)}S"] if _off < 0 else []  # samples at 16 kHz
        subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-y", *_pre, "-i", os.path.join(CFG["carpeta"], CFG["voz_camara"]),
                        "-vn", "-ac", "1", "-ar", "16000", *_af, ANALYSIS_WAV], check=True)
with wave.open(ANALYSIS_WAV) as w:
    SR = w.getframerate()
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
HOP = SR // 100  # 10 ms
nfr = len(audio) // HOP
db = 20 * np.log10(np.sqrt((audio[: nfr * HOP].reshape(nfr, HOP) ** 2).mean(axis=1)) + 1e-9)
ACTIVE = db > -45
# "Silence" for placing a cut: well under the voice and above the room noise. A word only ends when the level stays
# under this for 60 ms; -45 dB alone fired inside the stop of a final "-to"/"-do" (favori|to, mun|do, proyec|to).
END_THR = max(float(np.percentile(db, 10)) + 15, float(np.percentile(db, 95)) - 38)


MARGEN_KEEP = float(CFG.get("margen_keep", 0.45))
PAUSE_MAX = CFG.get("pausa_max", 0.35)  # pauses shorter than this stay in the cut (testimonials: 0.9 s, fewer jump cuts)


def speech_regions(lo, hi, merge_gap=PAUSE_MAX, min_len=0.06):
    i0, i1 = max(0, int(lo * 100)), min(nfr, int(hi * 100))
    regs, start = [], None
    for i in range(i0, i1):
        if ACTIVE[i] and start is None:
            start = i
        elif not ACTIVE[i] and start is not None:
            regs.append([start / 100, i / 100]); start = None
    if start is not None:
        regs.append([start / 100, i1 / 100])
    merged = []
    for r in regs:  # merge FIRST: the short burst after a stop consonant is the last syllable, not a click
        if merged and r[0] - merged[-1][1] < merge_gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return [r for r in merged if r[1] - r[0] >= min_len]  # only isolated blips are dropped


def decay_end(t, limit):
    """First moment after t where the voice stays under END_THR for 60 ms (the real end of the last word)."""
    i, stop = int(t * 100), min(nfr - 6, int(limit * 100))
    while i < stop and not (db[i:i + 6] < END_THR).all():
        i += 1
    return min(i / 100, limit)


def decay_start(t, limit):
    """Walk back from t while the voice is still above END_THR (a soft first consonant: s-, f-, j-)."""
    i, stop = int(t * 100), max(0, int(limit * 100))
    while i > stop and db[i - 1] >= END_THR:
        i -= 1
    return max(i / 100, limit)


# ---------------------------------------------------------------- words
T = json.load(open(os.path.join(WORK, "transcripcion.json"), encoding="utf-8"))
WORDS = [{"w": w["w"].strip(), "s": w["s"], "e": w["e"]} for s in T["segments"] for w in s["words"]]

# Editor's punctuation/casing pass (Whisper splits lines without punctuation). Keyed by word start time.
TEXT_FIXES = {round(float(k), 2): v for k, v in CFG.get("correcciones_texto", {}).items()}
for wd in WORDS:
    fix = TEXT_FIXES.get(round(wd["s"], 2))
    if fix is not None:
        wd["w"] = fix
WORDS = [wd for wd in WORDS if wd["w"]]  # a fix of "" removes a token ("100" "%" -> "100%")

# Source-time intervals to drop (repeats found by verify_cut.py + repeats_to_exclusions.py).
EXCL_PATH = os.path.join(WORK, "exclusiones.json")
EXCLUDE = [(a, b) for a, b, *_ in json.load(open(EXCL_PATH, encoding="utf-8"))] if os.path.exists(EXCL_PATH) else []


def excluded(t):
    return any(a <= t <= b for a, b in EXCLUDE)


def subtract_exclusions(regs):
    out = []
    for r0, r1 in regs:
        pieces = [[r0, r1]]
        for a, b in EXCLUDE:
            nxt = []
            for p0, p1 in pieces:
                if b <= p0 or a >= p1:
                    nxt.append([p0, p1]); continue
                if a - p0 >= 0.06:
                    nxt.append([p0, a])
                if p1 - b >= 0.06:
                    nxt.append([b, p1])
            pieces = nxt
        out += pieces
    return out


def in_keep(wd, rng):
    mid = (wd["s"] + wd["e"]) / 2
    return rng[0] <= mid <= rng[1]


# seconds of breath kept after the last word of each paper-edit range: 0, the user trimmed my 0.10 s breath + pad
# back to where the voice dies (Reel 5, -0.17 s on average)
PAUSA_FIN = CFG.get("pausa_fin_frase", 0.0)
RITMO = CFG.get("ritmo", {})  # faster music -> faster cutting: {"max_clip": 4.0, "min_split": 1.6}
MAX_CLIP, MIN_SPLIT = RITMO.get("max_clip", 5.0), RITMO.get("min_split", 1.8)
STRONG = re.compile(r"[.,;:?!]$")


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def split_long(a, b, ws):
    """Split a continuous span longer than MAX_CLIP at phrase boundaries (no time removed)."""
    pieces, start = [], a
    while b - start > MAX_CLIP:
        cands = []
        for w0, w1 in zip(ws, ws[1:]):
            t = (w0["e"] + w1["s"]) / 2
            if start + MIN_SPLIT <= t <= min(start + MAX_CLIP, b - MIN_SPLIT):
                score = (2 if STRONG.search(w0["w"]) else 0) + min(w1["s"] - w0["e"], 0.3) * 3 - abs(t - (start + 3.2)) * 0.3
                if w0["w"][:1].isupper() and w1["w"][:1].isupper() and not STRONG.search(w0["w"]):
                    score -= 3  # never change camera in the middle of a name ("John | Landy")
                cands.append((score, t))
        if not cands:
            break
        t = max(cands)[1]
        pieces.append((start, t)); start = t
    pieces.append((start, b))
    return pieces


clips = []  # each: src_start, src_end, range_idx, words
for ri, rng in enumerate(KEEP):
    idxs = [i for i, wd in enumerate(WORDS) if in_keep(wd, rng)]
    first, last = idxs[0], idxs[-1]
    lo = WORDS[first - 1]["e"] + 0.03 if first > 0 else 0.0
    hi = WORDS[last + 1]["s"] - 0.03 if last + 1 < len(WORDS) else len(audio) / SR
    # The editor's range is authoritative: Whisper can stretch a neighbouring word across the pause into it
    # (Reel 13 "si", Reel 11 hook), which used to push the search window past the real start of the sentence.
    lo, hi = min(lo, rng[0]), max(hi, rng[1])
    # 21-11-2026 (anuncio C6759): con ruido de sala alto (-28 dB) todo cuenta como voz y el corte se llevaba los 0,45 s
    # de colchón enteros (ruido antes de la primera palabra): config "margen_keep" lo achica (por defecto 0,45)
    lo, hi = max(lo, rng[0] - MARGEN_KEEP), min(hi, rng[1] + MARGEN_KEEP)
    regs = speech_regions(lo, hi)
    # Only fall back to Whisper's span when no sound at all overlaps the word (very quiet syllable).
    for i in idxs:
        s, e = WORDS[i]["s"], WORDS[i]["e"]
        if not any(overlap(s, e, r[0], r[1]) > 0 for r in regs):
            regs.append([s, e])
    regs.sort()
    merged = []
    for r in regs:
        if merged and r[0] - merged[-1][1] < PAUSE_MAX:
            merged[-1][1] = max(merged[-1][1], r[1])
        else:
            merged.append(list(r))
    regs = subtract_exclusions(merged)
    # a pause inside a sentence is only removed if the voice has died out before the middle of it ("sermón,"
    # fading into the pause got its tail chopped): otherwise the pause stays and the phrase breathes
    kept = []
    for r in regs:
        if kept:
            p = kept[-1]
            mid = (p[1] + r[0]) / 2
            if (decay_end(p[1], min(hi, p[1] + 0.25)) + 0.06 > mid
                    and not any(x0 < r[0] and x1 > p[1] for x0, x1 in EXCLUDE)):
                p[1] = r[1]
                continue
        kept.append(list(r))
    regs = kept
    idxs = [i for i in idxs if not excluded((WORDS[i]["s"] + WORDS[i]["e"]) / 2)]
    # pad and clamp, without overlapping neighbours (padding never reaches back into an excluded interval)
    spans = []
    # the sentence ends at its last region WITH words: the search window can reach the first syllable of the next
    # sentence, a region without kept words that used to steal the end-of-phrase breath (Reel 15 "proteger,")
    last_k = max((k for k, r in enumerate(regs) if any(overlap(WORDS[i]["s"], WORDS[i]["e"], r[0], r[1]) > 0 for i in idxs)),
                 default=len(regs) - 1)
    for k, r in enumerate(regs):
        a = max(lo, decay_start(r[0], max(lo, r[0] - 0.20)) - 0.04)
        # cut only once the word has really died out, then (end of a sentence) a short breath: the user asked
        # three times for phrases to finish 100 % instead of an abrupt cut (Reel 5, Video 6, Video 10)
        end = decay_end(r[1], min(hi, r[1] + 0.25))
        b = min(hi, end + 0.02 + (PAUSA_FIN if k == last_k else 0.0))
        for x0, x1 in EXCLUDE:
            if x0 <= a < x1 + 0.001 or (x1 <= r[0] and x1 > a):
                a = max(a, x1)
            if x0 - 0.001 < b <= x1 or (x0 >= r[1] and x0 < b):
                b = min(b, x0)
        if k > 0:
            a = max(a, (regs[k - 1][1] + r[0]) / 2)
        if k + 1 < len(regs):
            b = min(b, (r[1] + regs[k + 1][0]) / 2)
        spans.append((a, b))
    # assign each kept word to the span it overlaps most; clamp its timing into that span
    owned = {k: [] for k in range(len(spans))}
    for i in idxs:
        s, e = WORDS[i]["s"], WORDS[i]["e"]
        k = max(range(len(spans)), key=lambda k: overlap(s, e, *spans[k]))
        if overlap(s, e, *spans[k]) > 0:
            a, b = spans[k]
            ns = max(s, a)  # Whisper may stretch a word across a pause: start it where the span starts
            owned[k].append({"w": WORDS[i]["w"], "s": ns, "e": min(max(e, ns + 0.1), b)})
    for k, (a, b) in enumerate(spans):
        ws = owned[k]
        if not ws:
            continue
        for p0, p1 in split_long(a, b, ws):
            pw = [w for w in ws if p0 - 0.01 <= (w["s"] + w["e"]) / 2 <= p1 + 0.01]
            if pw:
                clips.append({"src_start": p0, "src_end": p1, "range": ri, "words": pw, "contiguous": p0 != a})

# ---------------------------------------------------------------- shots & cameras
shots, cur = [], None
for c in clips:
    new_shot = cur is None or c["range"] != cur["range"] or cur["dur"] >= 1.8 or c["contiguous"]
    if new_shot:
        cur = {"range": c["range"], "clips": [], "dur": 0.0}
        shots.append(cur)
    cur["clips"].append(c)
    cur["dur"] += c["src_end"] - c["src_start"]

ZOOM_CYCLE = ["in", "out", "wide", "in", "out", "tight"]
cursor = 0  # frames
timeline = []
# config "zoom_suave" {"de": 1.0, "a": 1.12, "vel": 0.03}: no punches, no framing jumps (Persona, 2026-10-13: "acercamientos
# suaves para tener cierto dinamismo"). The scale drifts slowly (vel = scale units per second), each clip starts where
# the last one ended and the direction alternates (in, out, in...) between the two limits.
ZS = CFG.get("zoom_suave")
# config "sin_zooms" (18-11-2026, IMG_0226/IMG_0230: "hazlo con el 01 pero sin zooms"): every clip at the user's framing,
# no fake close-up for the single-camera "B" shots, no slow zooms and no punch on the emphasis words.
SIN_ZOOMS = bool(CFG.get("sin_zooms"))
if SIN_ZOOMS:
    ZS = None
zs_cur = ZS.get("de", 1.0) if ZS else None
for si, sh in enumerate(shots):
    cam = "A" if si % 2 == 0 else "B"
    if cam == "B" and sh["clips"][0]["src_start"] + CAM_B_OFFSET < 0.05:  # camera B wasn't rolling yet
        cam = "A"
    for ci, c in enumerate(sh["clips"]):
        nfrm = max(1, round((c["src_end"] - c["src_start"]) * FPS))
        t0 = round(cursor * 1e6 / FPS)
        t1 = round((cursor + nfrm) * 1e6 / FPS)
        cursor += nfrm
        if si == 0 and ci == 0:
            zoom = {"kind": "punch", "from": 1.0, "to": 1.22, "secs": 0.45}
        elif len(sh["clips"]) == 1:
            kind = ZOOM_CYCLE[(si - 1) % len(ZOOM_CYCLE)]
            zoom = {"in": {"kind": "kf", "from": 1.0, "to": 1.15},
                    "out": {"kind": "kf", "from": 1.18, "to": 1.0},
                    "wide": {"kind": "static", "value": 1.0},
                    "tight": {"kind": "static", "value": 1.15}}[kind]
        else:  # jump cuts inside one shot: alternate framing to hide the jump
            zoom = {"kind": "static", "value": 1.0 if ci % 2 == 0 else 1.15}
        if CFG.get("zoom_fijo") or SIN_ZOOMS:  # testimonials: one fixed framing, like the user's (no punch, no slow zooms)
            zoom = {"kind": "static", "value": 1.0}
        if ZS:
            lo, hi = ZS.get("de", 1.0), ZS.get("a", 1.12)
            sgn = 1 if len(timeline) % 2 == 0 else -1
            z_end = round(min(hi, max(lo, zs_cur + sgn * ZS.get("vel", 0.03) * nfrm / FPS)), 4)
            zoom = {"kind": "kf", "from": zs_cur, "to": z_end}
            zs_cur = z_end
        if SINGLE_CAM and cam == "B" and not SIN_ZOOMS:
            zoom = {k: (round(v * CLOSE_UP, 3) if k in ("from", "to", "value") else v) for k, v in zoom.items()}
        timeline.append({
            "shot": si, "cam": "A" if SINGLE_CAM else cam, "t_start_us": t0, "t_dur_us": t1 - t0,
            "src4225_start": c["src_start"],
            "src_start_s": c["src_start"] + (CAM_B_OFFSET if cam == "B" else 0.0),
            "zoom": zoom, "words": c["words"], "range": c["range"], "contiguous": c["contiguous"],
        })
# Breathing room after the last word (config "cola_final_s"): extend the last clip into the silence that follows,
# never into the next thing said on set ("listo", "corte"...).
tail = CFG.get("cola_final_s", 0.0)
if tail and timeline:
    last = timeline[-1]
    src_end = last["src4225_start"] + last["t_dur_us"] / 1e6
    # next SPEECH = 0.2 s of continuous sound (a breath or a click doesn't count)
    nxt = next((i / 100 for i in range(int(src_end * 100), min(nfr - 20, int((src_end + tail + 1) * 100)))
                if ACTIVE[i:i + 20].all()), None)
    ext = min(tail, (nxt - 0.12 - src_end) if nxt else tail)
    # ...and never into the next word Whisper found (Video 9 kept a short "Listo." that the sound test missed)
    nxt_word = min((wd["s"] for wd in WORDS if wd["s"] > src_end - 0.05), default=None)
    if nxt_word is not None:
        ext = min(ext, nxt_word - 0.25 - src_end)
    ext = min(ext, len(audio) / SR - 0.10 - src_end)  # never past the end of the recording (Video 10 v3 did)
    if ext > 0.1:
        add = round(ext * FPS)
        cursor += add
        last["t_dur_us"] = round(cursor * 1e6 / FPS) - last["t_start_us"]
# Closing image (config "cierre": the event poster, 5 s, like the user's testimonials): after the last word,
# music and SFX keep playing under it.
CIERRE = None
if CFG.get("cierre"):
    _c = CFG["cierre"]
    CIERRE = {"t": round(cursor / FPS, 4), "dur": _c.get("dur", 5.0), "imagen": _c["imagen"], "de_proyecto": _c.get("de_proyecto"),
              "escala": _c.get("escala")}  # pauta: 1.0625 = the whole poster visible (user's fix 2026-10-12)
    cursor += round(CIERRE["dur"] * FPS)
TOTAL_US = round(cursor * 1e6 / FPS)


# ---------------------------------------------------------------- music analysis (shared by beat sync + mix)
def analyse_song(path):
    """Decode at 8 kHz; return samples, rate, duration, 0.5 s loudness curve, window, and where the MUSIC ends.
    The end is the last TONAL moment: live recordings end in applause (loud but noise-like, high spectral
    flatness), so loudness alone would line the applause up under the CTA."""
    mus_wav = os.path.join(WORK, "_music.wav")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "8000", mus_wav], check=True)
    with wave.open(mus_wav) as w:
        msr_ = w.getframerate()
        m_ = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    win_ = msr_ // 2
    n_w = len(m_) // win_
    mdb_ = 20 * np.log10(np.sqrt((m_[: n_w * win_].reshape(-1, win_) ** 2).mean(axis=1)) + 1e-9)
    flat = np.empty(n_w)
    for i in range(n_w):
        spec = np.abs(np.fft.rfft(m_[i * win_:(i + 1) * win_] * np.hanning(win_))) ** 2 + 1e-12
        band = spec[25:1750]  # ~50 Hz - 3.5 kHz
        flat[i] = np.exp(np.mean(np.log(band))) / np.mean(band)
    tonal = np.where((mdb_ > mdb_.max() - 30) & (flat < 0.15))[0]
    end = (tonal[-1] + 1) * 0.5 + 0.5 if len(tonal) else len(m_) / msr_  # keep the last note's decay
    return m_, msr_, len(m_) / msr_, mdb_, win_, end


SONG = analyse_song(MUSIC) if MUSIC and os.path.exists(MUSIC) else None


def word_time_in_timeline(word):
    """Timeline time of the LAST occurrence of a word in the edit (the CTA keyword)."""
    t = None
    for c in timeline:
        for w in c["words"]:
            if word and word in w["w"].lower():
                t = c["t_start_us"] / 1e6 + (w["s"] - c["src4225_start"])
    return t


# Music placement known from the timeline alone:
#   "final": the song's real ending lands on the last frame;
#   "golpe": a chosen hit of the song (config "musica_golpe_s", e.g. the last big hit after a silence)
#            lands on the CTA keyword, so the song's break falls right before it.
EARLY_OFFSET = None
if SONG:
    _mode = CFG.get("musica_modo", "final")
    _final = max(0.0, SONG[5] - TOTAL_US / 1e6)
    if _mode == "final":
        EARLY_OFFSET = _final
    elif _mode == "inicio":  # from a fixed point of the song (testimonials: its start) and a fade at the end
        EARLY_OFFSET = float(CFG.get("musica_inicio_s", 0.0))
    elif _mode == "golpe":
        _kt = word_time_in_timeline(CFG["cta"]["palabra"].lower())
        EARLY_OFFSET = float(np.clip(CFG["musica_golpe_s"] - _kt, 0, SONG[2] - TOTAL_US / 1e6)) if _kt is not None else _final

# ---------------------------------------------------------------- camera changes on the music's hits
# Only camera changes that cut NO time (a long take split in two) can move freely: slide each one to the
# nearest strong music onset within 0.25 s, as long as it stays in a gap between words.
BEATS = []
if SONG and CFG.get("cortes_al_ritmo") and EARLY_OFFSET is not None:
    m_, msr_, _, _, _, end_ = SONG
    off_ = EARLY_OFFSET
    seg_ = m_[int(off_ * msr_): int((off_ + TOTAL_US / 1e6) * msr_)]
    hop_ = msr_ // 100
    nfr_ = (len(seg_) - 512) // hop_
    if nfr_ > 10:
        fr_ = np.lib.stride_tricks.as_strided(seg_, shape=(nfr_, 512), strides=(seg_.strides[0] * hop_, seg_.strides[0]))
        flux_ = np.maximum(0, np.diff(np.log1p(np.abs(np.fft.rfft(fr_ * np.hanning(512), axis=1)) * 20), axis=0)).sum(axis=1)
        flux_ -= np.convolve(flux_, np.ones(50) / 50, mode="same")
        thr_ = np.percentile(flux_, 90)
        for i in range(1, len(flux_) - 1):
            if flux_[i] > thr_ and flux_[i] >= flux_[i - 1] and flux_[i] >= flux_[i + 1] and (not BEATS or i / 100 - BEATS[-1] > 0.25):
                BEATS.append(i / 100)
moved_to_beat = 0
if BEATS:
    beats_np = np.array(BEATS)
    for k in range(1, len(timeline)):
        cur_, prev_ = timeline[k], timeline[k - 1]
        if not cur_["contiguous"]:
            continue
        T = cur_["t_start_us"] / 1e6
        ws_ = prev_["words"] + cur_["words"]
        best_, best_d = None, 0.08  # only move if a hit is within 80 ms of a word gap
        for w0, w1 in zip(ws_, ws_[1:]):
            g = (w0["e"] + w1["s"]) / 2 - prev_["src4225_start"] + prev_["t_start_us"] / 1e6  # gap -> timeline
            if abs(g - T) > 0.25:
                continue
            d = np.abs(beats_np - g).min()
            if d < best_d:
                best_, best_d = g, d
        if best_ is None:
            continue
        delta_f = round((best_ - T) * FPS)
        new_prev = prev_["t_dur_us"] + round(delta_f * 1e6 / FPS)
        new_cur = cur_["t_dur_us"] - round(delta_f * 1e6 / FPS)
        if delta_f == 0 or min(new_prev, new_cur) < 1.2e6:
            continue
        ds = delta_f / FPS
        cut_try = cur_["src4225_start"] + ds
        if not [w for w in ws_ if (w["s"] + w["e"]) / 2 < cut_try] or not [w for w in ws_ if (w["s"] + w["e"]) / 2 >= cut_try]:
            continue
        prev_["t_dur_us"], cur_["t_dur_us"] = new_prev, new_cur
        cur_["t_start_us"] += round(delta_f * 1e6 / FPS)
        cur_["src4225_start"] += ds
        cur_["src_start_s"] += ds
        cut_src = cur_["src4225_start"]
        prev_["words"], cur_["words"] = [w for w in ws_ if (w["s"] + w["e"]) / 2 < cut_src], [w for w in ws_ if (w["s"] + w["e"]) / 2 >= cut_src]
        moved_to_beat += 1


def tl_time(clip, t_src4225):
    return clip["t_start_us"] / 1e6 + (t_src4225 - clip["src4225_start"])


# ---------------------------------------------------------------- subtitles
def frame(t):
    return round(t * FPS) / FPS


PUNCT_END = re.compile(r"[.,;:?!¿¡…]$")
words_tl = []  # (text, start, end, clip_index)
for k, c in enumerate(timeline):
    for wd in c["words"]:
        a = max(c["t_start_us"] / 1e6, tl_time(c, wd["s"]))
        b = min((c["t_start_us"] + c["t_dur_us"]) / 1e6, tl_time(c, wd["e"]))
        words_tl.append([wd["w"], a, max(b, a + 0.05), k])

# Whisper capitalises the first word of every segment even mid-sentence ("...en voz alta / Porque nos").
PROPER = {"medellín", "colombia", "dios", "evento"}
SENT_END = re.compile(r"[.?!…]$")


def bare(t):
    return re.sub(r"[^\wáéíóúñü]", "", t.lower())


FUNCTION_WORDS = {"el", "la", "los", "las", "de", "del", "que", "y", "a", "al", "en", "un", "una", "con", "por", "para"}

# Subtitles from what is actually heard in the cut (verify_cut.py), when it matches this exact timeline:
# timing comes from the final audio, text/punctuation from the script wherever both agree.
TIMELINE_SIG = [[round(c["src4225_start"], 3), c["t_dur_us"]] for c in timeline]
HEARD_PATH = os.path.join(WORK, f"palabras{SUFFIX}.json")
subs_source = "transcripcion original"
if os.path.exists(HEARD_PATH):
    hj = json.load(open(HEARD_PATH, encoding="utf-8"))
    if isinstance(hj, dict) and hj.get("timeline_sig") == TIMELINE_SIG:
        import difflib

        def clip_at(t):
            for k, c in enumerate(timeline):
                if c["t_start_us"] / 1e6 <= t < (c["t_start_us"] + c["t_dur_us"]) / 1e6:
                    return k
            return len(timeline) - 1

        H = [[w["w"], w["s"], w["e"], clip_at((w["s"] + w["e"]) / 2)] for w in hj["words"]]
        sm = difflib.SequenceMatcher(a=[bare(x[0]) for x in words_tl], b=[bare(x[0]) for x in H], autojunk=False)
        merged_words = []
        for op, i0, i1, j0, j1 in sm.get_opcodes():
            if op == "equal" or (op == "replace" and i1 - i0 == j1 - j0):
                # the shot a word belongs to comes from the edit itself (source times), not from Whisper's timing on
                # the cut, which can put a word 0.3 s early, before the cut ("tu | relación" in the testimonial)
                for i, j in zip(range(i0, i1), range(j0, j1)):
                    k_ = words_tl[i][3]
                    c0 = timeline[k_]["t_start_us"] / 1e6
                    s_ = max(H[j][1], c0)
                    merged_words.append([words_tl[i][0], s_, max(H[j][2], s_ + 0.05), k_])
            elif op == "replace":
                # a misheard word ("egoísta" -> "voy a esta"): keep the script's text over the heard span
                s0, s1, n = H[j0][1], H[j1 - 1][2], i1 - i0
                merged_words += [[words_tl[i][0], s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n, H[j0][3]]
                                 for k, i in enumerate(range(i0, i1))]
            elif op == "insert":
                merged_words += [h for h in H[j0:j1] if bare(h[0])]  # a lone "%" heard after "100%" is not a word
        words_tl = merged_words
        subs_source = "audio del corte (verificado)"

# CTA: "comenta la palabra <clave>" -> stacked "comenta" / "la palabra" + big "<CLAVE>"
CTA_WORD = CFG["cta"]["palabra"].lower() if CFG.get("cta") else None
cta_i = next((i for i in range(len(words_tl) - 3) if words_tl[i][0].lower().startswith("comenta")
              and words_tl[i + 2][0].lower().startswith("palabra")), None) if CTA_WORD else None
if CTA_WORD is None:  # video without a call to action (ends on a reflection)
    cta_i, ev_i, emphasis = len(words_tl), None, []
elif cta_i is not None:
    ev_i = next(i for i in range(cta_i, len(words_tl)) if CTA_WORD in words_tl[i][0].lower())
    emphasis = [
        {"text": "comenta", "start": words_tl[cta_i][1], "end": words_tl[ev_i][1] + 0.05, "scale": 1.8, "y": 0.035},
        {"text": "la palabra", "start": words_tl[cta_i + 1][1], "end": words_tl[ev_i][1] + 0.05, "scale": 1.52, "y": -0.06},
    ]
else:  # other CTAs ("dale al botón de seguir"): only the keyword grows, no stacked "comenta / la palabra"
    ev_i = max(i for i, w in enumerate(words_tl) if CTA_WORD in w[0].lower())
    cta_i = ev_i
    emphasis = []
if ev_i is not None:
    keyword = {"text": CFG["cta"].get("texto", f"\"{CTA_WORD.upper()}\""), "start": words_tl[ev_i][1] - 0.05, "end": words_tl[ev_i][2] + 0.3}
    skip = set(range(cta_i, ev_i + 1))
else:
    keyword, skip = None, set()
CTA_T = words_tl[cta_i][1] if cta_i < len(words_tl) else words_tl[-1][2] + 1.0  # nothing is placed past the CTA

# ---------------------------------------------------------------- SFX landings (risers land on section starts)
def phrase_time(*tokens):
    toks = [t.lower() for t in tokens]
    for i in range(len(words_tl) - len(toks) + 1):
        if all(re.sub(r"[^\wáéíóúñ]", "", words_tl[i + j][0].lower()) == toks[j] for j in range(len(toks))):
            return words_tl[i][1]
    raise ValueError(tokens)


SFX_CFG = CFG["sfx_corta"] if VARIANT == "corta" and "sfx_corta" in CFG else CFG["sfx"]  # short version: lighter sound design
# entries: [name, landing phrase, volume or level ("suave"/"medio"/"fuerte"), optional mode "pico"/"inicio"]; "__cta__" = keyword
SFX = [(e[0], tuple(e[1]), e[2], e[3] if len(e) > 3 else None) for e in SFX_CFG]
PEAKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "sfx_picos.json"), encoding="utf-8"))
START_MODE = {"[RISER] Goon-dong ..."}  # long drones the user starts ON the phrase; everything else: peak on the phrase


# The user's SFX files differ by ~30 dB in level; a named level sets the peak each one reaches, so none sticks out.
LEVELS = {"suave": -30.0, "medio": -25.0, "fuerte": -20.0}


def sfx_item(name, land, vol, kind, mode=None):
    pk = PEAKS[name]
    if isinstance(vol, str):
        vol = round(float(np.clip(10 ** ((LEVELS[vol] - pk["pico_db"]) / 20), 0.05, 2.0)), 3)
    return {"name": name, "land": frame(land), "volume": vol, "tipo": kind, "path": pk["path"], "dur": pk["dur"],
            "pico": pk["pico"], "modo": mode or ("inicio" if name in START_MODE else "pico")}


def phrase_time_or_none(toks):
    try:
        return phrase_time(*toks)
    except ValueError:
        return None


sfx_plan = []
for name, toks, vol, mode in SFX:
    if toks == ("__cierre__",):  # lands on the closing poster
        land = CIERRE["t"] if CIERRE else None
    else:
        land = (keyword["start"] if keyword else None) if toks == ("__cta__",) else phrase_time_or_none(toks)
    if land is not None:  # a phrase may be missing from the short version
        sfx_plan.append(sfx_item(name, land, vol, "subida", mode))
EMPH_SFX = CFG.get("sfx_enfasis", [["Woosh Effect 19.wav", 0.3]])  # rotated so emphasis hits don't all sound the same

# ---------------------------------------------------------------- b-roll inserts (overlay track, muted)
broll_plan = []
for b in CFG.get("broll", []):
    t = phrase_time_or_none(b["frase"])
    if t is None:
        continue
    t0 = frame(t - 0.05)
    dur = min(b["dur"], CTA_T - 0.5 - t0)  # never over the CTA
    if CIERRE:
        dur = min(dur, CIERRE["t"] - t0)  # nor over the closing poster
    if dur < 0.8 or any(t0 < x["t"] + x["dur"] - 1e-3 and x["t"] < t0 + dur - 1e-3 for x in broll_plan):  # back-to-back is fine
        continue
    src = b.get("src", max(0.0, b["clip_dur"] * 0.4 - dur / 2))
    broll_plan.append({"path": b["clip"], "t": t0, "dur": frame(dur), "src": round(src, 3), "w": b["w"], "h": b["h"],
                       "frase": " ".join(b["frase"])})

# ---------------------------------------------------------------- keyword highlight + emphasis moments
NOTES_PATH = os.path.join(WORK, "notas.json")
NOTES = json.load(open(NOTES_PATH, encoding="utf-8")) if os.path.exists(NOTES_PATH) else {}
HL_COLOR = NOTES.get("color_resaltado")  # None = sin color (decision del usuario 2026-10-11); las palabras clave solo guian el enfasis
ANIM = CFG.get("animaciones", {})  # CapCut text animations by name (estilo/animaciones.json): title in/out, CTA keyword in
STOP = FUNCTION_WORDS | {
    "es", "son", "eres", "ser", "estar", "está", "estás", "tiene", "tienes", "hay", "muy", "más", "menos", "cuando", "porque",
    "pero", "como", "solo", "sin", "esto", "eso", "esta", "este", "ese", "esa", "todo", "toda", "todos", "cada", "vez", "nos",
    "te", "se", "le", "lo", "les", "me", "mi", "tu", "tus", "su", "sus", "yo", "tú", "no", "sí", "si", "ya", "así", "donde",
    "qué", "quién", "algo", "nada", "hacer", "hago", "haces", "hace", "puedes", "puede", "quiero", "quieres", "vamos", "va",
    "entonces", "aquí", "ahí", "allá", "otro", "otra", "uno", "las", "los", "entre", "sobre", "desde", "hasta", "dejas",
    "quizá", "quizás", "tal", "vez", "cuánto", "cuanto", "cosas", "cosa", "después", "envíe", "envío",
    "estoy", "poder", "puedo", "pueda", "tengo", "haber", "hecho", "sabe", "viene", "quien", "pasado", "cuándo", "acerca"}
NO_HL = {bare(w) for w in NOTES.get("no_resaltar", [])}
FORCE_HL = {bare(w) for w in NOTES.get("resaltar_forzar", [])}


def word_db(wd):
    c = timeline[wd[3]]
    off = c["src4225_start"] - c["t_start_us"] / 1e6
    s, e = wd[1] + off, wd[2] + off
    seg = db[int(s * 100): max(int(e * 100), int(s * 100) + 1)]
    return float(np.percentile(seg, 80)) if len(seg) else -60.0


def syllables(t):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", bare(t))))


stems = Counter(bare(w[0])[:5] for w in words_tl if len(bare(w[0])) >= 4)
cands = [i for i, w in enumerate(words_tl) if i not in skip and i < cta_i + 1 and len(bare(w[0])) >= 4
         and bare(w[0]) not in STOP and bare(w[0]) not in NO_HL and not bare(w[0]).isdigit()]
loud = {i: word_db(words_tl[i]) for i in cands}
durs = {i: (words_tl[i][2] - words_tl[i][1]) / syllables(words_tl[i][0]) for i in cands}


def z(d):
    v = np.array(list(d.values())) if d else np.array([0.0])
    mu, sd = v.mean(), v.std() + 1e-6
    return {k: (x - mu) / sd for k, x in d.items()}


zl, zd = z(loud), z(durs)
# What to highlight is mostly semantic: brand concepts that recur across the user's videos (estilo/lexico.json)
# and words repeated within this video; the voice (loudness, stretched syllables) breaks ties. Common verb
# forms ("sabes", "buscando", "competir") are rarely the word worth colouring.
LEX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "estilo", "lexico.json"), encoding="utf-8"))
LEX_MAX = max(LEX.values()) if LEX else 1.0
VERBISH = re.compile(r"(ando|iendo|ar|er|ir|aste|amos|emos|imos|rnos|rte|rlo|rla)$")


def verb_penalty(w):
    b = bare(w)
    return 1.0 if VERBISH.search(b) or (len(b) <= 6 and re.search(r"(as|es|an|en|a|e)$", b) and b not in LEX) else 0.0


score = {i: 1.2 * LEX.get(bare(words_tl[i][0]), 0) / LEX_MAX
            + 0.8 * (stems[bare(words_tl[i][0])[:5]] >= 2)
            + 0.35 * zl[i] + 0.15 * zd[i]
            + 0.25 * min(len(bare(words_tl[i][0])) - 4, 6) / 6
            - verb_penalty(words_tl[i][0])
            + (3 if bare(words_tl[i][0]) in FORCE_HL else 0)
         for i in cands}

# one highlighted word per sentence (sentences: end punctuation, a long pause or a cut between paper-edit ranges)
HL, sent = set(), []
for i, w in enumerate(words_tl):
    sent.append(i)
    nxt = words_tl[i + 1] if i + 1 < len(words_tl) else None
    end_here = (nxt is None or SENT_END.search(w[0]) or nxt[1] - w[2] > 0.6
                or timeline[nxt[3]]["range"] != timeline[w[3]]["range"])
    if end_here:
        pool = [j for j in sent if j in score]
        if len(sent) >= 3 and pool:
            HL.add(max(pool, key=lambda j: score[j]))
        sent = []

# emphasis moments: strongest highlighted words, spread out, away from the risers and the CTA
total_s = TOTAL_US / 1e6
n_emph = NOTES.get("enfasis_max", max(3, round(total_s / 12)))
landings = [s["land"] for s in sfx_plan]
EMPH = []
for i in sorted(HL, key=lambda j: (bare(words_tl[j][0]) not in FORCE_HL, -score[j])):  # editor's keywords first
    if len(EMPH) >= n_emph:  # "enfasis_max": 0 (testimonials) means none at all
        break
    t, k = words_tl[i][1], words_tl[i][3]
    c = timeline[k]
    lt = t - c["t_start_us"] / 1e6
    ok = (t >= 2.5 and t < CTA_T - 1.0 and all(abs(t - L) >= 1.5 for L in landings)
          and all(abs(t - words_tl[j][1]) >= 6.0 for j in EMPH) and 0.2 <= lt <= c["t_dur_us"] / 1e6 - 0.35
          and c["zoom"]["kind"] != "punch"
          and all(bare(words_tl[j][0])[:5] != bare(words_tl[i][0])[:5] for j in EMPH)  # never the same word twice
          and all(not (x["t"] - 0.3 <= t <= x["t"] + x["dur"] + 0.3) for x in broll_plan))  # a zoom under b-roll is invisible
    if ok:
        EMPH.append(i)
        if not SIN_ZOOMS:  # "sin_zooms": the keyword is still big (and keeps its woosh), the camera does not punch in
            c["zoom"]["punch_at"] = round(lt, 3)
        e_name, e_vol = EMPH_SFX[(len(EMPH) - 1) % len(EMPH_SFX)]
        sfx_plan.append(sfx_item(e_name, t, e_vol, "golpe"))
    if len(EMPH) >= n_emph:
        break
EMPH_SET = set(EMPH)
INDEX = {id(w): i for i, w in enumerate(words_tl)}

# hook title from the editor's notes: big text in the upper third while the hook sentence plays
title = None
if NOTES.get("titulo_gancho"):
    tg = NOTES["titulo_gancho"]
    first_end = next((w[2] for w in words_tl if SENT_END.search(w[0])), 2.0)
    txt = tg["texto"]
    hl = None
    if tg.get("resaltar"):
        p = txt.lower().find(tg["resaltar"].lower())
        if p >= 0:
            hl = [p, p + len(tg["resaltar"])]
    title = {"text": txt, "start": 0.0, "end": frame(min(3.0, max(1.8, first_end + 0.3))), "hl": hl,
             "scale": tg.get("escala", 1.75), "y": tg.get("y", 0.58),
             "anim_in": ANIM.get("titulo_entrada"), "anim_out": ANIM.get("titulo_salida")}

chunks, curc = [], []


def hl_range(text_words):
    """Char range of the highlighted word inside a chunk (punctuation left white)."""
    pos = 0
    for w in text_words:
        if INDEX.get(id(w)) in HL:
            lead = len(w[0]) - len(w[0].lstrip("¿¡\"'"))
            trail = len(w[0]) - len(w[0].rstrip(".,;:?!…\"'"))
            return [pos + lead, pos + len(w[0]) - trail]
        pos += len(w[0]) + 1
    return None


SUB_STYLE = CFG.get("estilo_subs") or {}
KEEP_CAPS = {bare(n) for n in SUB_STYLE.get("nombres", [])}


def sub_text(w):
    """Display form of a word: testimonials use CapCut-auto-caption style (lowercase, no punctuation, names kept)."""
    if SUB_STYLE.get("sin_puntuacion"):
        w = re.sub(r"[.,;:¿?¡!…\"]", "", w)
    elif SUB_STYLE.get("quitar_signos"):  # e.g. "¿¡…": the "imagen sobre el rostro" reels keep . , : like the reference
        w = re.sub("[" + re.escape(SUB_STYLE["quitar_signos"]) + "]", "", w)
    if SUB_STYLE.get("minusculas") and bare(w) not in KEEP_CAPS:
        w = w.lower()
    return w


PROPER |= KEEP_CAPS | {"persona", "persona"}  # names never start a new subtitle line ("Persona, de Persona")

# config "subs_juntas": phrases that must share one subtitle line ("ver más", "dale al botón", "17 de octubre").
# GLUE_START[i] = length of the phrase starting at word i; GLUED[i] = word i continues the phrase of word i-1.
GLUE_START, GLUED = {}, set()
_bw = [bare(w[0]) for w in words_tl]
for _ph in CFG.get("subs_juntas", []):
    _p = [bare(x) for x in _ph.split()]
    for _i in range(len(_bw) - len(_p) + 1):
        if _bw[_i:_i + len(_p)] == _p:
            GLUE_START[_i] = len(_p)
            GLUED.update(range(_i + 1, _i + len(_p)))
GLUE_ALL = GLUED | set(GLUE_START)
POS = {id(w): k for k, w in enumerate(words_tl)}


def flush():
    if curc:
        # a lone "de", "y", "que" never gets a line of its own: it joins the line before ("conscientes de")
        if (len(curc) == 1 and bare(curc[0][0]) in FUNCTION_WORDS and chunks and not chunks[-1].get("big")
                and curc[0][1] - chunks[-1]["end"] < 0.5):
            prev = chunks[-1]
            s = sub_text(curc[0][0])
            prev.update({"text": prev["text"] + " " + s, "end": curc[0][2], "words": prev["words"] + [(s, curc[0][1], curc[0][2])]})
            return
        shown = [sub_text(w[0]) for w in curc]
        chunks.append({"text": " ".join(shown), "start": curc[0][1], "end": curc[-1][2],
                       "words": [(s, w[1], w[2]) for s, w in zip(shown, curc)],
                       "hl": hl_range(curc) if not SUB_STYLE else None,
                       "enf": any(INDEX.get(id(w)) in EMPH_SET for w in curc)})


for i, wd in enumerate(words_tl):
    if i in skip:
        flush(); curc = []
        if i == ev_i:
            chunks.append({"text": keyword["text"], "start": keyword["start"], "end": keyword["end"],
                           "words": [(keyword["text"], keyword["start"], keyword["end"])], "big": True,
                           "anim_in": ANIM.get("palabra_clave_entrada")})
        continue
    if curc:
        prev = curc[-1]
        text_len = len(" ".join(w[0] for w in curc + [wd]))
        is_name_pair = prev[0][:1].isupper() and wd[0][:1].isupper() and not PUNCT_END.search(prev[0])  # "Roger Bannister"
        starts_sentence = wd[0][:1] in "¿¡" or (wd[0][:1].isupper() and bare(wd[0]) not in PROPER and not is_name_pair)
        # a camera change that removes no time (same sentence) is not a reason to break the line: the user
        # re-joined "Te | digo que dejes", "Y | tu facturación", "El | dinero compra" by hand (Reel 5 / Video 10)
        # config "subs_sobre_cortes" (25-11-2026, testimonio de Persona): when the cuts only take out pauses and "eh"
        # inside a sentence, a line may run across them ("de | una crisis", "pude | pasar", "hoy | estoy acá" were
        # left alone on screen); punctuation and real pauses still break it
        new_clip = wd[3] != prev[3] and not timeline[wd[3]]["contiguous"] and not CFG.get("subs_sobre_cortes")
        hard = PUNCT_END.search(prev[0]) or new_clip or wd[1] - prev[2] > 0.35 or starts_sentence
        if hard and len(curc) == 1 and len(bare(prev[0])) <= 3 and not PUNCT_END.search(prev[0]) and not new_clip \
                and not starts_sentence:
            hard = False  # "tu … relación de pareja": a short word before a pause waits for the next one
        if i in GLUED and not new_clip:
            curc.append(wd)  # inside a "subs_juntas" phrase: never break
            continue
        if i in GLUE_START and not hard:
            ph = words_tl[i:i + GLUE_START[i]]
            if len(curc) == 1 and (bare(curc[0][0]) in FUNCTION_WORDS or len(bare(curc[0][0])) <= 3):
                curc.append(wd)  # a lone short word ("tu", "que") rides with the phrase instead of standing alone
                continue
            if len(curc) + len(ph) > 3 or len(" ".join(w[0] for w in curc + ph)) > 18:
                carry = []  # trailing "y", "de", "en las" go with the phrase ("| y de tu nivel", "| en las cuatro áreas")
                while curc and bare(curc[-1][0]) in FUNCTION_WORDS and POS[id(curc[-1])] not in GLUE_ALL:
                    carry.insert(0, curc.pop())
                flush(); curc = carry  # the phrase does not fit: it starts the next line ("| dale al botón")
                curc.append(wd)
                continue
        if hard:
            flush(); curc = []
        else:
            closes_clause = bool(PUNCT_END.search(wd[0])) and len(curc) == 3 and text_len <= 18
            if (len(curc) >= 3 or text_len > 16) and not closes_clause and not is_name_pair:
                # never end a line on "el", "de", "que", "y": carry it to the next line ("favoritas | que cuando estoy")
                carry = [curc.pop()] if (len(curc) >= 2 and bare(curc[-1][0]) in FUNCTION_WORDS
                                         and POS[id(curc[-1])] not in GLUE_ALL) else []  # never split "en el que"
                flush(); curc = carry
    curc.append(wd)
flush()

# timing: each chunk holds until the next one (if close), snapped to frames, never overlapping
for k, ch in enumerate(chunks):
    nxt = chunks[k + 1]["start"] if k + 1 < len(chunks) else None
    end = ch["end"] + 0.15
    if nxt is not None and nxt - ch["end"] < 0.4:
        end = nxt
    if nxt is not None:
        end = min(end, nxt)
    ch["start"], ch["end"] = frame(ch["start"]), frame(end)
    if ch["end"] <= ch["start"]:
        ch["end"] = ch["start"] + 1 / FPS
for e in emphasis:
    e["start"], e["end"] = frame(e["start"]), frame(e["end"])

# Logo flash (config "logo": {"de_proyecto": "1010 (2)", "frase": ["marca", "experience"]}): when the brand is said,
# the user's ads show the Marca + LOGO images for ~0.6-0.9 s instead of that subtitle (ads 2 and 3).
LOGO = None
if CFG.get("logo"):
    _lg = CFG["logo"]
    _toks = [t.lower() for t in _lg["frase"]]
    for _i in range(len(words_tl) - len(_toks) + 1):
        if all(re.sub(r"[^\wáéíóúñ]", "", words_tl[_i + j][0].lower()) == _toks[j] for j in range(len(_toks))):
            _t0 = frame(words_tl[_i][1] - 0.03)
            _t1 = frame(max(_t0 + _lg.get("dur_min", 0.6), words_tl[_i + len(_toks) - 1][2] + 0.1))
            LOGO = {"de_proyecto": _lg["de_proyecto"], "t": _t0, "dur": round(_t1 - _t0, 4), "ajustes": _lg.get("ajustes", {}), "carpeta": _lg.get("carpeta")}
            # the subtitle saying the brand gives way to the logo; the one before stops where the logo starts
            chunks[:] = [c for c in chunks if not (c["start"] >= _t0 - 0.05 and c["start"] < _t1)]
            for c in chunks:
                if c["start"] < _t0 < c["end"]:
                    c["end"] = _t0
            break
# Event b-roll right after the logo (config "broll_tras_logo": [{clip, w, h, dur, src, rot?, escala?}, ...]):
# in the user's corrected ad the event shots play back-to-back as soon as the brand is named, over the event
# details (date, place), and the closing CTA stays on the speaker.
if LOGO and CFG.get("broll_tras_logo"):
    _t = frame(LOGO["t"] + LOGO["dur"])
    _nxt = [c["start"] for c in chunks if c["start"] >= _t - 1e-3]
    if _nxt and _nxt[0] - _t <= 0.5:
        _t = frame(_nxt[0])  # the user starts the shots with the next phrase ("un evento"), not the logo's last frame
    for b in CFG["broll_tras_logo"]:
        _d = frame(b["dur"])
        if CIERRE:
            _d = min(_d, frame(CIERRE["t"] - _t))
        if _d < 0.5:
            break
        broll_plan.append({"path": b["clip"], "t": _t, "dur": _d, "src": b.get("src", 0.0), "w": b["w"], "h": b["h"],
                           "frase": "(tras el logo)", "rot": b.get("rot"), "escala": b.get("escala")})
        _t = frame(_t + _d)
if CIERRE:  # no subtitle runs into the closing poster
    for c in chunks:
        c["end"] = min(c["end"], CIERRE["t"])


# ---------------------------------------------------------------- loudness helpers
def lufs_of_file(path, ss=None, t=None):
    cmd = [FFMPEG, "-hide_banner", "-nostats"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.3f}", "-t", f"{t:.3f}"]
    cmd += ["-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1])


# voice: the mic peaks at -1.8 dBFS, so a plain +11 dB boost in CapCut would clip.
# Render a processed copy next to the footage (compressed + loudness-normalised to -14 LUFS, true peak -1.5).
# config "voz_camara": the external mic can be plugged into camera B (Reel 5 Persona: IMG_4288). The edit keeps its
# clock (camera A), so B's audio is shifted onto it: voice(t) = camB(t + offset_b).
VOICE_SRC = CFG.get("voz_camara", CFG["camara_mic"])
VOICE_FROM_B = not SINGLE_CAM and VOICE_SRC == CFG["camara_b"]
# config "carpeta_voz": where the processed voice goes (default: next to the clip). "1112" (12-11-2026): the clip was
# on his Desktop, so the voice files go to the work folder instead of filling the Desktop.
VOICE_DIR = CFG.get("carpeta_voz") or SRC_DIR
if not os.path.isabs(VOICE_DIR):  # always absolute: CapCut does not find a relative path ("1112", 12-11-2026)
    VOICE_DIR = os.path.join(os.path.abspath(WORK), VOICE_DIR)
VOICE_DIR = os.path.abspath(VOICE_DIR)
os.makedirs(VOICE_DIR, exist_ok=True)
VOICE_WAV = os.path.join(VOICE_DIR, os.path.splitext(VOICE_SRC)[0]
                         + (f"_en_{os.path.splitext(CFG['camara_mic'])[0]}" if VOICE_FROM_B else "") + "_voz.wav")
if not os.path.exists(VOICE_WAV):
    pre, shift = [], ""
    if VOICE_FROM_B and CAM_B_OFFSET > 0:
        pre = ["-ss", f"{CAM_B_OFFSET:.4f}"]
    elif VOICE_FROM_B and CAM_B_OFFSET < 0:
        shift = f"aresample=48000,adelay={round(-CAM_B_OFFSET * 48000)}S,"
    subprocess.run([FFMPEG, "-v", "error", "-y", *pre, "-i", os.path.join(SRC_DIR, VOICE_SRC), "-vn", "-ac", "1",
                    "-af", shift + "highpass=f=80,acompressor=threshold=0.05:ratio=3:attack=10:release=120,"
                           "loudnorm=I=-14:TP=-1.5:LRA=9",
                    "-ar", "48000", "-c:a", "pcm_s16le", VOICE_WAV], check=True)
proc16 = os.path.join(WORK, "_voz16k.wav")
subprocess.run([FFMPEG, "-v", "error", "-y", "-i", VOICE_WAV, "-ac", "1", "-ar", str(SR), proc16], check=True)
with wave.open(proc16) as w:
    pv = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
# alignment check against the camera audio (must be ~0 ms), on 30 s from the middle of the take
mid = len(audio) // 2
seg_a, seg_b = audio[max(0, mid - 15 * SR): mid + 15 * SR], pv[max(0, mid - 15 * SR): mid + 15 * SR]
cc = np.fft.irfft(np.fft.rfft(np.abs(seg_a) - np.abs(seg_a).mean(), 2 ** 20) *
                  np.conj(np.fft.rfft(np.abs(seg_b) - np.abs(seg_b).mean(), 2 ** 20)), 2 ** 20)
lag = int(np.argmax(cc)); lag = lag - 2 ** 20 if lag > 2 ** 19 else lag
voice_shift_ms = lag / SR * 1000
kept = np.concatenate([pv[int(c["src4225_start"] * SR): int((c["src4225_start"] + c["t_dur_us"] / 1e6) * SR)] for c in timeline])
tmpw = os.path.join(WORK, "_kept.wav")
with wave.open(tmpw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(kept, -1, 1) * 32767).astype(np.int16).tobytes())
voice_lufs = lufs_of_file(tmpw)
voice_vol = 1.0
# takes recorded at another moment can come out much quieter even after loudnorm (Sara Blakely: first take -25 LUFS vs
# -16 for the rest; the user boosted it x2.47 by hand). Lift any clip > 4 dB under the median up to it (max +10 dB).
_clip_lufs = [lufs_of_file(VOICE_WAV, ss=c["src4225_start"], t=c["t_dur_us"] / 1e6) if c["t_dur_us"] >= 1.2e6 else None
              for c in timeline]
_ok = sorted(l for l in _clip_lufs if l is not None and l > -70)
if _ok:
    _med = _ok[len(_ok) // 2]
    for c, l in zip(timeline, _clip_lufs):
        if l is not None and l > -70 and _med - l > 4:
            c["voice_vol"] = round(min(10 ** ((_med - l) / 20), 3.16), 3)
            print(f"voz: toma en {c['t_start_us'] / 1e6:.2f}s a {l:.1f} LUFS (mediana {_med:.1f}) -> volumen x{c['voice_vol']}")

# The single-pass loudnorm can fall short: "1111" (IMG_5648, 11-11-2026) came out at -17.7 LUFS where the approved
# reels sat at -15, and the user raised the voice x1.72 (+4.7 dB, ~-13 LUFS) by hand. Lift the voice INSIDE a new file
# (gain + limiter at -2 dBFS = ~-1 dBTP; the clip stays at 1.0, rule of 26-10) up to config "voz_lufs" (default -13; null = off).
VOZ_LUFS = CFG.get("voz_lufs", -13.0)
if VOZ_LUFS is not None and voice_lufs < VOZ_LUFS - 1.0:
    _src, _gain = VOICE_WAV, VOZ_LUFS - voice_lufs
    # new path so CapCut does not reuse its cache of the old file, but the same "<clip>_voz.wav" name: revisar_sync,
    # restos_en_cortes, check_sync, retocar_proyecto and aprender_cambios find the voice by that suffix
    _dir = os.path.join(os.path.dirname(VOICE_WAV), f"voz_{round(-VOZ_LUFS)}lufs")
    os.makedirs(_dir, exist_ok=True)
    _lifted = os.path.join(_dir, os.path.basename(VOICE_WAV))
    print(f"voz: {voice_lufs:.1f} LUFS en el corte, se sube dentro del archivo con limitador ({_lifted})")
    for _pasada in range(2):  # the limiter eats ~1 dB of the gain on the peaks: a second pass adds what is missing
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", _src, "-af",
                        f"volume={_gain:.2f}dB,alimiter=limit=0.794:attack=5:release=50:level=false",
                        "-c:a", "pcm_s16le", _lifted], check=True)
        _pv = np.frombuffer(subprocess.run([FFMPEG, "-v", "error", "-i", _lifted, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                                           capture_output=True).stdout, dtype=np.int16)
        with wave.open(tmpw, "wb") as w:  # the same kept stretches, measured again on the lifted file
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(np.concatenate([_pv[int(c["src4225_start"] * SR): int((c["src4225_start"] + c["t_dur_us"] / 1e6) * SR)]
                                          for c in timeline]).tobytes())
        _got = lufs_of_file(tmpw)
        print(f"voz: +{_gain:.1f} dB -> {_got:.1f} LUFS")
        if _got >= VOZ_LUFS - 0.3:
            break
        _gain += VOZ_LUFS - _got
    VOICE_WAV, voice_lufs = _lifted, _got

# music. Default "final": the song is back-timed so its real ending lands on the last frame of the video
# (a natural ending instead of a fade). "subida": its biggest build lands on config["musica_subida_en"].
total_s = TOTAL_US / 1e6
music_segs, music_offset, mdur, music_mode = [], 0.0, 0.0, None
if MUSIC and os.path.exists(MUSIC):
    m, msr, mdur, mdb, win, song_end = SONG
    music_mode = CFG.get("musica_modo", "final")
    if music_mode == "subida":
        smooth = np.convolve(mdb, np.ones(6) / 6, mode="same")  # 3 s
        rise = np.array([smooth[min(i + 16, len(smooth) - 1)] - smooth[i] for i in range(len(smooth))])  # rise over 8 s
        peak_land = phrase_time(*CFG["musica_subida_en"])
        best = max((i for i in range(len(rise)) if i * 0.5 >= 15), key=lambda i: rise[i])
        music_offset = float(np.clip(best * 0.5 + 8 - peak_land, 0, mdur - total_s - 0.5))
    else:  # "final" / "golpe" / "inicio": decided from the timeline before the beat-synced camera changes
        music_offset = EARLY_OFFSET
    bounds = [0, round(total_s * 0.4, 2), round(total_s * 0.8, 2), total_s]
    targets = CFG.get("musica_lufs", [-25.0, -27.0, -29.0])  # energetic tracks mask the voice more: go lower
    for k in range(3):
        a, b = bounds[k], bounds[k + 1]
        lu = lufs_of_file(MUSIC, music_offset + a, b - a)
        vol = float(np.clip(10 ** ((targets[k] - lu) / 20), 0.05, 2.5))
        music_segs.append({"t_start": a, "t_end": b, "src_start": music_offset + a, "measured_lufs": lu, "volume": round(vol, 3)})

plan = {
    "fps": FPS, "total_us": TOTAL_US, "cam_A": CAM_MIC, "cam_B": CAM_B, "music": MUSIC, "music_duration": mdur,
    # config "sin_subtitulos" (25-11-2026, testimonio IMG_5355): the clip already has its own subtitles burned in
    "timeline": timeline, "subtitles": [] if CFG.get("sin_subtitulos") else chunks, "emphasis": emphasis, "sfx": sfx_plan,
    "voice": {"path": VOICE_WAV, "measured_lufs": voice_lufs, "volume": voice_vol, "shift_ms": voice_shift_ms},
    "music_segments": music_segs, "music_offset": music_offset, "music_mode": music_mode,
    "music_fade_out_us": int(CFG["musica_fade_s"] * 1e6) if "musica_fade_s" in CFG
                         else (600_000 if music_mode in ("final", "golpe") else 2_000_000),
    "broll": broll_plan, "cierre": CIERRE, "logo": LOGO,
    # look of the format (testimonials copy canvas, framing and grading from one of the user's projects)
    "lienzo_de": CFG.get("lienzo_de"), "escala_base": CFG.get("escala_base", 1.0), "color_de": CFG.get("color_de"),
    # 11-11-2026 ("1111"): "sin_color" never reached the plan (had to be patched by hand), and the framing he gives the
    # clip in his own project (he straightened IMG_5648 by 4.7°) is kept on every cut: config "rotacion" + "escala_base"
    "sin_color": CFG.get("sin_color", False), "rotacion": CFG.get("rotacion", 0.0),
    "estilo_subs": CFG.get("estilo_subs"),
    # config "sombra_subtitulos" ({"alpha", "smoothing", "distance"}) never reached build_draft (25-11-2026): a light
    # shirt (testimonio 1125.mov, beige) needs a darker shadow than the soft default for white subtitles to read
    "sombra_subtitulos": CFG.get("sombra_subtitulos"),
    "titulo": title, "color_resaltado": HL_COLOR,
    "momentos_enfasis": [{"t": round(words_tl[i][1], 2), "palabra": words_tl[i][0]} for i in sorted(EMPH, key=lambda j: words_tl[j][1])],
}
json.dump(plan, open(os.path.join(WORK, f"plan{SUFFIX}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- abrupt-cut check (must stay at 0)
# Every place where time is removed: the voice must have died out in the last 30 ms before the cut and must not
# be mid-word in the first 30 ms after it.
bruscos = []
for k, c in enumerate(timeline[:-1]):
    nxt = timeline[k + 1]
    if nxt["contiguous"]:
        continue
    end = c["src4225_start"] + c["t_dur_us"] / 1e6
    tail = db[max(0, int(end * 100) - 3): int(end * 100)]
    head = db[int(nxt["src4225_start"] * 100): int(nxt["src4225_start"] * 100) + 3]
    if len(tail) and tail.max() > END_THR + 10:
        bruscos.append(f"final del clip {k + 1} ('{' '.join(w['w'] for w in c['words'])[-25:]}') corta la voz a {tail.max():.0f} dB")
    if len(head) and head.max() > END_THR + 10:
        bruscos.append(f"inicio del clip {k + 2} ('{' '.join(w['w'] for w in nxt['words'])[:25]}') entra con la voz a {head.max():.0f} dB")
plan["cortes_bruscos"] = bruscos
json.dump(plan, open(os.path.join(WORK, f"plan{SUFFIX}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- summary
print(f"CORTES BRUSCOS: {len(bruscos)} (umbral de silencio {END_THR:.0f} dB)" + "".join(f"\n   ! {b}" for b in bruscos))
print(f"DURACION FINAL: {total_s:.1f}s | clips: {len(timeline)} | tomas (shots): {len(shots)} | subtitulos: {len(chunks)} "
      f"(desde {subs_source}) | exclusiones: {len(EXCLUDE)}")
durs = [c['t_dur_us'] / 1e6 for c in timeline]
sdurs = [sum(c['t_dur_us'] for c in timeline if c['shot'] == s) / 1e6 for s in range(len(shots))]
print(f"clip prom {np.mean(durs):.2f}s min {min(durs):.2f}s | toma prom {np.mean(sdurs):.2f}s min {min(sdurs):.2f}s max {max(sdurs):.2f}s")
print(f"voz procesada: {voice_lufs:.1f} LUFS en lo que queda del corte | desfase vs camara: {voice_shift_ms:.1f} ms")
if BEATS:
    print(f"cortes al ritmo: {moved_to_beat} cambios de camara movidos a un golpe de la musica ({len(BEATS)} golpes detectados)")
print(f"musica ({music_mode}): inicio en {music_offset:.1f}s de {mdur:.0f}s | segmentos: " + "; ".join(f"{s['t_start']:.0f}-{s['t_end']:.0f}s {s['measured_lufs']:.1f}LUFS x{s['volume']}" for s in music_segs))
for b in broll_plan:
    print(f"B-ROLL {b['t']:6.2f}s +{b['dur']:.2f}s  '{b['frase']}'  <- {os.path.basename(b['path'])} desde {b['src']:.1f}s")
for s in sfx_plan:
    print(f"SFX {s['name'][:30]:30} aterriza en {s['land']:6.2f}s vol {s['volume']}")
print()
for c in timeline:
    z = c["zoom"]
    zs = f"{z['from']}->{z['to']}" if z["kind"] in ("kf", "punch") else f"{z['value']}"
    print(f"{c['t_start_us']/1e6:6.2f}s +{c['t_dur_us']/1e6:4.2f}  toma{c['shot']:2} cam {c['cam']} src@{c['src_start_s']:7.2f}  zoom {zs:9}  " + " ".join(w["w"] for w in c["words"]))
print()
print(" | ".join(f"{ch['start']:.2f} {ch['text']}" for ch in chunks[:40]))
print("...", " | ".join(f"{ch['start']:.2f} {ch['text']}" for ch in chunks[-10:]))
print("CTA apilado:", [(e["text"], e["start"]) for e in emphasis])
print(f"TITULO: {title}")
print(f"RESALTADAS ({len(HL)}): " + ", ".join(words_tl[i][0] for i in sorted(HL)))
print("MOMENTOS DE ENFASIS (zoom rapido + woosh): " + ", ".join(f"{words_tl[i][1]:.1f}s '{words_tl[i][0]}'" for i in sorted(EMPH, key=lambda j: words_tl[j][1])))
