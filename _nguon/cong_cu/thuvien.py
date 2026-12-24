# -*- coding: utf-8 -*-
"""Thư viện hồ sơ: đọc các hồ sơ đã làm (file Word .docx, hồ sơ đã lưu .json) và học câu từ để gợi ý.
Kết quả: {tên mục (không dấu, chữ thường) hoặc khoá ô: [các câu hay dùng, nhiều lần nhất trước]}.
Chỉ đọc nội dung ngay trên máy; không gửi đi đâu."""
import re, json, zipfile, io, unicodedata
from collections import Counter
from pathlib import Path

MAXPER = 14          # số câu tối đa giữ cho mỗi mục
MINLEN, MAXLEN = 18, 700


def fold(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return s.lower()


def cat_of(label):
    """Chuẩn hoá tên mục: bỏ số thứ tự đầu, phần trong ngoặc, dấu câu cuối."""
    s = re.sub(r"\([^)]*\)", " ", label or "")
    s = re.sub(r"^[\s\-+*•]*(?:[IVXLC]+\.|\d+[.)/])?\s*", "", s.strip())
    s = fold(s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\s+\d+$", "", re.sub(r"\s+", " ", s).strip())
    return s[:60]


_PLACE = re.compile(r"[….]{3,}|\[[^\]]*\]|_{3,}")
_NUM = re.compile(r"^[\d\s.,/\-:]+$")
_HEAD = re.compile(r"^\s*(?:[IVXLC]+\.|\d+\.)\s+\S")


def _clean(t):
    t = re.sub(r"\s+", " ", (t or "").replace("\xa0", " ")).strip()
    return re.sub(r"^[-+*•]\s*", "", t)


_SKIP = re.compile(r"^(?:\(|trường hợp|nếu |ghi cụ thể|lưu ý|ghi chú:)", re.I)
_BADCAT = ("ghi cu the", "noi nhan", "kinh gui", "ho ten", "chu ky", "ky ghi", "nguoi lap", "dai dien")


def _ok(t):
    return (MINLEN <= len(t) <= MAXLEN and len(t.split()) >= 4 and not t.isupper() and not _SKIP.match(t)
            and not _PLACE.search(t) and not _NUM.match(t) and not re.search(r"\(\d+\)\s*$", t))


def docx_paragraphs(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    x = z.read("word/document.xml").decode("utf8", "replace")
    out = []
    for p in re.split(r"</w:p>", x):
        t = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
        t = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'")
        t = _clean(t)
        if t:
            out.append(t)
    return out


def learn_docx(data):
    """-> list[(mục, câu)]"""
    res, head = [], ""
    add0 = res.append
    class _L(list):
        def append(self, x):
            if not x[0].startswith(_BADCAT):
                add0(x)
    res = _L()
    for t in docx_paragraphs(data):
        m = re.match(r"^(.{3,70}?)\s*:\s*(\S.{%d,})$" % (MINLEN - 1), t)
        if m and not re.search(r"[.;]\s", m.group(1)):
            c = cat_of(m.group(1))
            if c and _ok(m.group(2)):
                res.append((c, m.group(2).strip()))
            head = ""
            continue
        if len(t) < 100 and (_HEAD.match(t) or t.endswith(":")):
            head = cat_of(t)
            continue
        if head and _ok(t):
            res.append((head, t))
    return res


_QD = (("ma_co_quan", r"Mã cơ quan ra quyết định xử phạt\s*:\s*(\d{6,12})"),
       ("ma_chuong", r"Mã chương\s*:?\s*(\d{3})\b"),
       ("ma_tieu_muc", r"mã tiểu mục\)\s*:?\s*(\d{4}(?:\s*,\s*\d{4})*)"),
       ("so_tk_nsnn", r"Tài khoản thu NSNN\s*:?\s*(\d{4}(?:\.\d+)+)"),
       ("han_nop_phat", r"trong thời hạn\s*(\d{1,3})\s*ngày, kể từ ngày nhận được"),
       ("kho_bac", r"Kho bạc Nhà nước\s+((?:Khu vực|khu vực)\s+[IVXL\d]+)"),
       ("ngan_hang", r"tại (Ngân hàng [^\[\]…]{20,220}?Hồ Chí Minh)"),
       ("nguoi_thi_hanh", r"^(?:\d\.\s*)?Gửi cho\s+(Đội [^\[\]…]{8,200}?)\s+để tổ chức thực hiện"),
       ("qd_can_cu_nghidinh", r"^Căn cứ (Nghị định(?: số)? [^\[\]…]{20,600}?xử phạt vi phạm hành chính[^\[\]…]{0,600}?)\s*[;.]?$"),
       ("qd_can_cu_khac", r"^Căn cứ (Nghị định(?: số)? (?![^;]*xử phạt)[^\[\]…]{20,600}?)\s*[;.]?$"))


def learn_decision(paras):
    """Câu từ riêng của quyết định xử phạt: căn cứ, Điều 3 (kho bạc, ngân hàng, mã ngân sách, đơn vị thực hiện)."""
    out = []
    for t in paras:
        for key, pat in _QD:
            m = re.search(pat, t)
            if m:
                out.append((key, m.group(1).strip()))
    return out


def learn_case(obj):
    """Hồ sơ đã lưu (.json của công cụ) -> list[(khoá ô, giá trị)]"""
    v = ((obj.get("state") or obj).get("values")) or {}
    out = []
    for k, val in v.items():
        if isinstance(val, str):
            val = val.strip()
            if _ok(val) and not re.search(r"hoten|cccd|msdn|sdt|_so$|^tc_ten", k):
                out.append((k, val))
    return out


def learn_bytes(name, data):
    n = name.lower()
    if n.endswith(".docx"):
        return learn_docx(data) + learn_decision(docx_paragraphs(data))
    if n.endswith(".json"):
        return learn_case(json.loads(data.decode("utf-8-sig")))
    return []


def merge(pairs, base=None):
    """Gộp các cặp (mục, câu) vào từ điển {mục: [câu…]} sắp theo số lần gặp."""
    cnt = {}
    for c, t in list(pairs) + [(c, t) for c, ts in (base or {}).items() for t in ts]:
        cnt.setdefault(c, Counter())[t] += 1
    return {c: [t for t, _ in k.most_common(MAXPER)] for c, k in cnt.items()}


def scan(dirs, cache=None):
    """Quét các thư mục. cache: {đường dẫn: [mtime, size, [[mục, câu]...]]} để lần sau chỉ đọc file mới/đổi."""
    cache = cache if cache is not None else {}
    seen, pairs = set(), []
    for d in dirs:
        d = Path(d)
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in (".docx", ".json") or p.name.startswith("~$"):
                continue
            if p.suffix.lower() == ".json" and p.parent.name == "luat":
                continue
            if any(x.startswith("_") for x in p.relative_to(d).parts):
                continue
            key = str(p)
            seen.add(key)
            st = p.stat()
            sig = [st.st_mtime, st.st_size + 1_000_000_000]        # cộng hằng số: buộc đọc lại khi cách học thay đổi
            c = cache.get(key)
            if not c or c[:2] != sig:
                try:
                    got = [list(x) for x in learn_bytes(p.name, p.read_bytes())]
                except Exception:
                    got = []
                cache[key] = sig + [got]
            pairs += [tuple(x) for x in cache[key][2]]
    for k in list(cache):
        if k not in seen:
            del cache[k]
    return merge(pairs), cache
