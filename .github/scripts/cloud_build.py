# -*- coding: utf-8 -*-
"""Dựng bản web trên đám mây từ _nguon/, chỉ ghi đè khi NỘI DUNG thật sự đổi (bỏ qua mốc phiên bản/zip timestamp).
Chạy trong GitHub Actions từ thư mục gốc của kho. In 'CHANGED=1' hoặc 'CHANGED=0' ra GITHUB_OUTPUT."""
import os, sys, json, shutil, subprocess, zipfile, tempfile
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "_nguon" / "cong_cu"
TPL = ROOT / "_nguon" / "bieu_mau"
note = sys.argv[1] if len(sys.argv) > 1 else "Tự động dựng trên đám mây"

tmp = Path(tempfile.mkdtemp())
OUT = tmp / "site"
shutil.copytree(ROOT, OUT, ignore=shutil.ignore_patterns(".git", "_nguon", ".github"))

env = dict(os.environ, VPHC_OUT=str(OUT), VPHC_TPL=str(TPL), VPHC_SKIP_ICONS="1", PYTHONUTF8="1")
subprocess.run([sys.executable, "-X", "utf8", str(SRC / "build_web.py"), note], check=True, env=env, cwd=str(SRC))


def canon(p: Path):
    n = p.name
    if n == "version.json":
        return None
    if n.endswith(".zip") and n in ("pack.zip",):
        with zipfile.ZipFile(p) as z:
            return sorted((i.filename, i.CRC) for i in z.infolist())
    if n == "library.json":
        d = json.loads(p.read_text(encoding="utf-8"))
        return json.dumps(d, sort_keys=True, ensure_ascii=False)
    if n == "sw.js":     # chứa mốc phiên bản: so danh sách tệp thay vì chữ
        t = p.read_text(encoding="utf-8")
        i = t.find("ASSETS=")
        return t[i:t.find("];", i)] if i >= 0 else t
    return p.read_bytes()


changed = []
new_files = {p.relative_to(OUT).as_posix(): p for p in OUT.rglob("*") if p.is_file()}
for rel, p in new_files.items():
    old = ROOT / rel
    if not old.exists():
        changed.append(rel); continue
    a, b = canon(p), canon(old)
    if a is not None and a != b:
        changed.append(rel)
print("Khác biệt:", changed or "không có")

if changed:
    for rel in changed:
        dst = ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(new_files[rel], dst)
    # luôn cập nhật version.json + sw.js để máy người dùng thấy "Có bản mới"
    for rel in ("version.json", "sw.js"):
        shutil.copy2(new_files[rel], ROOT / rel)

with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as f:
    f.write("CHANGED=%d\n" % (1 if changed else 0))
