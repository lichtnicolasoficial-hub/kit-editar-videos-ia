"""Write an edited draft as a NEW CapCut project, copied from an existing one (the original is never modified).

copiar(origen, nuevo, d): copies the project folder "<origen>" to "<nuevo>", gives it a new timeline id, writes the
draft `d` (draft_content) in every copy CapCut keeps, updates draft_meta_info and registers it first in
root_meta_info.json (backed up before). Same procedure as retocar_proyecto.py. CapCut must be closed.
"""
import copy, json, os, shutil, subprocess, sys, time, uuid

D = os.path.join(os.environ["LOCALAPPDATA"], "CapCut", "User Data", "Projects", "com.lveditor.draft")


def uid():
    return str(uuid.uuid4()).upper()


def capcut_cerrado():
    # errors="replace": with CapCut closed, tasklist answers "INFORMACIÓN: ..." in the console code page
    tasks = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True,
                           errors="replace").stdout
    if "CapCut.exe" in tasks:
        sys.exit("CapCut esta abierto: cierralo antes de generar.")


def cargar(nombre):
    return json.load(open(os.path.join(D, nombre, "draft_content.json"), encoding="utf-8"))


def copiar(origen, nuevo, d):
    SRC, NEW = os.path.join(D, origen), os.path.join(D, nuevo)
    if os.path.exists(NEW):
        sys.exit(f"ya existe {nuevo}")
    shutil.copytree(SRC, NEW)
    for junk in (".locked", "draft.extra"):  # draft.extra: CapCut's cache of the old state, rebuilt on save
        for b in [NEW] + [os.path.join(NEW, "Timelines", x) for x in os.listdir(os.path.join(NEW, "Timelines"))]:
            p = os.path.join(b, junk)
            if os.path.isfile(p):
                os.remove(p)
    NOW = int(time.time() * 1e6)
    proj_p = os.path.join(NEW, "Timelines", "project.json")
    proj = json.load(open(proj_p, encoding="utf-8"))
    old_tl, new_tl = proj["main_timeline_id"], uid()
    os.rename(os.path.join(NEW, "Timelines", old_tl), os.path.join(NEW, "Timelines", new_tl))
    proj.update({"id": uid(), "main_timeline_id": new_tl, "create_time": NOW, "update_time": NOW})
    proj["timelines"] = [dict(proj["timelines"][0], id=new_tl, create_time=NOW, update_time=NOW)]
    for f in ("project.json", "project.json.bak"):
        json.dump(proj, open(os.path.join(NEW, "Timelines", f), "w", encoding="utf-8", newline=""),
                  ensure_ascii=False, separators=(",", ":"))
    for f in ("timeline_layout.json", "draft_biz_config.json"):
        p = os.path.join(NEW, f)
        if os.path.exists(p):
            txt = open(p, encoding="utf-8").read()
            open(p, "w", encoding="utf-8", newline="").write(txt.replace(old_tl, new_tl))
    d["id"] = new_tl  # draft_content.id must equal main_timeline_id or the project does not open
    content = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    for b in (NEW, os.path.join(NEW, "Timelines", new_tl)):
        for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
            open(os.path.join(b, f), "w", encoding="utf-8", newline="").write(content)
    fold = NEW.replace("\\", "/")
    meta_p = os.path.join(NEW, "draft_meta_info.json")
    meta = json.load(open(meta_p, encoding="utf-8"))
    draft_id = uid()
    meta.update({"draft_fold_path": fold, "draft_id": draft_id, "draft_name": nuevo,
                 "draft_timeline_materials_size_": len(content.encode("utf-8")), "tm_draft_create": NOW,
                 "tm_draft_modified": NOW, "tm_duration": d["duration"]})
    json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
    root_p = os.path.join(D, "root_meta_info.json")
    shutil.copy(root_p, os.path.join(D, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json"))
    root = json.load(open(root_p, encoding="utf-8"))
    entry = copy.deepcopy(next(e for e in root["all_draft_store"] if e["draft_name"] == origen))
    entry.update({"draft_cover": f"{fold}\\draft_cover.jpg", "draft_fold_path": fold, "draft_id": draft_id,
                  "draft_json_file": f"{fold}\\draft_content.json", "draft_name": nuevo,
                  "draft_timeline_materials_size": len(content.encode("utf-8")), "tm_draft_create": NOW,
                  "tm_draft_modified": NOW, "tm_duration": d["duration"]})
    root["all_draft_store"].insert(0, entry)
    root["draft_ids"] = int(root["draft_ids"]) + 1
    json.dump(root, open(root_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))


def actualizar(nombre, d):
    """Write d back into the SAME project (user rule 17-10-2026: one project, new versions only for necessary fixes).
    The whole project folder is first backed up to Ediciones/backups/<nombre>-<timestamp>."""
    P = os.path.join(D, nombre)
    bk = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups",
                      f"{nombre}-{time.strftime('%Y%m%d-%H%M%S')}")
    base, k = bk, 2
    while os.path.exists(bk):  # two writes in the same second (e.g. quitar_audios then agregar_clips) would collide
        bk = f"{base}-{k}"; k += 1
    shutil.copytree(P, bk)
    proj = json.load(open(os.path.join(P, "Timelines", "project.json"), encoding="utf-8"))
    tl = proj["main_timeline_id"]
    d["id"] = tl  # draft_content.id must equal main_timeline_id or the project does not open
    NOW = int(time.time() * 1e6)
    content = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    for b in (P, os.path.join(P, "Timelines", tl)):
        for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
            open(os.path.join(b, f), "w", encoding="utf-8", newline="").write(content)
        x = os.path.join(b, "draft.extra")  # CapCut's cache of the old state, rebuilt on open
        if os.path.isfile(x):
            os.remove(x)
    meta_p = os.path.join(P, "draft_meta_info.json")
    meta = json.load(open(meta_p, encoding="utf-8"))
    meta.update({"draft_timeline_materials_size_": len(content.encode("utf-8")), "tm_draft_modified": NOW,
                 "tm_duration": d["duration"]})
    json.dump(meta, open(meta_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
    root_p = os.path.join(D, "root_meta_info.json")
    shutil.copy(root_p, os.path.join(D, f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json"))
    root = json.load(open(root_p, encoding="utf-8"))
    for e in root["all_draft_store"]:
        if e["draft_name"] == nombre:
            e.update({"draft_timeline_materials_size": len(content.encode("utf-8")), "tm_draft_modified": NOW,
                      "tm_duration": d["duration"]})
    json.dump(root, open(root_p, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
    return bk
