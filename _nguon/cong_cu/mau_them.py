# -*- coding: utf-8 -*-
"""Biểu mẫu thêm: chỉ cần thả file .docx vào thư mục "biểu mẫu mới chuẩn" là dùng được, không phải sửa mã.

Hai cách nhận ô điền (tự động, theo từng file):
  1) Mẫu đã chuẩn:  file có chữ gợi ý dạng [tên ô] (hoặc ô nhập Word có tên ô) -> mỗi [tên ô] là một thông tin.
     Tên ô trùng với tên ô/nhãn thông tin đã có ở các mẫu khác thì dùng chung (nhập một lần).
  2) Mẫu thô:  file chỉ có dòng chấm ……… -> công cụ tự đặt tên ô theo chữ đứng trước chỗ chấm,
     gộp "ngày … tháng … năm …", "… giờ … phút", "…/…/…" thành một ô. File gốc không bị sửa.
Tên mẫu hiển thị = tên file (bỏ số thứ tự ở đầu). Mẫu có tên trùng mẫu có sẵn (BB01, QĐ02, ĐK5a…) thay thế mẫu đó."""
import re
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_ST = {"sig": None, "codes": [], "keys": set(), "paths": set(), "info": {}, "pcode": {}}
UNITS = ("giờ", "phút", "ngày", "tháng", "năm", "tờ", "bản", "trang", "người", "lần", "đồng", "tuổi", "giây")
STOPW = {"và", "của", "là", "với", "tại", "do", "cho", "có", "đã", "đang", "về", "bằng", "theo", "hồi", "lúc", "vào"}
COMP = [
    ("dmy", re.compile(r"ngày\s*([.…]{2,}\s*tháng\s*[.…]{2,}\s*năm\s*[.…]+)", re.I)),
    ("hm", re.compile(r"([.…]{2,}\s*giờ\s*[.…]{2,}\s*phút)", re.I)),
    ("date", re.compile(r"([.…]+\s*/\s*[.…]+\s*/\s*[.…]{2,})")),
]
FMT = {"text": "{%s}", "date": "{%s}", "time": "{%s}", "dmy": "{%s.d} tháng {%s.m} năm {%s.y}", "hm": "{%s.h} giờ {%s.p} phút"}
TYPE = {"text": "text", "date": "date", "dmy": "date", "hm": "time", "time": "time"}
LONGHINT = ("noi dung", "y kien", "dien bien", "mo ta", "ghi chu", "ly do", "ket luan", "kien nghi", "hanh vi", "tinh tiet", "nhan xet", "dia chi")


def fold(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
    return s.lower()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", fold(s)).strip("_")[:40] or "o"


def code_of(stem):
    s = re.sub(r"^\s*\d+[\s.\-_)]*", "", stem)
    return "x_" + slug(s)[:28]


def name_of(stem):
    return re.sub(r"^\s*\d+[\s.\-_)]*", "", stem).strip() or stem


def is_dynamic(path):
    return str(path) in _ST["paths"]


# ------------------------------------------------------------------ phân tích một tài liệu
def _body_paragraphs(doc):
    import engine
    ps = engine.paragraphs(doc)
    cut = len(ps)
    for i, p in enumerate(ps):
        if re.fullmatch(r"_{5,}", engine.para_text(p).strip()):
            cut = i          # phần chú thích hướng dẫn cuối mẫu: bỏ qua
    return ps[:cut]


def _label(seg, prev_para):
    seg = re.sub(r"\(\s*\d+\s*\)", " ", seg or "")
    parts = [x.strip() for x in re.split(r"[;:,.\n\t/]|\s-\s", seg) if x.strip(" ()*–-…")]
    lab = parts[-1] if parts else ""
    words = lab.split()
    orig = lab.lower()
    while words and fold(words[0]) in {fold(x) for x in STOPW}:
        words.pop(0)
    lab = " ".join(words[-6:])
    if not lab and orig == "tại":
        lab = "Địa điểm"
    if not lab and prev_para:
        pp = [x.strip() for x in re.split(r"[:;]", prev_para) if x.strip()]
        w = (pp[0] if pp else "").split()
        lab = " ".join(w[:8]) if 0 < len(w) <= 8 else "nội dung"
    return lab


def prepare(doc):
    """Phân tích (và với mẫu thô: chuyển chỗ chấm thành [tên ô] trong bản đang xử lý). Trả về [(alias, kind)]."""
    import engine
    ps = _body_paragraphs(doc)
    found = []
    for p in ps:
        for m in re.finditer(r"\[([^\[\]\n]{2,80})\]", engine.para_text(p)):
            a = m.group(1).strip()
            if not re.fullmatch(r"[\d\s.,]+", a) and (a, "text") not in found:
                found.append((a, "text"))
    if found:
        return found
    used = {}
    prev = ""
    out = []
    for p in ps:
        t = engine.para_text(p)
        spans = []
        for kind, rx in COMP:
            for m in rx.finditer(t):
                s, e = m.span(1)
                if all(e <= a or s >= b for a, b, _k in spans):
                    spans.append((s, e, kind))
        for m in re.finditer(r"[.…]{4,}", t):
            s, e = m.span()
            if all(e <= a or s >= b for a, b, _k in spans):
                spans.append((s, e, "text"))
        spans.sort()
        if not spans:
            if t.strip():
                prev = t.strip()
            continue
        whole = not re.sub(r"[.…\s\t]", "", t)
        plan, last = [], 0
        for s, e, kind in spans:
            lab = _label(t[last:s], prev if (whole or not t[:s].strip(" .…\t")) else "")
            if not lab:
                nx = re.match(r"\s*(" + "|".join(UNITS) + r")\b", t[e:e + 14], re.I)
                lab = nx.group(1).lower() if nx else "mục"
            dflt = {"hm": "Giờ, phút", "dmy": "Ngày, tháng, năm", "date": "Ngày"}
            if kind in dflt and (not lab or lab in ("mục", "ngày", "giờ")):
                lab = dflt[kind]
            lab = lab[:1].upper() + lab[1:] if lab else lab
            base = lab[:60]
            used[base] = used.get(base, 0) + 1
            alias = base if used[base] == 1 else "%s %d" % (base, used[base])
            plan.append((s, e, alias, kind))
            out.append((alias, kind))
            last = e
        for s, e, alias, kind in reversed(plan):
            engine.replace_span(p, s, e, "[" + alias + "]")
        if t.strip():
            prev = t.strip()
    engine._TXT.clear()
    doc._pcache = None
    return out


def analyze(path):
    import engine, core
    d = engine.load_doc(path)
    core.strip_notes(d)
    return prepare(d)


# ------------------------------------------------------------------ đăng ký biểu mẫu thêm
def _unregister():
    import core, mapping
    for c in _ST["codes"]:
        if c in core.FORM_ORDER:
            core.FORM_ORDER.remove(c)
        core.FORM_LABELS.pop(c, None)
    mapping.RULES[:] = [r for r in mapping.RULES if not r.get("dyn")]
    mapping.FIELDS[:] = [f for f in mapping.FIELDS if f[0] not in _ST["keys"]]
    core.LONG.difference_update(_ST["keys"])
    _ST.update(codes=[], keys=set(), paths=set(), info={}, pcode={})


def _shared_map():
    """tên ô -> khoá thông tin đã có ở các mẫu khác (từ các quy tắc điền hiện có)."""
    import mapping
    m = {}
    for r in mapping.RULES:
        if r.get("dyn"):
            continue
        pm = re.fullmatch(r"\\\[(.+)\\\]", r.get("para") or "")
        fm = re.fullmatch(r"\{(\w+)\}", r.get("fmt") or "")
        if pm and fm:
            m.setdefault(re.sub(r"\\(.)", r"\1", pm.group(1)), fm.group(1))
    return m


def register(tdir):
    import core, mapping
    files = []
    for p in sorted(Path(tdir).iterdir()):
        if p.is_file() and not p.name.startswith("~$") and p.suffix.lower() in (".docx", ".doc") and core.detect_form(p.stem) is None:
            st = p.stat()
            files.append((p, (p.name, st.st_mtime_ns, st.st_size)))
    sig = tuple(s for _p, s in files)
    if sig == _ST["sig"]:
        return
    _unregister()
    core._USED = None
    core._PV.clear()
    shared = _shared_map()
    by_label = {}
    for key, _g, label, _t, _n in mapping.FIELDS:
        by_label.setdefault(fold(label), []).append(key)
    keys_have = {f[0] for f in mapping.FIELDS}
    n = 0
    for p, _s in files:
        code = code_of(p.stem)
        if code in core.FORM_ORDER or code in _ST["codes"]:
            code = code + "_" + str(n)
        n += 1
        name = name_of(p.stem)
        group = "Mẫu thêm – " + name
        info = dict(name=name, file=p.name, aliases=[], err=None)
        aliases = []
        if p.suffix.lower() == ".docx":
            try:
                aliases = analyze(p)
            except Exception as e:      # file hỏng: vẫn hiện mẫu, báo lỗi
                info["err"] = "%s" % e
        core.FORM_ORDER.append(code)
        _ST["codes"].append(code)
        _ST["paths"].add(str(p))
        _ST["pcode"][str(p)] = code
        for alias, kind in aliases:
            key = shared.get(alias) if kind == "text" else None
            if key is None and kind == "text":
                cand = by_label.get(fold(alias), [])
                key = cand[0] if len(cand) == 1 else None
            new = key is None or key not in keys_have
            if key is None:
                key = code + "_" + slug(alias)
                while key in keys_have:
                    key += "_"
            if key not in keys_have:
                typ = TYPE.get(kind, "text")
                fa = fold(alias)
                if typ == "text" and (fa.startswith("ngay ") or fa == "ngay"):
                    typ = "date"
                elif typ == "text" and fa.startswith("gio ") and len(fa.split()) <= 3:
                    typ = "time"
                mapping.FIELDS.append((key, group, alias[:1].upper() + alias[1:], typ, ""))
                keys_have.add(key)
                _ST["keys"].add(key)
                if typ == "text" and any(h in fa for h in LONGHINT):
                    core.LONG.add(key)
            fmt = (FMT[kind] % ((key,) * FMT[kind].count("%s"))) if "%s" in FMT[kind] else FMT[kind]
            mapping.S((code,), alias, fmt)
            mapping.RULES[-1]["dyn"] = code
            info["aliases"].append(alias)
        core.FORM_LABELS[code] = (name, "Mẫu thêm · %d ô nhập" % len(info["aliases"]) if not info["err"] else "Mẫu thêm · lỗi đọc file")
        _ST["info"][code] = info
    _ST["sig"] = sig


def report():
    return dict(_ST["info"])
