"""Kiểm thử liên thông: điền mọi ô bằng mã riêng, xem mã nào xuất hiện ở mẫu nào.

Chạy:  python -X utf8 kiem_thu_lien_thong.py          (so với bản chuẩn đã lưu)
       python -X utf8 kiem_thu_lien_thong.py --luu    (lưu bản chuẩn mới sau khi đã duyệt thay đổi)
"""
import io, json, pathlib, re, shutil, sys, tempfile, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core

T = HERE.parent / "biểu mẫu mới chuẩn"
BASE = HERE / "kiem_thu_lien_thong.json"


def values(fields):
    v, mark = {}, {}
    # ô ghi đè (người ký riêng, đoạn hành vi tự viết) bỏ qua: nhập vào sẽ che mất thông tin gốc cần kiểm tra
    fields = [f for f in fields if f["key"] != "tb_vipham" and not f["key"].startswith("ky_")]
    for i, f in enumerate(fields):
        k, t = f["key"], f.get("type", "text")
        if t.startswith("choice:"):
            v[k] = t.split(":", 1)[1].split("|")[0]
        elif t == "date":
            v[k] = "%02d/%02d/2031" % (i % 28 + 1, i // 28 % 12 + 1)
        elif t == "time":
            v[k] = "%02d:%02d" % (i % 24, i * 7 % 60)
        else:
            v[k] = mark[k] = "Zz%03dq" % i
    return v, mark


def plain(path):
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf8")
    x = re.sub(r"</w:p>", "\n", x)
    return re.sub(r"<[^>]+>", "", x)


def run(loai):
    core.scan_templates(T)
    m = core.meta()
    fields = list(m["fields"].values()) if isinstance(m["fields"], dict) else m["fields"]
    v, mark = values(fields)
    v["loai_vp"] = loai
    out = pathlib.Path(tempfile.mkdtemp())
    reach, blanks, errors = {}, {}, []
    try:
        for it in core.generate(v, list(core.FORM_LABELS), T, out, None, True, naming=None):
            if not it.get("ok"):
                errors.append("%s: %s" % (it.get("code"), it.get("error")))
                continue
            t = plain(it["path"])
            code = it["code"]
            for k, s in mark.items():
                if s.lower() in t.lower():
                    reach.setdefault(k, []).append(code)
            blanks[code] = [re.sub(r"\s+", " ", l).strip()[:100]
                            for l in t.split("\n") if re.search(r"\.{4,}|…{2,}|\[[^\]]{2,60}\]", l)]
    finally:
        shutil.rmtree(out, ignore_errors=True)
    return {k: sorted(c) for k, c in reach.items()}, blanks, errors


def main():
    res = {loai: run(loai) for loai in ("Cá nhân", "Tổ chức")}
    now = {loai: r[0] for loai, r in res.items()}
    bad = 0
    for loai, (reach, blanks, errors) in res.items():
        print("== %s: %d ô chảy vào mẫu; %d ô chảy vào từ 2 mẫu trở lên"
              % (loai, len(reach), sum(len(c) > 1 for c in reach.values())))
        for e in errors:
            print("  LỖI", e)
            bad += 1
        if "--chi-tiet" in sys.argv:
            for code, lines in blanks.items():
                print("  [%s] dòng còn chỗ trống: %d" % (code, len(lines)))
                for l in lines:
                    print("      ", l)
    if "--luu" in sys.argv:
        BASE.write_text(json.dumps(now, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        print("Đã lưu bản chuẩn:", BASE.name)
    elif BASE.exists():
        old = json.loads(BASE.read_text(encoding="utf-8"))
        for loai in now:
            for k in sorted(set(old.get(loai, {})) | set(now[loai])):
                a, b = old.get(loai, {}).get(k, []), now[loai].get(k, [])
                mat = sorted(set(a) - set(b))
                if mat:
                    bad += 1
                    print("  GÃY LIÊN KẾT (%s) %s: không còn vào %s" % (loai, k, ", ".join(mat)))
                elif set(b) - set(a):
                    print("  mới (%s) %s -> %s" % (loai, k, ", ".join(sorted(set(b) - set(a)))))
    print("TỔNG LỖI:", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
