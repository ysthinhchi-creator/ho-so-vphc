# -*- coding: utf-8 -*-
"""Lớp Python cho BẢN WEB (chạy trong trình duyệt bằng Pyodide, xem build_web.py).
Chỉ gồm các việc cần Python: dựng meta, xem trước, xuất file. Việc lưu hồ sơ/cài đặt/nháp do trình duyệt tự làm."""
import json, re, shutil, base64, zipfile
from pathlib import Path

import core, render, thuvien

TPL = Path("/mau")
OUT = Path("/out")


def safe_name(s):
    s = re.sub(r'[\\/:*?"<>|]+', " ", s or "").strip(" .")
    return s[:80] or "Hồ sơ mới"


def meta(_=""):
    tpl = core.scan_templates(TPL)      # phải quét trước: nhận biểu mẫu thêm rồi mới dựng meta
    m = core.meta()
    for f in m["forms"]:
        f["status"] = tpl[f["code"]]["status"]
        f["file"] = tpl[f["code"]]["file"]
    return json.dumps(dict(meta=m, css=render.PAGE_CSS), ensure_ascii=False)


def learn(s):
    d = json.loads(s)
    pairs = []
    for f in d.get("files", []):
        try:
            pairs += thuvien.learn_bytes(f["name"], base64.b64decode(f["b64"]))
        except Exception:
            pass
    return json.dumps(dict(pairs=pairs), ensure_ascii=False)


def preview(s):
    d = json.loads(s)
    return json.dumps(core.preview(d["values"], d["codes"], TPL, d.get("edits"), d.get("strip", True)), ensure_ascii=False)


def export(s):
    d = json.loads(s)
    title = core.case_folder(d["values"], d["codes"]) or safe_name(d.get("case"))
    folder = OUT / title
    shutil.rmtree(folder, ignore_errors=True)
    rep = core.generate(d["values"], d["codes"], TPL, folder, d.get("edits"), d.get("strip", True), naming=d.get("naming") or None, hide_heads=bool(d.get("hide_heads")))
    files = {}
    for it in rep:
        if it.get("ok"):
            files[it["path"]] = base64.b64encode(Path(it["path"]).read_bytes()).decode("ascii")
    if d.get("zip") and files:
        z = folder / (title + ".zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for it in rep:
                if it.get("ok"):
                    zf.write(it["path"], Path(it["path"]).name)
        rep.append(dict(ok=True, code="zip", name="Gói nén (.zip)", file=z.name, path=str(z)))
        files[str(z)] = base64.b64encode(z.read_bytes()).decode("ascii")
    learned = []
    try:                                    # học câu từ từ chính hồ sơ vừa xuất (client gộp vào thư viện)
        learned = thuvien.learn_case({"values": d["values"]})
        for it in rep:
            if it.get("ok") and it.get("path", "").endswith(".docx"):
                learned += thuvien.learn_docx(Path(it["path"]).read_bytes())
    except Exception:
        pass
    return json.dumps(dict(folder=title, report=rep, files=files, learned=learned), ensure_ascii=False)
