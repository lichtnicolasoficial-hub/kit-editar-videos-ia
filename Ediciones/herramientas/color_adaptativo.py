"""The user's colour grade (made by hand on "Reel Persona - Dia 10 de 10", 2026-10-13: "quiero que se lo hagas de ahora en
adelante a todos los videos... no tiene que ser exactamente el mismo, a nivel del color de cada video"), adapted to
each video's footage.

estilo/color_usuario.json holds the CapCut adjust materials of that grade (brightness, contrast, highlight, shadow,
clarity, sharpen, saturation, HSL, luma curve) and the stats of the raw footage it was made on. For a new video the raw
footage is measured the same way and the values move by the difference: darker footage gets more brightness, flatter
footage more contrast, brighter highlights more recovery, deeper shadows more lift, more saturated footage less
saturation. Clarity, sharpen, HSL and the curve stay as the user set them. Every value is clamped, so the look never
runs away from the user's.

Usage: python color_adaptativo.py <workdir> [plan.json]      -> writes plan["color"] and prints it next to the reference
       python color_adaptativo.py --referencia "<CapCut project>" <workdir of that project>   (snapshot a new grade)
build_draft.py calls valores_para(plan) itself when the plan has no "color".
"""
import copy, json, os, subprocess, sys
from io import BytesIO
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GRADE_PATH = os.path.join(HERE, "..", "estilo", "color_usuario.json")
DRAFTS = os.path.join(__import__("plataforma").APPDATA, "CapCut", "User Data", "Projects", "com.lveditor.draft")
TYPES = ("effects", "hsl", "color_curves")


# iPhone HDR footage (HLG, bt2020: Persona's IMG_4337) looks flat and pale when read as SDR; CapCut converts it. Of the
# ffmpeg tone maps, hable is the closest to CapCut's export (mean error 0.065 vs 0.09 plain), so HDR clips are
# measured and previewed through it, and SDR clips (Persona's) as they are.
HLG_VF = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
          "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
_HDR = {}


def es_hdr(path):
    if path not in _HDR:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                            "-of", "csv=p=0", path], capture_output=True, text=True).stdout
        _HDR[path] = any(t in r for t in ("arib-std-b67", "smpte2084"))  # ffprobe prints "arib-std-b67,"
    return _HDR[path]


def vf_entrada(path):
    """Filter prefix that turns a clip into what CapCut shows (HDR -> SDR), '' for SDR clips."""
    return HLG_VF + "," if es_hdr(path) else ""


def _frame(path, t):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1",
                          "-vf", vf_entrada(path) + "scale=320:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True).stdout
    return np.asarray(Image.open(BytesIO(png)).convert("RGB")).astype(np.float32) / 255 if png else None


def medir(plan, n_max=14):
    """Stats of the raw footage that stays in the edit: one frame from the middle of each clip."""
    clips = plan["timeline"]
    step = max(1, len(clips) // n_max)
    px = []
    for c in clips[::step]:
        path = c.get("path") or plan.get("cam_" + c.get("cam", "A")) or plan["cam_A"]
        f = _frame(path, c["src_start_s"] + c["t_dur_us"] / 2e6)
        if f is not None:
            px.append(f.reshape(-1, 3))
    a = np.concatenate(px)
    y = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    return {"luma": round(float(y.mean()), 4), "std": round(float(y.std()), 4),
            "p5": round(float(np.percentile(y, 5)), 4), "p95": round(float(np.percentile(y, 95)), 4),
            "sat": round(float((a.max(axis=1) - a.min(axis=1)).mean()), 4),
            "calidez": round(float((a[:, 0] - a[:, 2]).mean()), 4)}


def _clamp(v, lo, hi):
    return round(float(min(hi, max(lo, v))), 4)


def adaptar(st, ref):
    """User's values on the reference footage -> values for footage with stats st."""
    r, v = ref["stats"], ref["valores"]
    hi_k = (st["p95"] - 0.70) / max(0.05, r["p95"] - 0.70)
    lo_k = (0.30 - st["p5"]) / max(0.05, 0.30 - r["p5"])
    return {
        "brightness": _clamp(v["brightness"] + 2.0 * (r["luma"] - st["luma"]), -0.10, 0.25),
        "contrast": _clamp(v["contrast"] + 1.5 * (r["std"] - st["std"]), -0.05, 0.20),
        "highlight": _clamp(v["highlight"] * min(2.0, max(0.0, hi_k)), -0.30, 0.0),
        "shadow": _clamp(v["shadow"] * min(2.0, max(0.0, lo_k)), 0.0, 0.25),
        "saturation": _clamp(v["saturation"] + 1.5 * (r["sat"] - st["sat"]), -0.20, 0.10),
    }


def cargar():
    return json.load(open(GRADE_PATH, encoding="utf-8")) if os.path.exists(GRADE_PATH) else None


def valores_para(plan, grade=None):
    grade = grade or cargar()
    st = medir(plan)
    return {"stats": st, **adaptar(st, grade["referencia"])}


def materiales(grade, vals):
    """Copies of the user's adjust materials with this video's values (ids are set by the caller)."""
    out = []
    for cat, m in grade["materiales"]:
        nm = copy.deepcopy(m)
        if cat == "effects" and nm.get("type") in vals:
            nm["value"] = vals[nm["type"]]
        out.append((cat, nm))
    return out


def ffmpeg_vf(vals, grade=None):
    """Rough ffmpeg version of the grade, only for previews (CapCut's own filters are not reproducible exactly)."""
    grade = grade or cargar()
    curve = next((m for c, m in grade["materiales"] if c == "color_curves"), {}).get("luma") or []
    pts = {round(p["anchor"]["x"], 3): p["anchor"]["y"] for p in curve} or {0.0: 0.0, 1.0: 1.0}
    pts[0.15] = pts.get(0.15, 0.15) + 0.35 * vals.get("shadow", 0) * 0.3
    pts[0.88] = pts.get(0.88, 0.88) + 0.35 * vals.get("highlight", 0) * 0.3
    cv = " ".join(f"{x}/{min(1, max(0, y)):.4f}" for x, y in sorted(pts.items()))
    return (f"eq=brightness={0.3 * vals.get('brightness', 0):.4f}:contrast={1 + 0.6 * vals.get('contrast', 0):.4f}:"
            f"saturation={1 + vals.get('saturation', 0):.4f},curves=all='{cv}'")


if __name__ == "__main__":
    if sys.argv[1] == "--referencia":  # snapshot the grade of a CapCut project + the stats of its raw footage
        name, wd = sys.argv[2], sys.argv[3]
        d = json.load(open(os.path.join(DRAFTS, name, "draft_content.json"), encoding="utf-8"))
        M = {m["id"]: (c, m) for c, l in d["materials"].items() if isinstance(l, list) for m in l if isinstance(m, dict) and "id" in m}
        seg = next(s for t in d["tracks"] if t["type"] == "video" for s in t["segments"])
        mats = []
        for r in seg["extra_material_refs"]:
            c, m = M[r]
            if c in TYPES:
                m = copy.deepcopy(m)
                m.pop("id", None)
                mats.append([c, m])
        vals = {m["type"]: m.get("value", 0.0) for c, m in mats if c == "effects"}
        plan = json.load(open(os.path.join(wd, "plan.json"), encoding="utf-8-sig"))
        grade = {"nota": __doc__.split("\n\n")[0], "proyecto": name, "materiales": mats,
                 "referencia": {"stats": medir(plan), "valores": {k: vals.get(k, 0.0) for k in
                                                                  ("brightness", "contrast", "highlight", "shadow", "saturation")}}}
        json.dump(grade, open(GRADE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("referencia:", grade["referencia"])
        print("ajustes:", {k: round(v, 3) for k, v in vals.items()})
    else:
        wd = os.path.abspath(sys.argv[1])
        pp = os.path.join(wd, sys.argv[2] if len(sys.argv) > 2 else "plan.json")
        plan = json.load(open(pp, encoding="utf-8-sig"))
        grade = cargar()
        plan["color"] = valores_para(plan, grade)
        json.dump(plan, open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = grade["referencia"]
        print("footage   ", plan["color"]["stats"])
        print("referencia", r["stats"])
        print("valores   ", {k: v for k, v in plan["color"].items() if k != "stats"}, "| usuario:", r["valores"])
