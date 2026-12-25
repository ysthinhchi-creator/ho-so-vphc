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
BL = r"(?:\[[.…\s]{2,}\]?|[.…]{2,})"          # chỗ trống: ...... hoặc [..] [....] [...
COMP = [
    ("dmy", re.compile(r"ngày\s*(" + BL + r"\s*tháng\s*" + BL + r"\s*năm\s*(?:" + BL + r"|20[.…]*))", re.I)),
    ("hm", re.compile(r"(" + BL + r"\s*giờ\s*" + BL + r"\s*phút)", re.I)),
    ("hm2", re.compile(r"(" + BL + r"\s*giờ\s*" + BL + r")(?=\s*ngày)", re.I)),
    ("date", re.compile(r"(" + BL + r"\s*/\s*" + BL + r"\s*/\s*" + BL + ")")),
]
_TOK = re.compile(r"\[[^\[\]\n]{0,80}\]")
_REST = set()


def _norm(x):
    return re.sub(r"\s+", " ", x).strip()


BRK = re.compile(r"\[[.…\s]{2,}\]?")
FMT = {"text": "{%s}", "date": "{%s}", "time": "{%s}", "dmy": "{%s.d} tháng {%s.m} năm {%s.y}", "hm": "{%s.h} giờ {%s.p} phút", "h": "{%s.h}", "hm2": "{%s.h} giờ {%s.p}"}
TYPE = {"text": "text", "date": "date", "dmy": "date", "hm": "time", "h": "time", "hm2": "time", "time": "time"}
GENERIC = {"gioi tinh", "ho va ten", "ho ten", "chuc vu", "chuc danh", "dia chi", "ngay", "nghe nghiep", "quoc tich", "ghi chu", "noi dung"}
HINTS = {   # tên ô (không dấu, chữ thường) -> ví dụ hiện mờ trong ô nhập
    "ho so phap ly 1": "VD: Giấy chứng nhận đăng ký doanh nghiệp số 0300000000 do Sở Tài chính TP. Hồ Chí Minh cấp lần đầu ngày 01/01/2026 (bản phô tô);",
    "ho so phap ly 2": "VD: Giấy chứng nhận đủ điều kiện về ANTT số 00/GCN do Công an phường A cấp ngày 01/01/2026 (bản phô tô).",
}
LONGHINT = ("noi dung", "y kien", "dien bien", "mo ta", "ghi chu", "ly do", "ket luan", "kien nghi", "hanh vi", "tinh tiet", "nhan xet", "dia chi", "ho so phap ly", "thuc te", "phat hien", "can cu", "kiem tra")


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
    seg = re.sub(r"\(\s*\d+\s*\)|\[[^\[\]]*\]", " ", seg or "")
    parts = [x.strip() for x in re.split(r"[;:,.\n\t]|\s-\s", seg) if x.strip(" ()*–-…")]
    lab = parts[-1] if parts else ""
    words = lab.split()
    orig = lab.lower()
    while words and fold(words[0]) in {fold(x) for x in STOPW}:
        words.pop(0)
    lab = re.sub(r"^[^\w\[]+", "", " ".join(words[-6:]))
    if not lab and orig == "tại":
        lab = "Địa điểm"
    if not lab and prev_para:
        pp = [x.strip() for x in re.split(r"[:;]", prev_para) if x.strip()]
        head = re.sub(r"^(?:[IVXLC]+|\d+)[.)]\s*", "", (pp[0] if pp else "").strip())
        w = head.split()
        lab = " ".join(w[:10]) if 0 < len(w) <= 10 else "nội dung"
    return lab


def prepare(doc):
    """Phân tích (và với chỗ trống: chuyển thành [tên ô] trong bản đang xử lý). Trả về [(alias, kind)]."""
    import engine
    ps = _body_paragraphs(doc)
    named = []
    for p in ps:
        for m in re.finditer(r"\[([^\[\]\n]{2,80})\]", engine.para_text(p)):
            a = m.group(1).strip()
            if not re.fullmatch(r"[\d\s.,…]+", a) and (a, "text") not in named:
                named.append((a, "text"))
    dots_ok = True               # dòng chấm ≥4 ký tự và [..] đều là chỗ trống, kể cả khi mẫu đã có [tên ô]
    single = re.compile(BRK.pattern + (r"|[.…]{4,}" if dots_ok else ""))
    plans, prev = [], ""
    for p in ps:
        t = engine.para_text(p)
        spans = []
        for kind, rx in COMP:
            for m in rx.finditer(t):
                s, e = m.span(1)
                if (dots_ok or "[" in m.group(1)) and all(e <= a or s >= b for a, b, _k in spans):
                    spans.append((s, e, kind))
        for m in single.finditer(t):
            s, e = m.span()
            if all(e <= a or s >= b for a, b, _k in spans):
                spans.append((s, e, "h" if re.match(r"\s*giờ\s*ngày", t[e:], re.I) else "text"))
        spans.sort()
        if not spans:
            if t.strip():
                prev = t.strip()
            continue
        whole = not re.sub(r"[.…\s\t\[\]]", "", t)
        items, last = [], 0
        for s, e, kind in spans:
            lab = _label(t[last:s], prev if (whole or not t[:s].strip(" .…\t[]")) else "")
            if not lab:
                nx = re.match(r"\s*(" + "|".join(UNITS) + r")\b", t[e:e + 14], re.I)
                lab = nx.group(1).lower() if nx else "mục"
            dflt = {"hm2": "Giờ, phút", "h": "Giờ", "hm": "Giờ, phút", "dmy": "Ngày, tháng, năm", "date": "Ngày"}
            if kind in dflt and (not lab or lab in ("mục", "ngày", "giờ")):
                lab = dflt[kind]
            lab = lab[:1].upper() + lab[1:] if lab else lab
            items.append((s, e, lab[:60], kind))
            last = e
        plans.append((p, items))
        if t.strip():
            prev = t.strip()
    cnt = {}
    for _p, items in plans:
        for _s, _e, base, _k in items:
            cnt[base] = cnt.get(base, 0) + 1
    seen, out = {}, list(named)
    for p, items in plans:
        done = []
        for s, e, base, kind in items:
            if cnt[base] > 1:
                seen[base] = seen.get(base, 0) + 1
                alias = "%s %d" % (base, seen[base])
            else:
                alias = base
            done.append((s, e, alias, kind))
            out.append((alias, kind))
        for s, e, alias, kind in reversed(done):
            engine.replace_span(p, s, e, "[" + alias + "]")
    engine._TXT.clear()
    doc._pcache = None
    for p in ps:                                   # nhớ phần chữ cố định của từng dòng có chỗ trống
        t = engine.para_text(p)
        if _TOK.search(t):
            _REST.add(_norm(_TOK.sub("", t)))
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
    core.HINTS.clear()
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
        _ex = []                                    # khối "Hành vi 3" của mẫu: nhân thêm ô cho hành vi thứ 4–6 (core.layout_behaviours nhân đoạn khi có nhiều hành vi)
        for alias, kind in aliases:
            _m = re.fullmatch(r"(hành vi vi phạm|điều khoản vi phạm|khung tiền phạt|tình tiết tăng nặng|số tiền phạt) 3", alias)
            if _m:
                _ex += [("%s %d" % (_m.group(1), _k), kind) for _k in range(4, core.MAXB + 1)]
        _top = {}                                  # dòng đánh số (hồ sơ pháp lý N…): chỉ thêm ô từ số lớn nhất của mẫu tới 60 (mỗi ô một lần)
        for alias, kind in list(aliases):
            _m = re.fullmatch(r"(hồ sơ pháp lý|kết quả kiểm tra thực tế|phát hiện vi phạm|họ tên thành viên|cấp bậc thành viên|chức vụ thành viên) (\d+)", alias)
            if _m and int(_m.group(2)) >= 2:
                _top[_m.group(1)] = (max(_top.get(_m.group(1), (0,))[0], int(_m.group(2))), kind)
        for _name, (_mx, kind) in _top.items():
            _ex += [("%s %d" % (_name, _k), kind) for _k in (range(2, 9) if "thành viên" in _name else range(_mx + 1, 61))
                    if ("%s %d" % (_name, _k)) not in dict(aliases)]      # thành viên: bù cả số còn thiếu ở giữa (mẫu bàn giao chỉ in người 1, 2, 8)
        aliases = list(aliases) + [x for i, x in enumerate(_ex) if x not in aliases and x not in _ex[:i]]
        for alias, kind in aliases:
            key = shared.get(alias) if kind == "text" else None
            if key is None and kind == "text":
                fa = fold(alias)
                cand = by_label.get(fa, [])
                if not cand and len(fa.split()) >= 3:
                    cand = [k for lb, ks in by_label.items() if lb.startswith(fa + " ") for k in ks]
                key = cand[0] if len(cand) == 1 and fa not in GENERIC else None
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
                if fold(alias) in HINTS:
                    core.HINTS[key] = HINTS[fold(alias)]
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




# Ô của mẫu thêm tự lấy từ thông tin đã nhập ở chỗ khác (nhập nhanh) khi người dùng chưa điền riêng.
# (đuôi khoá ô, [các khoá nguồn theo thứ tự ưu tiên]); "@ten" = tên tổ chức/hộ kinh doanh hoặc cá nhân theo loại đối tượng.
DERIVE = [
    (r"_ten_to_chuc_ca_nhan_vi_pham$", ["@ten"]),
    (r"_dia_chi_noi_ban_giao$", ["dia_diem_lap", "kt_hen_diadiem"]),
    (r"_cap_bac_ben_ban_giao$", ["kt_tv1_capbac"]),
    (r"_chuc_vu_ben_ban_giao$", ["kt_tv1_chucvu"]),
    (r"_don_vi_ben_ban_giao$", ["kt_donvi"]),
    (r"_cap_bac_ben_nhan$", ["kt_nhan_capbac"]),
    (r"_chuc_vu_ben_nhan$", ["kt_nhan_chucvu"]),
    (r"_don_vi_ben_nhan$", ["kt_nhan_donvi"]),
    (r"ban_giao_dia_chi$", ["@diachi"]),
    (r"ban_giao_bien_ban_ket_thuc_luc$", ["@+15:kt_gio_xong", "@+15:x_bien_ban_kiem_tra_thuong_bien_ban_lap_xong_hoi"]),   # kết thúc bàn giao = giờ bắt đầu + 15 phút
    (r"ban_giao_gio_phut$", ["kt_gio_xong", "x_bien_ban_kiem_tra_thuong_bien_ban_lap_xong_hoi"]),   # bắt đầu bàn giao = giờ kết thúc biên bản kiểm tra (ĐK5a hoặc kiểm tra thường)
    (r"ban_giao_ngay_thang_nam$", ["kt_ngay", "vphc_ngay"]),
    # --- Biên bản kiểm tra thường: dùng chung với ĐK5a và phần nhập nhanh
    (r"^x_bien_ban_kiem_tra_thuong\w*_ho_ten_([1-4])$", ["kt_tv\\1_hoten"]),
    (r"^x_bien_ban_kiem_tra_thuong\w*_cap_bac_([1-4])$", ["kt_tv\\1_capbac"]),
    (r"^x_bien_ban_kiem_tra_thuong\w*_chuc_vu_([1-4])$", ["kt_tv\\1_chucvu"]),
    (r"kiem_tra_thuong\w*_nguoi_dai_dien_co_so_tiep_doan$", ["kt_daidien", "tc_daidien"]),
    (r"kiem_tra_thuong\w*_chuc_vu_nguoi_dai_dien_tiep_doan$", ["kt_daidien_chucvu", "tc_chucdanh"]),
    (r"kiem_tra_thuong\w*_so_gcn_dang_ky_doanh_nghiep$", ["tc_giayphep"]),
    (r"kiem_tra_thuong\w*_gioi_tinh$", ["tc_daidien_gt"]),
    (r"kiem_tra_thuong\w*_chuc_danh$", ["tc_chucdanh"]),
    (r"kiem_tra_thuong\w*_dia_diem_kiem_tra$", ["tc_diachi", "dia_diem_lap"]),
    (r"kiem_tra_thuong\w*_can_cu_kiem_tra$", ["kt_can_cu"]),
    (r"kiem_tra_thuong\w*_bien_ban_lap_xong_hoi$", ["kt_gio_xong"]),
    # --- Báo cáo đề xuất xử phạt
    (r"kiem_tra_thuong\w*_ho_so_phap_ly_(\d+)$", ["dk5a_hoso_\\1"]),
    (r"kiem_tra_thuong\w*_ket_qua_kiem_tra_thuc_te_(\d+)$", ["dk5a_thucte_\\1"]),
    (r"kiem_tra_thuong\w*_phat_hien_vi_pham_(\d+)$", ["dk5a_vipham_\\1"]),
    (r"bao_cao_de_xuat\w*_so_cccd_nguoi_dai_dien$", ["cn_cccd"]),
    (r"bao_cao_de_xuat\w*_can_bo_de_xuat$", ["nlap_hoten"]),
    (r"bao_cao_de_xuat\w*_khung_tien_phat_(\d+)$", ["khung_\\1"]),     # khung_N do giao diện tính từ hành vi chọn trong thư viện
    (r"bao_cao_de_xuat\w*_don_vi_lap_ho_so$", ["kt_nhan_donvi"]),
    (r"bao_cao_de_xuat\w*_chuc_vu_cua_nguoi_ky$", ["nguoi_ky_chucvu"]),
    (r"_gio_phut$", ["kt_gio", "vphc_gio"]),
    (r"_ngay_thang_nam$", ["kt_ngay", "vphc_ngay"]),
]


# Ô cần xét theo ngữ cảnh: CHỈ hiện chip gợi ý, người dùng bấm mới chèn; KHÔNG tự điền khi xuất file.
# "@dienbien" = ghép từ phần nhập ĐK5a (xử lý ở giao diện).
SUGGEST = [
    (r"bao_cao_de_xuat\w*_ngay_lap_bao_cao$", ["vphc_ngay", "qd_ngay"]),
    (r"bao_cao_de_xuat\w*_can_cu_ke_hoach_kiem_tra$", ["kt_can_cu"]),
    (r"bao_cao_de_xuat\w*_dien_bien_kiem_tra$", ["lv_dien_bien", "@dienbien"]),
    (r"bao_cao_de_xuat\w*_noi_dung_lam_viec_voi_dai_dien_co_so$", ["kt_y_kien_cs"]),
    (r"bao_cao_de_xuat\w*_ho_ten_doi_tuong_lien_quan_1$", ["ck_hoten", "kt_daidien"]),
    (r"bao_cao_de_xuat\w*_ho_ten_doi_tuong_lien_quan_2$", ["cc_hoten", "tc_uyquyen"]),
    (r"bao_cao_de_xuat\w*_noi_dung_lam_viec_doi_tuong_lien_quan_1$", ["lv_loi_khai"]),
    (r"bao_cao_de_xuat\w*_ket_qua_xac_minh_vi_pham$", ["kt_vipham", "xm_tinh_tiet_khac"]),
    (r"bao_cao_de_xuat\w*_tang_vat_phuong_tien$", ["lv_tang_vat", "tam_giu"]),
    (r"bao_cao_de_xuat\w*_tham_quyen_xu_phat\w*$", ["co_quan_xu_phat"]),
    (r"bao_cao_de_xuat\w*_ngay_nhan_ho_so$", ["kt_ngay", "vphc_ngay"]),
]


def sources(key):
    for pat, src in DERIVE:
        m = re.search(pat, key)
        if m:
            return [m.expand(x) if "\\" in x else x for x in src]
    return []


def suggest(key):
    for pat, src in SUGGEST:
        m = re.search(pat, key)
        if m:
            return [m.expand(x) if "\\" in x else x for x in src]
    return []


def _hm(v):
    """"16:30" / "16 giờ 30 phút" -> (giờ, phút) hoặc None."""
    m = re.search(r"(\d{1,2})\s*(?:giờ|h|:)\s*(\d{1,2})?", str(v or ""))
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


# chiều ngược lại: nhập ở biên bản kiểm tra thường thì các mẫu khác (báo cáo, bàn giao, thông báo, ĐK5a) cũng nhận được
BACKFILL = [(r"_gio_phut$", "kt_gio", True), (r"_ngay_thang_nam$", "kt_ngay", False), (r"_can_cu_kiem_tra$", "kt_can_cu", False),
            (r"_bien_ban_lap_xong_hoi$", "kt_gio_xong", True), (r"_ho_so_phap_ly_(\d+)$", r"dk5a_hoso_\1", False),
            (r"_ket_qua_kiem_tra_thuc_te_(\d+)$", r"dk5a_thucte_\1", False), (r"_phat_hien_vi_pham_(\d+)$", r"dk5a_vipham_\1", False)]


def backfill(raw):
    """Bản sao của raw: ô dùng chung còn trống được lấy từ ô tương ứng đã nhập ở biên bản kiểm tra thường."""
    out = dict(raw)
    for key, val in raw.items():
        if not key.startswith("x_bien_ban_kiem_tra_thuong") or not str(val or "").strip():
            continue
        if re.search(r"_dia_diem_kiem_tra$", key):            # địa điểm kiểm tra = địa chỉ cơ sở và nơi xảy ra vi phạm
            dsts = ["dia_diem_vp"] + (["tc_diachi"] if raw.get("loai_vp") in ("Tổ chức", "Hộ kinh doanh") else [])
            for d in dsts:
                if not str(out.get(d) or "").strip():
                    out[d] = val
        for pat, dst, is_time in BACKFILL:
            m = re.search(pat, key)
            if not m:
                continue
            dst = m.expand(dst)
            if not str(out.get(dst) or "").strip():
                hm = _hm(val) if is_time else None
                if not is_time:
                    out[dst] = val
                elif hm:
                    out[dst] = "%02d:%02d" % hm
            break
    return out


def derive(raw, code):
    """Bản sao của raw, ô mẫu thêm còn trống được điền từ thông tin dùng chung."""
    out = dict(raw)
    if code.startswith("x_bao_cao"):                 # báo cáo đề xuất: các mục thường ghi "Không" thì mặc định "Không"
        for k in ("tinh_tiet_tang_nang", "tinh_tiet_giam_nhe", "phat_bo_sung"):
            if not str(out.get(k) or "").strip():
                out[k] = "Không"
    org = raw.get("loai_vp") in ("Tổ chức", "Hộ kinh doanh")
    for key in list(_ST["keys"]):
        if not key.startswith(code + "_") or str(out.get(key) or "").strip():
            continue
        for s in sources(key):
            if s.startswith("@+"):                       # "@+15:khoá" = giờ của khoá nguồn cộng thêm 15 phút
                n, _, src = s[2:].partition(":")
                hm = _hm(raw.get(src))
                v = None
                if hm and hm[0] * 60 + hm[1] + int(n) < 1440:      # qua nửa đêm thì để trống (mẫu ghi "cùng ngày")
                    t = hm[0] * 60 + hm[1] + int(n)
                    v = "%02d:%02d" % (t // 60, t % 60)
                s = "@" + s            # đã là giờ chuẩn, bỏ qua bước đổi định dạng bên dưới
            else:
                if s == "@diachi":
                    a, b = ("tc_diachi", "cn_noio") if org else ("cn_noio", "tc_diachi")
                    v = raw.get(a) or raw.get(b)
                else:
                    v = ((raw.get("tc_ten") or raw.get("cn_hoten")) if org else (raw.get("cn_hoten") or raw.get("tc_ten"))) if s == "@ten" else raw.get(s)
            if str(v or "").strip():
                if s.startswith("x_") and not re.fullmatch(r"\d{1,2}:\d{2}", str(v).strip()):   # "16 giờ 30 phút" -> 16:30
                    m = re.search(r"(\d{1,2})\s*(?:giờ|h|:)\s*(\d{1,2})?", str(v))
                    if not m:
                        continue
                    v = "%02d:%02d" % (int(m.group(1)), int(m.group(2) or 0))
                out[key] = v
                break
    return out


def hide_blank(doc, heads=False):
    """Khi xuất file mẫu thêm: chỗ chưa điền KHÔNG hiện gì. Dòng chỉ có nhãn ngắn + chỗ trống thì bỏ cả dòng."""
    import engine
    n = 0
    emptied = set()
    recs = []
    for p in list(engine.paragraphs(doc)):
        t = engine.para_text(p)
        toks = list(_TOK.finditer(t))
        rec = {"p": p, "tok": bool(toks), "gone": False}
        recs.append(rec)
        if not toks:
            continue
        rest = _TOK.sub("", t)
        rest_clean = re.sub(r"[\s\t.,;:\-–+*()/…]+", " ", rest).strip()
        only_labels = len(rest_clean) <= 60 and not re.search(r"[a-zà-ỹ]{2,}\s+[a-zà-ỹ]{2,}\s+[a-zà-ỹ]{2,}\s+[a-zà-ỹ]{2,}\s+[a-zà-ỹ]{2,}\s+[a-zà-ỹ]{2,}", rest_clean)
        el = p._p
        par = el.getparent()
        if only_labels and _norm(rest) in _REST:      # dòng chưa điền gì: chỉ còn đúng phần chữ cố định của mẫu
            siblings = [c for c in par if c.tag == W + "p"]
            if par.tag == W + "tc" and len(siblings) <= 1:
                full = engine.para_text(p)       # ô bảng phải còn ít nhất một đoạn: xoá sạch chữ (cả nhãn), giữ đoạn rỗng
                if full:
                    engine.replace_span(p, 0, len(full), "")
                emptied.add(par)
                rec["gone"] = True
                n += 1
                continue
            else:
                par.remove(el)
                rec["gone"] = True
                n += 1
                continue
        for m in reversed(toks):
            before = engine.para_text(p)[:m.start()]
            lb = re.search(r"(?:^|[;,]|\.\s|^[-+*]\s*)\s*((?:(?!\.\s)[^;,:\[\]]){1,40}:)\s*$", before)
            a = lb.start(1) if lb else m.start()      # bỏ cả nhãn "Họ tên:" đứng ngay trước chỗ trống
            if not lb:                                 # bỏ chữ nối đứng ngay trước chỗ trống: "vào lúc", "ngày", "số", "đồng chí"…
                cw = re.search(r"(?<!\S)(?:vào lúc|lúc|ngày|số|tại|địa chỉ|do|quy định tại|đồng chí|đ/c|cccd số)\s*$", before, re.I)
                if cw:
                    a = cw.start()
            engine.replace_span(p, a, m.end(), "")
        for _ in range(12):                              # dọn dấu ; , còn lại
            t2 = engine.para_text(p)
            mm = (re.search(r"[;,][ \t]*(?=[;,])", t2) or re.search(r"[;,][ \t]*(?=\.?\s*$)", t2)
                  or re.match(r"(?:\s*[-+*]\s*)?([;,][ \t]*)", t2))
            if not mm:
                break
            a, b = (mm.span(1) if mm.re.groups else mm.span())
            if a == b:
                break
            engine.replace_span(p, a, b, "")
        for _ in range(4):                               # ngoặc đơn rỗng sau khi bỏ chỗ trống bên trong
            mm = re.search(r"\s*\(\s*\)", engine.para_text(p))
            if not mm:
                break
            engine.replace_span(p, mm.start(), mm.end(), "")
        for _ in range(4):                               # khoảng trắng đứng trước dấu câu
            mm = re.search(r"(?<=\S) +(?=[.,;](?:\s|$))", engine.para_text(p))
            if not mm:
                break
            engine.replace_span(p, mm.start(), mm.end(), "")
        for _ in range(8):                               # gộp khoảng trắng thừa do bỏ chỗ trống
            mm = re.search(r"(?<=\S)  +(?=\S)", engine.para_text(p))
            if not mm:
                break
            engine.replace_span(p, mm.start(), mm.end(), " ")
        n += 1
    for tc in emptied:                                   # hàng bảng mà mọi ô đều đã trống thì bỏ cả hàng
        tr = tc.getparent()
        if tr is None or tr.tag != W + "tr":
            continue
        tbl = tr.getparent()
        if tbl is None:
            continue                                     # hàng này đã bỏ ở lượt trước (nhiều ô cùng hàng)
        if all(not "".join(t.text or "" for t in c.iter(W + "t")).strip() for c in tr.findall(W + "tc")) and len(tbl.findall(W + "tr")) > 1:
            tbl.remove(tr)
    if heads:
        _drop_empty_heads(recs)
    return n


_HEAD = re.compile(r"^\s*(?:[IVXLC]+\.|\d+\.)\s+\S")


def _drop_empty_heads(recs):
    """Tuỳ chọn: bỏ tiêu đề mục (I., 2., "Kiểm tra thực tế:") khi mọi dòng bên dưới đều đã trống và bị bỏ."""
    import engine
    for _round in range(4):
        changed = False
        for i, r in enumerate(recs):
            if r["tok"] or r["gone"]:
                continue
            t = engine.para_text(r["p"]).strip()
            if not t or len(t) > 110 or not (_HEAD.match(t) or t.endswith(":")):
                continue
            j = i + 1
            while j < len(recs) and recs[j]["gone"]:
                j += 1
            if j == i + 1:
                continue                      # bên dưới không có dòng nào bị bỏ
            if j < len(recs) and recs[j]["tok"]:
                continue                      # tiếp theo là dòng có điền
            par = r["p"]._p.getparent()
            if par is None or (par.tag == W + "tc" and len([c for c in par if c.tag == W + "p"]) <= 1):
                continue
            par.remove(r["p"]._p)
            r["gone"] = True
            changed = True
        if not changed:
            break


# Hộ kinh doanh: các nhãn của tổ chức được thay bằng nhãn của hộ kinh doanh (chỉ chữ cố định của mẫu, không đụng ô điền).
HKD_SWAP = [
    ("Số GCN đăng ký đầu tư/doanh nghiệp hoặc GP thành lập/đăng ký hoạt động", "Số GCN đăng ký hộ kinh doanh"),
    ("Mã số doanh nghiệp", "Mã số hộ kinh doanh"),
]


def hkd_swap(doc):
    import engine
    for p in list(engine.paragraphs(doc)):
        for a, b in HKD_SWAP:
            t = engine.para_text(p)
            i = t.find(a)
            if i >= 0:
                engine.replace_span(p, i, i + len(a), b)
