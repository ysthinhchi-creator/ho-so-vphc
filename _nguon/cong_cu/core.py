# -*- coding: utf-8 -*-
"""Lõi: chuẩn hoá dữ liệu, siêu dữ liệu cho giao diện, và tạo biểu mẫu."""
import re, os, datetime
from pathlib import Path
from docx import Document
import mapping
from engine import apply_rule, choose_placeholders

FORM_LABELS = {
    "vphc": ("Biên bản vi phạm hành chính", "Mẫu BB01"),
    "xm": ("Biên bản xác minh tình tiết", "Mẫu BB05"),
    "lv": ("Biên bản làm việc", "Mẫu BB02"),
    "qd2": ("Quyết định xử phạt VPHC", "Mẫu QĐ02 (có lập biên bản)"),
    "tb1": ("Thông báo kết quả xử lý VPHC", "TB-PC06 · gửi Sở, Công an phường"),
    "tb2": ("Thông báo kết quả kiểm tra cơ sở", "TB-PC06-Đ3 · theo TT 187/2026"),
    "tb3": ("Thông báo chấn chỉnh cơ sở vi phạm", "TB-PC06 · gửi cơ sở"),
    "dk5a": ("Biên bản kiểm tra cơ sở kinh doanh có điều kiện", "Mẫu ĐK5a · theo NĐ 96/2016"),
}
FORM_ORDER = ["vphc", "xm", "lv", "qd2", "tb1", "tb2", "tb3", "dk5a"]
# Thứ tự hiển thị và đánh số tệp xuất (mẫu thêm mới không có trong danh sách này được xếp cuối)
ORDER_PREF = ["x_bien_ban_kiem_tra_thuong", "dk5a", "x_bien_ban_ban_giao", "tb2", "lv", "xm", "vphc", "qd2",
              "x_bao_cao_de_xuat_xu_phat", "tb3", "tb1"]


def reorder():
    pos = {c: i for i, c in enumerate(FORM_ORDER)}
    pref = {c: i for i, c in enumerate(ORDER_PREF)}
    FORM_ORDER.sort(key=lambda c: (pref.get(c, 100), pos[c]))
LONG = {"hanh_vi", "quy_dinh", "can_cu_lap_bb", "can_cu_xm", "qd_can_cu_nghidinh", "qd_can_cu_khac",
        "khac_phuc_cu_the", "phat_bo_sung_cu_the", "tam_giu", "thiet_hai_muc_do", "bien_phap_ngan_chan",
        "qd_thamquyen", "co_quan_xu_phat", "nguoi_thiet_hai", "tc_giayphep", "cn_noio", "tc_diachi", "tb_vipham",
        "kt_ketqua", "kt_xuly", "kt_tailieu", "kt_can_cu", "kt_nganh_nghe", "kt_giay_to_khac", "kt_dichvu",
        "kt_noidung_khac", "kt_vipham", "kt_y_kien_cs", "kt_ket_luan", "kt_ghi_chu_hoso", "kt_noidung_them"}
DERIVED = {"nguoi_bb_ten", "nguoi_vp_ten", "ten_nguoi_bi_phat", "hanh_vi_nt", "quy_dinh_nt", "dia_chi_co_so", "muc_phat_so"}
# thông tin dẫn xuất -> các ô nhập thật mà nó dựa vào (để biết ô nhập nào dùng cho biểu mẫu nào)
MAXB = 30     # số hành vi tối đa trong một biên bản/quyết định (đủ rộng để coi như không giới hạn)
ALIAS = {"hanh_vi_nt": ["hanh_vi"], "quy_dinh_nt": ["quy_dinh"], "ten_nguoi_bi_phat": ["cn_hoten", "tc_ten"],
         "nguoi_vp_ten": ["cn_hoten", "tc_daidien"], "kho_bac_full": ["kho_bac"],
         "dia_chi_co_so": ["cn_noio", "tc_diachi"], "muc_phat_so": ["muc_phat"],
         # ĐK5a: ô bỏ trống thì tự lấy từ phần đã nhập ở chỗ khác
         "kt_daidien": ["tc_daidien"], "kt_daidien_chucvu": ["tc_chucdanh"], "kt_vipham": ["hanh_vi", "quy_dinh"],
         "kt_ghi_chu_hoso": ["kt_daidien", "tc_daidien", "tc_daidien_gt"], "kt_ghi_bb": ["kt_tv1_hoten", "kt_tv1_capbac", "nlap_hoten"],
         "kt_ket_luan": ["kt_hen_diadiem", "kt_hen_gio", "kt_hen_ngay"]}
for _k in range(1, MAXB + 1):
    ALIAS["hanh_vi_%d_p" % _k] = ["hanh_vi_%d" % _k]
    ALIAS["quy_dinh_%d_p" % _k] = ["quy_dinh_%d" % _k]
ALIAS["nguoi_bb_ten"] = ["tc_uyquyen", "cn_hoten", "tc_daidien"]
ALIAS["tb_vipham"] = ["hanh_vi", "quy_dinh", "muc_phat", "tb_doituong"]
for _key, _base in mapping.SIGNERS:
    ALIAS[_key] = ALIAS.get(_base, [] if _base in ("lanhdao", "giao", "nhan") else [_base])
_PH = re.compile(r"\{(\w+)(?:\.\w)?\}")


def field_forms():
    """khoá -> tập mã biểu mẫu có dùng (suy ra từ các quy tắc điền)."""
    used = {}
    for r in mapping.RULES:
        for k in _PH.findall(r["fmt"]):
            for f in r["forms"]:
                used.setdefault(k, set()).add(f)
    # số hành vi quyết định cách dàn trang của biên bản/quyết định
    for k in ("hanh_vi", "quy_dinh"):
        used.setdefault(k, set()).update(("vphc", "xm", "qd2"))
    for k in range(1, MAXB + 1):
        used["gt_%d" % k] = {"vphc"}
    for _k in ("tc_thaydoi_lan", "tc_thaydoi_ngay", "tc_thaydoi_lan2", "tc_thaydoi_ngay2", "tc_thaydoi_lan3", "tc_thaydoi_ngay3"):
        used[_k] = set(used.get("tc_gcn_thaydoi", ()))
    for k in range(1, MAXB + 1):          # thông báo ghép từng hành vi + mức phạt
        for a in ("hanh_vi_%d", "quy_dinh_%d", "muc_phat_%d"):
            used.setdefault(a % k, set()).update(("tb1", "tb2", "tb3"))
    used["loai_vp"] = set(mapping.ALL)
    used["co_bo_sung"] = used["co_khac_phuc"] = {"qd2"}
    for alias, reals in ALIAS.items():
        for r in reals:
            used.setdefault(r, set()).update(used.get(alias, ()))
    return used


HINTS = {}          # khoá thông tin -> chữ gợi ý mờ trong ô nhập (do mau_them đặt)


def meta():
    import mau_them
    reorder()
    used = field_forms()
    fields = []
    for key, group, label, typ, note in mapping.FIELDS:
        forms = sorted((f for f in used.get(key, []) if f in FORM_ORDER), key=FORM_ORDER.index)
        if not forms:
            continue
        fields.append(dict(key=key, group=group, label=label, type=typ, note=note, forms=forms, long=key in LONG, hint=HINTS.get(key, ""), src=(mau_them.sources(key) if key.startswith("x_") else []), sug=(mau_them.suggest(key) if key.startswith("x_") else [])))
    return dict(fields=fields,
                forms=[dict(code=c, name=FORM_LABELS[c][0], sub=FORM_LABELS[c][1], dyn=c.startswith("x_")) for c in FORM_ORDER])


# ---------------------------------------------------------------- chuẩn hoá giá trị
def parse_date(v):
    s = str(v).strip().split(" ")[0] if re.match(r"^\d{4}-\d{1,2}-\d{1,2}", str(v).strip()) else str(v)       # 2026-08-17 hoặc 2026-08-17 00:00:00 (dán từ Excel)
    mi = re.match(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$", s)
    m = re.match(r"^\s*(\d{1,2})\s*[/\-.]\s*(\d{1,2})\s*[/\-.]\s*(\d{4})\s*$", str(v))
    if mi:
        y, mo, d = map(int, mi.groups())
    elif m:
        d, mo, y = map(int, m.groups())
    else:
        return None
    try:
        datetime.date(y, mo, d)
    except ValueError:
        return None
    return {"full": f"{d:02d}/{mo:02d}/{y}", "d": f"{d:02d}", "m": f"{mo:02d}", "y": str(y)}


def parse_time(v):
    v = str(v).strip().lower()
    v = re.sub(r"\s+", " ", v).replace("’", "'")
    m = (re.match(r"^(\d{1,2})\s*(?:[:hg.]|giờ|gio)\s*(\d{1,2})?\s*(?:p|ph|phút|phut|'|:\d{1,2})?$", v)       # 15:10, 15h10, 15 giờ 10 phút, 15:10:00 (Excel)
         or re.match(r"^(\d{1,2})(\d{2})$", v) or re.match(r"^(\d{1,2})$", v))
    if not m:
        return None
    h, mi = int(m.group(1)), int((m.group(2) if m.re.groups > 1 else None) or 0)
    if h > 23 or mi > 59:
        return None
    return {"full": f"{h:02d}:{mi:02d}", "h": f"{h:02d}", "p": f"{mi:02d}"}


def normalize(raw):
    types = {k: t for k, _g, _l, t, _n in mapping.FIELDS}
    out, bad = {}, []
    for k, v in raw.items():
        if v is None or str(v).strip() == "":
            continue
        t = types.get(k, "text")
        if t == "date":
            p = parse_date(v)
        elif t == "time":
            p = parse_time(v)
        else:
            p = str(v).strip()
        if p is None:
            bad.append(k)
        else:
            out[k] = p
    if out.get("loai_vp") == "Hộ kinh doanh":
        out["hkd"] = "1"                              # để biểu mẫu thêm đổi "doanh nghiệp" thành "hộ kinh doanh"
    if out.get("loai_vp") == "Hộ kinh doanh":        # hộ kinh doanh: điền như tổ chức (khối thông tin tổ chức); mức phạt như cá nhân do giao diện tính
        out["loai_vp"] = "Tổ chức"
    tc = out.get("loai_vp") == "Tổ chức"
    if tc:       # tổ chức: người đứng tên là tổ chức/người đại diện; cá nhân: là cá nhân vi phạm
        out["nguoi_vp_ten"] = out.get("tc_daidien") or out.get("cn_hoten")
        out["ten_nguoi_bi_phat"] = out.get("tc_ten") or out.get("cn_hoten")
    else:
        out["nguoi_vp_ten"] = out.get("cn_hoten") or out.get("tc_daidien")
        out["ten_nguoi_bi_phat"] = out.get("cn_hoten") or out.get("tc_ten")
    # nhiều hành vi: hanh_vi_1..n, quy_dinh_1..n, muc_phat_1..n (từ danh sách hành vi đã chọn); nếu chỉ nhập tay thì coi là 1 hành vi
    n = 0
    for k in range(1, MAXB + 1):
        if out.get("hanh_vi_%d" % k) or out.get("quy_dinh_%d" % k):
            n = k
    if n == 0 and (out.get("hanh_vi") or out.get("quy_dinh")):
        for a in ("hanh_vi", "quy_dinh"):
            if out.get(a):
                out[a + "_1"] = out[a]
        n = 1
    try:
        n = max(n, min(MAXB, int(out.get("xr_hv") or 0)))       # người dùng bấm "+ Thêm hành vi": dựng sẵn khối hành vi trống
    except (TypeError, ValueError):
        pass
    out["n_beh"] = n
    for k in range(1, n + 1):
        hv = out.get("hanh_vi_%d" % k)
        if hv:
            s = str(hv).strip().rstrip(" .;,")
            out["hanh_vi_%d_p" % k] = s[:1].upper() + s[1:] + (";" if k < n else ".")
        qd = out.get("quy_dinh_%d" % k)
        if qd:
            s = str(qd).strip().rstrip(" .;,")
            out["quy_dinh_%d" % k] = s
            out["quy_dinh_%d_p" % k] = s + (";" if k < n else ".")
        mp = out.get("muc_phat_%d" % k)
        if mp:
            out["muc_phat_%d" % k] = re.sub(r"\s*đồng\.?\s*$", "", str(mp), flags=re.I)
    # quyền giải trình (Điều 61 Luật XLVPHC): phân từng hành vi vào nhóm "được" / "không được" giải trình
    co, kh = [], []
    for k in range(1, n + 1):
        g, qd = out.get("gt_%d" % k), out.get("quy_dinh_%d" % k)
        if g in ("co", "khong") and qd:
            (co if g == "co" else kh).append(qd)
    if n and len(co) + len(kh) == n:
        out["gt_co_list"] = "; ".join(co) + "." if co else None
        out["gt_khong_list"] = "; ".join(kh) + "." if kh else None
        out["gt_co_none"] = None if co else "(không có)"
        out["gt_khong_none"] = None if kh else "(không có)"
        out["gt_none"] = "1" if not co else None
    kb = str(out.get("kho_bac") or "").strip()      # "khu vực 2" -> "Kho bạc Nhà nước khu vực 2"
    if kb:
        out["kho_bac_full"] = kb if re.match(r"(?i)kho bạc", kb) else "Kho bạc Nhà nước " + kb
    out["dia_chi_co_so"] = (out.get("tc_diachi") or out.get("cn_noio")) if tc else (out.get("cn_noio") or out.get("tc_diachi"))
    # GCN đăng ký có thay đổi: giữ nguyên cấu trúc mẫu, chỉ nối thêm "; đăng ký thay đổi lần thứ N ngày … (nơi cấp: …)" khi có nhập
    if not out.get("tc_gcn_thaydoi"):                  # nhập có cấu trúc: tối đa 3 lần thay đổi (lần thứ + ngày)
        _ds = []
        for _i in ("", "2", "3"):
            _l, _nd = out.get("tc_thaydoi_lan" + _i), out.get("tc_thaydoi_ngay" + _i)
            _nd = _nd.get("full") if isinstance(_nd, dict) else _nd
            if _l or _nd:
                _mm = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", str(_nd or ""))
                if _mm:
                    _nd = "%d tháng %d năm %s" % (int(_mm.group(1)), int(_mm.group(2)), _mm.group(3))
                _ds.append(("đăng ký thay đổi lần thứ %s" % _l if _l else "đăng ký thay đổi") + (" ngày %s" % _nd if _nd else ""))
        if _ds:
            out["tc_gcn_thaydoi"] = "; ".join(_ds)
    if out.get("tc_gcn_thaydoi"):
        out["tc_gcn_thaydoi"] = "; " + str(out["tc_gcn_thaydoi"]).strip().lstrip(";, ")
    for _k in ("qd_can_cu_nghidinh", "qd_can_cu_khac"):          # mẫu đã có sẵn chữ "Căn cứ": bỏ chữ thừa khi dán từ Excel
        if isinstance(out.get(_k), str):
            out[_k] = re.sub(r"[;,.\s]+$", "", re.sub(r"\s+", " ", re.sub(r"(?i)(^|;\s*)căn cứ\s+", r"\1", out[_k])).strip())
    if isinstance(out.get("gqxp_so"), str):                  # mẫu tự thêm đuôi "/QĐ-GQXP"
        out["gqxp_so"] = re.sub(r"\s*/\s*QĐ-GQXP\s*$", "", out["gqxp_so"].strip())
    out = {k: v for k, v in out.items() if v not in (None, "")}
    # biên bản ĐK5a: gõ "không" ở ô bổ sung → ẩn dòng đó khi in; nhiều dòng thì mỗi ý một gạch đầu dòng
    for k in ("kt_noidung_them", "kt_noidung_khac", "kt_giay_to_khac", "kt_can_cu", "kt_ghi_chu_hoso"):
        if str(out.get(k, "")).strip().lower().rstrip(". ") in ("không", "khong", "ko", "k", "không có", "khong co"):
            del out[k]
            out["kt_hide_" + k] = "1"
    for k, dash_all in (("kt_noidung_them", False), ("kt_noidung_khac", False), ("kt_vipham", True), ("kt_ket_luan", True)):
        if out.get(k) and "\n" in str(out[k]):
            ls = [x.strip() for x in str(out[k]).split("\n") if x.strip()]
            pre = lambda x: x if re.match(r"^[-+•*]\s", x) else "- " + x
            out[k] = "\n".join(([pre(x) for x in ls] if dash_all else [ls[0]] + [pre(x) for x in ls[1:]]))
            if not dash_all:
                out[k] = out[k].replace("\n- ", "\n- ")
    if out.get("muc_phat"):        # "1.000.000 đồng" -> "1.000.000" khi mẫu đã có sẵn chữ "đồng"
        out["muc_phat_so"] = re.sub(r"\s*đồng\.?\s*$", "", str(out["muc_phat"]), flags=re.I)
    # bản không có dấu chấm/chấm phẩy cuối, để chèn giữa câu
    for src, dst in (("hanh_vi", "hanh_vi_nt"), ("quy_dinh", "quy_dinh_nt")):
        if out.get(src):
            out[dst] = str(out[src]).rstrip(" .;,")
    if out.get("n_beh", 0) > 1:     # nhiều hành vi: các thông báo ghép đủ các hành vi/điều khoản, không chỉ hành vi đầu
        for src, dst in (("hanh_vi", "hanh_vi_nt"), ("quy_dinh", "quy_dinh_nt")):
            ls = [str(out.get("%s_%d" % (src, k)) or "").strip().rstrip(" .;,") for k in range(1, out["n_beh"] + 1)]
            ls = [x for x in ls if x]
            if len(ls) > 1:
                out[dst] = "; ".join(("%s" % x) for x in ls)
    for k in ("kt_ketqua", "kt_xuly", "kt_tailieu", "kt_can_cu", "kt_giay_to_khac"):
        if out.get(k):
            out[k] = str(out[k]).rstrip(" .;")
    # biên bản kiểm tra ĐK5a: ô bỏ trống thì lấy sẵn từ thông tin đã có
    if not out.get("kt_daidien") and out.get("tc_daidien"):
        out["kt_daidien"] = out["tc_daidien"]
    if not out.get("kt_daidien_chucvu") and out.get("tc_chucdanh"):
        out["kt_daidien_chucvu"] = out["tc_chucdanh"]
    if not out.get("kt_vipham") and out.get("hanh_vi_nt"):
        out["kt_vipham"] = "Cơ sở có hành vi " + out["hanh_vi_nt"] + (", vi phạm quy định tại " + out["quy_dinh_nt"] if out.get("quy_dinh_nt") else "") + "."
    out.setdefault("kt_y_kien_cs", "Đã đọc và thừa nhận nội dung ghi trong biên bản là đúng.")
    if not out.get("kt_ket_luan") and out.get("kt_hen_ngay"):
        d = out["kt_hen_ngay"]
        d = d["full"] if isinstance(d, dict) else d
        g = out.get("kt_hen_gio")
        g = g["full"] if isinstance(g, dict) else g
        out["kt_ket_luan"] = ("Yêu cầu đại diện cơ sở có mặt" + (" tại " + out["kt_hen_diadiem"].rstrip(" .") if out.get("kt_hen_diadiem") else "")
                              + (" vào lúc " + g if g else "") + " ngày " + d + " để làm rõ nội dung vi phạm.")
    # biên bản làm việc / vi phạm: có người đại diện theo ủy quyền thì người này nhận biên bản và ký
    out["nguoi_bb_ten"] = (out.get("tc_uyquyen") if tc else None) or out.get("nguoi_vp_ten")
    out.setdefault("qd_thamquyen", "TRƯỞNG PHÒNG CẢNH SÁT QUẢN LÝ HÀNH CHÍNH VỀ TRẬT TỰ XÃ HỘI")
    if not out.get("tb_vipham"):
        doan = tb_violations(out, tc)
        if doan:
            out["tb_vipham"] = doan
    # danh sách theo từng hành vi: bắt đầu ở dòng mới, không dính vào nhãn của mẫu
    for k in ("tinh_tiet_giam_nhe", "tinh_tiet_tang_nang", "xm_tinh_tiet_khac", "phat_bo_sung_cu_the", "khac_phuc_cu_the"):
        v = str(out.get(k) or "").strip()
        if v.startswith("- Hành vi "):
            out[k] = "\n" + v
    for key, base in mapping.SIGNERS:
        if not out.get(key) and out.get(base):
            out[key] = out[base]
    out = {k: v for k, v in out.items() if v not in (None, "")}
    if not out.get("kt_ghi_bb"):
        if out.get("kt_tv1_hoten"):
            out["kt_ghi_bb"] = ((out.get("kt_tv1_capbac") or "") + " " + out["kt_tv1_hoten"]).strip()
        elif out.get("nlap_hoten"):
            out["kt_ghi_bb"] = out["nlap_hoten"]
    return out, bad


def tb_violations(v, tc):
    """Đoạn hành vi trong các thông báo: hành vi, quy định tại ..., mức phạt đối với tổ chức/cá nhân; từ 2 hành vi có thêm dòng tổng."""
    dt = v.get("tb_doituong") or ("hộ kinh doanh" if v.get("hkd") else ("tổ chức" if tc else "cá nhân"))
    n = v.get("n_beh") or 0
    items, amounts = [], []
    for k in range(1, n + 1):
        hv = str(v.get("hanh_vi_%d" % k) or "").strip().rstrip(" .;,")
        if not hv and not v.get("quy_dinh_%d" % k):
            continue
        if len(hv) > 1 and hv[1].islower():
            hv = hv[0].lower() + hv[1:]
        tien = v.get("muc_phat_%d" % k) or (v.get("muc_phat_so") if n == 1 else None)
        qd = str(v.get("quy_dinh_%d" % k) or "").strip()
        s = hv + (", quy định tại " + qd if qd else "")
        if tien:
            s += ", mức phạt đối với %s là %s đồng" % (dt, tien)
            amounts.append(int(re.sub(r"\D", "", str(tien)) or 0))
        items.append(s)
    if len(items) < 2:
        return items[0] if items else ""
    lines = ["- Hành vi %d: %s;" % (i, s) for i, s in enumerate(items, 1)]
    tong = v.get("muc_phat_so")
    if not tong and len(amounts) == len(items):
        tong = "{:,}".format(sum(amounts)).replace(",", ".")
    if tong:
        lines.append("Tổng mức tiền phạt là: %s đồng" % tong)
    else:
        lines[-1] = lines[-1].rstrip(";")
    return "\n" + "\n".join(lines)


def detect_form(name):
    low = name.lower()
    for kw, code in mapping.FORM_BY_FILENAME:
        if kw in low:
            return code
    return None


def scan_templates(tdir):
    """Trả về {mã: dict(path, status)} với status: ok | doc | missing."""
    import mau_them
    mau_them.register(tdir)          # biểu mẫu thêm: file không thuộc mẫu có sẵn được nhận tự động
    reorder()
    res = {c: dict(path=None, status="missing", file=None) for c in FORM_ORDER}
    for p in sorted(Path(tdir).iterdir()):
        if not p.is_file() or p.name.startswith("~$"):
            continue
        code = detect_form(p.stem) or mau_them._ST["pcode"].get(str(p))
        if not code:
            continue
        if p.suffix.lower() == ".docx":
            res[code] = dict(path=str(p), status="ok", file=p.name)
        elif p.suffix.lower() == ".doc" and res[code]["status"] != "ok":
            res[code] = dict(path=str(p), status="doc", file=p.name)
    return res


def strip_notes(doc):
    """Xoá phần chú thích hướng dẫn cuối mẫu (các đoạn sau dòng gạch ____ ở cuối)."""
    body = doc.element.body
    paras = [c for c in body.iterchildren() if c.tag == "{%s}p" % mapping_ns()]
    sep = None
    for c in paras:
        t = "".join(x.text or "" for x in c.iter("{%s}t" % mapping_ns())).strip()
        if re.fullmatch(r"_{5,}", t):
            sep = c
    if sep is None:
        return
    after = False
    for c in list(body.iterchildren()):
        if c is sep:
            after = True
        if after and c.tag == "{%s}p" % mapping_ns():
            body.remove(c)


def mapping_ns():
    return "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def set_para_text(p, new):
    from engine import para_text, replace_span
    old = para_text(p)
    new = new.replace("\xa0", " ")
    if old == new:
        return
    a = 0
    while a < min(len(old), len(new)) and old[a] == new[a]:
        a += 1
    b = 0
    while b < min(len(old), len(new)) - a and old[-1 - b] == new[-1 - b]:
        b += 1
    s, e = a, len(old) - b
    mid = new[a:len(new) - b]
    if e > s:
        replace_span(p, s, e, mid)
    elif s > 0:
        replace_span(p, s - 1, s, old[s - 1] + mid)
    elif e < len(old):
        replace_span(p, s, s + 1, mid + old[s])
    else:
        if p.runs:                      # đoạn mới thêm: gõ vào run rỗng để giữ phông, cỡ chữ
            p.runs[-1].add_text(mid)
        else:
            p.add_run(mid)
        from engine import _TXT
        _TXT.pop(p._p, None)


def _clear_p(p_el):
    """Xóa chữ của một đoạn chép ra, giữ định dạng đoạn và định dạng chữ đầu tiên."""
    import copy
    from engine import W
    rpr = None
    for r in p_el.iter(W + "r"):
        if r.find(W + "t") is not None and r.find(W + "rPr") is not None:
            rpr = copy.deepcopy(r.find(W + "rPr"))
            break
    for ch in list(p_el):
        if ch.tag != W + "pPr":
            p_el.remove(ch)
    for s in p_el.findall(W + "pPr/" + W + "sectPr"):
        s.getparent().remove(s)
    r = p_el.makeelement(W + "r", {})
    if rpr is not None:
        r.append(rpr)
    r.append(p_el.makeelement(W + "t", {}))
    p_el.append(r)


def _span(tc):
    from engine import W
    g = tc.find(W + "tcPr/" + W + "gridSpan")
    return int(g.get(W + "val")) if g is not None else 1


def _set_span(tc, n):
    from engine import W
    pr = tc.find(W + "tcPr")
    g = pr.find(W + "gridSpan")
    if n <= 1:
        if g is not None:
            pr.remove(g)
        return
    if g is None:
        g = pr.makeelement(W + "gridSpan", {})
        w = pr.find(W + "tcW")
        pr.insert(list(pr).index(w) + 1 if w is not None else 0, g)
    g.set(W + "val", str(n))


def _cell_at(tr, col):
    from engine import W
    c = 0
    for tc in tr.findall(W + "tc"):
        if c <= col < c + _span(tc):
            return tc
        c += _span(tc)
    return None


def _fit_widths(tbl, total):
    """Chia lại độ rộng cột cho vừa bề ngang cũ của bảng."""
    from engine import W
    cols = tbl.findall(W + "tblGrid/" + W + "gridCol")
    ws = [int(c.get(W + "w") or 0) for c in cols]
    if not sum(ws) or not total:
        return
    ws = [max(1, round(w * total / sum(ws))) for w in ws]
    for c, w in zip(cols, ws):
        c.set(W + "w", str(w))
    for tr in tbl.findall(W + "tr"):
        i = 0
        for tc in tr.findall(W + "tc"):
            n = _span(tc)
            tcw = tc.find(W + "tcPr/" + W + "tcW")
            if tcw is not None and tcw.get(W + "type") == "dxa":
                tcw.set(W + "w", str(sum(ws[i:i + n])))
            i += n


def _drop(el):
    """Bỏ một bảng; ô chứa nó vẫn phải còn ít nhất một đoạn."""
    from engine import W
    par = el.getparent()
    par.remove(el)
    if par.tag == W + "tc" and par.find(W + "p") is None:
        par.append(par.makeelement(W + "p", {}))


def apply_struct(doc, ops, ids):
    """Thêm/bớt đoạn, hàng, cột CHỈ trên bản đang điền của hồ sơ (file mẫu gốc không bị sửa).
    ids: {phần tử đoạn: mã đoạn}; đoạn mới nhận mã 100000 + số thao tác * 1000 + thứ tự."""
    import copy
    from engine import W, paragraphs, para_text
    from docx.text.paragraph import Paragraph
    for op in ops:
        kind, pid = op.get("op"), op.get("i")
        live = [p for p in paragraphs(doc) if p._p in ids]
        hit = next((p for p in live if ids[p._p] == pid), None)
        base = op.get("base") or ""
        if base and (hit is None or para_text(hit) != base):      # dữ liệu đổi làm lệch vị trí → tìm lại theo nội dung
            same = [p for p in live if para_text(p) == base]
            if len(same) == 1:
                hit = same[0]
        if hit is None:
            continue
        el = hit._p
        tc = next((a for a in el.iterancestors() if a.tag == W + "tc"), None)
        new = []
        if kind == "padd":
            c = copy.deepcopy(el)
            _clear_p(c)
            el.addnext(c)
            new = [c]
        elif kind == "pdel":
            par = el.getparent()
            if el.find(W + "pPr/" + W + "sectPr") is not None or (par.tag == W + "tc" and len(par.findall(W + "p")) < 2):
                _clear_p(el)
            else:
                par.remove(el)
        elif tc is not None:
            tr = tc.getparent()
            tbl = tr.getparent()
            if kind == "radd":
                r = copy.deepcopy(tr)
                for x in r.iter(W + "p"):
                    _clear_p(x)
                    new.append(x)
                tr.addnext(r)
            elif kind == "rdel":
                if len(tbl.findall(W + "tr")) < 2:
                    _drop(tbl)
                else:
                    tbl.remove(tr)
            elif kind in ("cadd", "cdel"):
                col = 0
                for x in tr.findall(W + "tc"):
                    if x is tc:
                        break
                    col += _span(x)
                grid = tbl.find(W + "tblGrid")
                cols = grid.findall(W + "gridCol") if grid is not None else []
                if col >= len(cols):
                    continue
                if kind == "cdel" and len(cols) < 2:
                    _drop(tbl)
                else:
                    total = sum(int(c.get(W + "w") or 0) for c in cols)
                    for row in tbl.findall(W + "tr"):
                        x = _cell_at(row, col)
                        if x is None:
                            continue
                        if _span(x) > 1:
                            _set_span(x, _span(x) + (1 if kind == "cadd" else -1))
                        elif kind == "cadd":
                            y = copy.deepcopy(x)
                            ps = y.findall(W + "p")
                            for z in list(y):
                                if z.tag != W + "tcPr" and (not ps or z is not ps[0]):
                                    y.remove(z)
                            if not ps:
                                y.append(y.makeelement(W + "p", {}))
                            _clear_p(y.find(W + "p"))
                            new.append(y.find(W + "p"))
                            x.addnext(y)
                        else:
                            row.remove(x)
                            if row.find(W + "tc") is None:
                                tbl.remove(row)
                    if kind == "cadd":
                        cols[col].addnext(copy.deepcopy(cols[col]))
                    else:
                        grid.remove(cols[col])
                    _fit_widths(tbl, total)
        for k, x in enumerate(new[:1000]):
            ids[x] = 100000 + int(op.get("n") or 0) * 1000 + k
        doc._pcache = None


def apply_edits(doc, edits, ids=None):
    from engine import paragraphs, para_text
    if not edits:
        return 0
    paras = paragraphs(doc)
    by = {ids[p._p]: p for p in paras if p._p in ids} if ids is not None else dict(enumerate(paras))
    n = 0
    for ed in edits:
        p = by.get(ed.get("i")) if not ed.get("op") else None
        if p is not None and para_text(p) == ed.get("base"):
            set_para_text(p, ed.get("text", ""))
            n += 1
    return n


def apply_fmt(doc, ops, ids):
    """Đậm, nghiêng, gạch chân, cỡ chữ, căn lề do người dùng chọn cho riêng hồ sơ này."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt
    from docx.text.run import Run
    from engine import W, paragraphs, para_text, run_text, _split_run
    by = {ids[p._p]: p for p in paragraphs(doc) if p._p in ids}
    for op in ops:
        p, k, v = by.get(op.get("i")), op.get("k"), op.get("v")
        if p is None:
            continue
        if k == "al":
            p.alignment = WD_ALIGN_PARAGRAPH(int(v))
            continue
        text, t, s = para_text(p), op.get("t") or "", int(op.get("s") or 0)
        if not t:
            continue
        if text[s:s + len(t)] != t:                       # chữ trong đoạn đã đổi → tìm lại chỗ gần nhất
            at = [m.start() for m in re.finditer(re.escape(t), text)]
            if not at:
                continue
            s = min(at, key=lambda x: abs(x - s))
        e = s + len(t)
        _split_run(p, s)
        _split_run(p, e)
        pos = 0
        for r in p._p.findall(W + "r"):
            a, b = pos, pos + len(run_text(r))
            pos = b
            if a < s or b > e or a == b:
                continue
            run = Run(r, p)
            if k == "b":
                run.bold = bool(v)
            elif k == "i":
                run.italic = bool(v)
            elif k == "u":
                run.underline = bool(v)
            elif k == "sz":
                run.font.size = Pt(max(6, min(36, float(v))))


def layout_behaviours(doc, n):
    """Mẫu có sẵn 2 dòng 'Hành vi 1/2': với 1 hành vi thì bỏ dòng thừa và nhãn 'Hành vi 1:', với 3+ hành vi thì nhân thêm dòng."""
    import copy
    from docx.text.paragraph import Paragraph
    from engine import paragraphs, para_text
    kmax = min(max(n, 0), MAXB)
    if n < 3 and any(re.match(r"^Hành vi 3: ", para_text(p)) for p in paragraphs(doc)):
        # mẫu có sẵn 3 khối "Hành vi 1–3" (hành vi + các dòng "- Vi phạm quy định…/Khung tiền phạt/Tình tiết/Hình thức"): chỉ giữ số khối đang dùng
        for k in (3, 2):
            if k <= max(n, 1):
                continue
            ps = list(paragraphs(doc))
            i0 = next((i for i, p in enumerate(ps) if re.match(r"^Hành vi %d: " % k, para_text(p))), None)
            if i0 is None:
                continue
            j = i0 + 1
            while j < len(ps) and j < i0 + 8 and re.match(r"^- (Vi phạm quy định|Khung tiền phạt|Tình tiết tăng nặng|Hình thức xử phạt chính)", para_text(ps[j])):
                j += 1
            for p in ps[i0:j]:
                p._p.getparent().remove(p._p)
            doc._pcache = None
    if n <= 0:
        return
    for p in list(paragraphs(doc)):
        t = para_text(p)
        if re.match(r"^(?:2\. Đã (?:có|thực hiện)[^:]*hành vi vi phạm hành chính:|3\. Quy định tại:|Cụ thể:)\s*\(\d+\)\s*$", t):
            set_para_text(p, re.sub(r"\s*\(\d+\)\s*$", "", t))        # bỏ số chú thích (8), (9), (11)
    if n == 1:
        for p in list(paragraphs(doc)):
            t = para_text(p)
            if re.match(r"^Hành vi 2\b", t) or re.match(r"^Hành vi 1 \(", t):
                p._p.getparent().remove(p._p)
            elif t.startswith("Hành vi 1: "):
                set_para_text(p, t[len("Hành vi 1: "):])
            elif "; [điều khoản vi phạm 2]" in t:
                set_para_text(p, t.replace("; [điều khoản vi phạm 2]", ""))
    elif n >= 3 and not any(re.match(r"^Hành vi 3\b", para_text(p)) for p in paragraphs(doc)):   # mẫu đã có sẵn khối 'Hành vi 3' thì giữ nguyên cấu trúc
        for pat in (r"^Hành vi 2: \[hành vi vi phạm 2\]", r"^Hành vi 2: \[điều khoản vi phạm 2\]", r"^Hành vi 2 \("):
            src = next((p for p in paragraphs(doc) if re.match(pat, para_text(p))), None)
            if src is None:
                continue
            base_t, prev = para_text(src), src._p
            for k in range(3, kmax + 1):
                el = copy.deepcopy(src._p)
                prev.addnext(el)
                prev = el
                set_para_text(Paragraph(el, src._parent), base_t.replace("Hành vi 2", "Hành vi %d" % k).replace(" 2]", " %d]" % k))
        doc._pcache = None
        for p in list(paragraphs(doc)):
            t = para_text(p)
            if "; [điều khoản vi phạm 2]" in t:
                set_para_text(p, t.replace("; [điều khoản vi phạm 2]", "".join("; [điều khoản vi phạm %d]" % k for k in range(2, kmax + 1))))
    elif n >= 4:                                          # mẫu có sẵn 3 khối "Hành vi 1–3" (5 dòng mỗi khối): nhân khối 3 cho hành vi thứ 4 trở đi
        ps = list(paragraphs(doc))
        i3 = next((i for i, p in enumerate(ps) if re.match(r"^Hành vi 3: ", para_text(p))), None)
        if i3 is not None:
            blk = []
            for p in ps[i3:i3 + 8]:
                t = para_text(p)
                if blk and re.match(r"^Hành vi \d", t):
                    break
                if blk and not (t.startswith("- Vi phạm quy định") or t.startswith("- Khung tiền phạt") or t.startswith("- Tình tiết tăng nặng") or t.startswith("- Hình thức xử phạt chính")):
                    break
                blk.append(p)
            if blk:
                prev = blk[-1]._p
                for k in range(4, kmax + 1):
                    for src in blk:
                        el = copy.deepcopy(src._p)
                        prev.addnext(el)
                        prev = el
                        t = para_text(src)
                        t = re.sub(r"Hành vi 3\b", "Hành vi %d" % k, t)
                        t = re.sub(r"(\[[^\]]*?) 3\]", lambda m: m.group(1) + " %d]" % k, t)
                        t = t.replace("[tình tiết tăng nặng]", "[tình tiết tăng nặng %d]" % k)
                        set_para_text(Paragraph(el, src._parent), t)
    doc._pcache = None


_NUM_FAM = re.compile(r"\[(hồ sơ pháp lý|kết quả kiểm tra thực tế|phát hiện vi phạm) (\d+)\]")
NUM_MAX = 60


def numbered_need(values, code):
    """Số dòng thêm cần nhân cho lượt làm việc này (đã điền hoặc người dùng bấm "+ Thêm dòng" – khoá xr_<mục>).
    Mẫu thêm: ("x", hồ sơ, kết quả thực tế, phát hiện vi phạm); ĐK5a: ("d", hồ sơ, thực tế, vi phạm)."""
    vals = values or {}
    if code == "dk5a":
        fam = ("hoso", "thucte", "vipham")
        pat = r"^dk5a_(hoso|thucte|vipham)_(\d+)$"
        pre = "xr_dk5a_"
    elif code.startswith("x_"):
        fam = ("ho_so_phap_ly", "ket_qua_kiem_tra_thuc_te", "phat_hien_vi_pham")
        pat = r"^x_.+_(ho_so_phap_ly|ket_qua_kiem_tra_thuc_te|phat_hien_vi_pham)_(\d+)$"
        pre = "xr_x_"
    else:
        return ()
    m = [0, 0, 0]
    tv = 0                                           # thành viên đoàn kiểm tra (mẫu thêm 01: nhân dòng khi vượt số dòng của mẫu)
    for k, v in vals.items():
        g = re.match(r"^kt_tv(\d)_hoten$", k)
        if g and str(v or "").strip():
            tv = max(tv, int(g.group(1)))
        if k == "xr_kt_tv":
            try:
                tv = max(tv, int(v))
            except (TypeError, ValueError):
                pass
        g = re.match(pat, k)
        if g and str(v or "").strip():
            i = fam.index(g.group(1))
            m[i] = max(m[i], int(g.group(2)))
        elif k.startswith(pre):
            for i, f in enumerate(fam):
                if k.endswith("_" + f) or k.endswith(f):
                    try:
                        m[i] = max(m[i], int(v))
                    except (TypeError, ValueError):
                        pass
    if code == "dk5a":
        return ("d",) + tuple(m) if any(m) else ()
    return ("x",) + tuple(m) + (tv,) if (any(x >= 2 for x in m) or tv >= 3) else ()


_DK5A_ANCHOR = (("dòng hồ sơ pháp lý", "- Giấy chứng nhận đủ điều kiện về an ninh"), ("dòng kết quả kiểm tra", "- Cơ sở hoạt động, kinh doanh dịch vụ"),
                ("dòng phát hiện vi phạm", "[phát hiện vi phạm, tồn tại]"))


def layout_dk5a(d, need):
    """ĐK5a: nhân thêm dòng (hồ sơ pháp lý / kết quả kiểm tra thực tế / phát hiện vi phạm) ngay sau dòng neo, chỉ trong file xuất lần này."""
    import copy
    from engine import paragraphs, para_text
    from docx.text.paragraph import Paragraph
    paras = paragraphs(d)
    for (alias, anchor), n in zip(_DK5A_ANCHOR, need):
        if not n:
            continue
        p0 = next((p for p in paras if anchor in para_text(p)), None)
        if p0 is None:
            continue
        prev = p0
        for k in range(1, min(n, NUM_MAX) + 1):
            el = copy.deepcopy(p0._p)
            prev._p.addnext(el)
            np_ = Paragraph(el, p0._parent)
            set_para_text(np_, "- [%s %d]" % (alias, k))
            prev = np_
    d._pcache = None


def layout_numbered(d, need):
    """Mẫu chỉ có sẵn vài dòng đánh số (VD hồ sơ pháp lý 1–5): nhân thêm dòng cuối cho lượt làm việc này (tới NUM_MAX dòng); file mẫu gốc không đổi.
    need = (hồ sơ pháp lý, kết quả kiểm tra thực tế, phát hiện vi phạm)."""
    import copy
    from engine import paragraphs, para_text
    from docx.text.paragraph import Paragraph
    want = {"hồ sơ pháp lý": need[0], "kết quả kiểm tra thực tế": need[1], "phát hiện vi phạm": need[2]}
    if len(need) > 3 and need[3] >= 3:             # thành viên đoàn: chèn thêm dòng "- Họ tên: [họ tên thành viên N] …" còn thiếu
        rows = {}
        for p in paragraphs(d):
            m = re.match(r"^\s*- Họ tên: \[họ tên thành viên (\d+)\]", para_text(p))
            if m:
                rows.setdefault(int(m.group(1)), p)
        # mẫu bàn giao dành "thành viên 8" cho bên nhận (dòng đứng riêng) → đoàn kiểm tra chỉ thêm tới người 7
        last = 7 if (8 in rows and 3 not in rows) else 8
        for k in range(2, min(need[3], last) + 1):
            if k in rows or k - 1 not in rows:
                continue
            p0 = rows[k - 1]
            el = copy.deepcopy(p0._p)
            p0._p.addnext(el)
            rows[k] = Paragraph(el, p0._parent)
            set_para_text(rows[k], re.sub(r"(thành viên) \d+", lambda m: "%s %d" % (m.group(1), k), para_text(p0)))
    last = {}
    for p in paragraphs(d):
        for m in _NUM_FAM.finditer(para_text(p)):
            n = int(m.group(2))
            if m.group(1) not in last or n > last[m.group(1)][0]:
                last[m.group(1)] = (n, p)
    for fam, (n0, p0) in last.items():
        prev = p0
        for k in range(n0 + 1, min(want.get(fam, 0), NUM_MAX) + 1):
            el = copy.deepcopy(p0._p)
            prev._p.addnext(el)
            np_ = Paragraph(el, p0._parent)
            set_para_text(np_, _NUM_FAM.sub(lambda m: "[%s %d]" % (m.group(1), k), para_text(p0)))
            prev = np_
    d._pcache = None


def _load(path, strip, nb, ng=False, nx=()):
    import engine
    from engine import paragraphs, para_text
    import mau_them
    d = engine.load_doc(path)
    if strip:
        strip_notes(d)
    if mau_them.is_dynamic(path):
        mau_them.prepare(d)
    layout_behaviours(d, nb)
    if nx:
        if nx[0] == "x":
            layout_numbered(d, nx[1:])
        else:
            layout_dk5a(d, nx[1:])
    if ng:      # không hành vi nào được giải trình: bỏ 2 đoạn hướng dẫn thủ tục giải trình
        for p in list(paragraphs(d)):
            if re.match(r"^Trong thời hạn 0[25] ngày làm việc, kể từ ngày lập biên bản này", para_text(p)):
                p._p.getparent().remove(p._p)
        d._pcache = None
    return d


_CN_START = re.compile(r"^<?(?:1\.\s*)?Họ và tên(?:>\(\*+\))?:\s*\[họ tên cá nhân\]")
_CN_REST = re.compile(r"^(?:Ngày, tháng, năm sinh|Nghề nghiệp|Nơi ở hiện tại|Số định danh|ngày cấp)")
_TC_START = re.compile(r"^<?(?:1\.\s*)?Tên của tổ chức(?:>\(\*+\))?:\s*\[tên cơ sở\]")
_TC_REST = re.compile(r"^(?:Địa chỉ trụ sở chính|Mã số doanh nghiệp|Số GCN|Người đại diện theo|Chức danh)")


def prune_subject(doc, loai):
    """Mẫu gốc in cả khối thông tin CÁ NHÂN và khối TỔ CHỨC (để người lập tự xóa khối không dùng).
    Khi đã chọn loại đối tượng: bỏ hẳn khối không dùng (chạy trước khi điền dữ liệu)."""
    from engine import paragraphs, para_text
    if loai not in ("Cá nhân", "Tổ chức"):
        return 0
    start, rest = (_TC_START, _TC_REST) if loai == "Cá nhân" else (_CN_START, _CN_REST)
    ps = list(paragraphs(doc))
    kill, i = [], 0
    while i < len(ps):
        if start.match(para_text(ps[i]).strip()):
            kill.append(ps[i])
            j = i + 1
            while j < len(ps) and rest.match(para_text(ps[j]).strip()):
                kill.append(ps[j])
                j += 1
            i = j
        else:
            i += 1
    n = 0
    for p in kill:
        par = p._p.getparent()
        if par is not None and par.tag.endswith("}tc") and len(par.findall(p._p.tag)) <= 1:
            continue                      # không bỏ đoạn duy nhất của một ô bảng
        par.remove(p._p)
        n += 1
    doc._pcache = None
    return n


def prune_optional(doc, values):
    """Quyết định xử phạt: chỉ giữ mục 'hình thức xử phạt bổ sung' / 'biện pháp khắc phục hậu quả' khi hành vi có áp dụng (chọn 'Không' → bỏ mục)."""
    from engine import paragraphs, para_text, replace_span
    no_bs, no_kp = values.get("co_bo_sung") == "Không", values.get("co_khac_phuc") == "Không"
    if not (no_bs or no_kp):
        return 0
    ps = list(paragraphs(doc))
    txt = [para_text(p).strip() for p in ps]
    idx = lambda pat, a=0: next((i for i in range(a, len(txt)) if re.match(pat, txt[i])), None)
    kill = []
    b = idx(r"b\) Hình thức xử phạt bổ sung")
    c = idx(r"c\) Biện pháp khắc phục hậu quả")
    if b is not None and c is not None:
        # Không áp dụng → vẫn GIỮ tiêu đề mục và ghi rõ "Không có" (giá trị do build() điền); chỉ bỏ các dòng chi tiết đi kèm
        if no_bs:
            kill += range(b + 1, c)
        if no_kp:
            end = idx(r"cho: \(16\)", c)
            end = end if end is not None else idx(r"Điều 2\.", c) - 1
            kill += range(c + 1, end + 1)
    n = 0
    for i in sorted(set(kill), reverse=True):
        par = ps[i]._p.getparent()
        if par is not None and not (par.tag.endswith("}tc") and len(par.findall(ps[i]._p.tag)) <= 1):
            par.remove(ps[i]._p)
            n += 1
    doc._pcache = None
    return n


def prune_blank(doc, code, values, post=False):
    """Bỏ câu/dòng tùy chọn khi không có dữ liệu; chọn nơi lập biên bản. post=True: chạy sau khi đã điền."""
    from engine import paragraphs, para_text, replace_span
    n = 0
    for p in list(paragraphs(doc)):
        t = para_text(p).strip()
        if not post:
            if code in ("tb1", "tb2", "tb3") and not values.get("kt_gcn_so") and "Cơ sở hoạt động theo Giấy chứng nhận đủ điều kiện về an ninh, trật tự số" in t:
                nt = re.sub(r"\s*Cơ sở hoạt động theo Giấy chứng nhận đủ điều kiện về an ninh, trật tự số[^\n]*?cấp ngày[^.\n]*\.", "", t)
                if nt != t:
                    set_para_text(p, nt.rstrip())
                    n += 1
            elif code == "qd2" and not values.get("gttt_so") and re.match(r"^Căn cứ Biên bản phiên giải trình trực tiếp số:", t):
                p._p.getparent().remove(p._p)
                n += 1
            elif code == "vphc" and "<trụ sở cơ quan của người có thẩm quyền lập biên bản/địa điểm khác:>(*)" in t:
                pick = "địa điểm khác" if values.get("vphc_noi_lap") == "địa điểm khác" else "trụ sở cơ quan của người có thẩm quyền lập biên bản"
                m = re.search(r"<trụ sở cơ quan của người có thẩm quyền lập biên bản/địa điểm khác:>\(\*\)", t)
                if m and replace_span(p, m.start(), m.end(), pick):
                    n += 1
        elif code.startswith("x_bao_cao"):
            if re.match(r"^\d\. Kết quả làm việc với đối tượng liên quan:\s*$", t):
                p._p.getparent().remove(p._p)
                n += 1
    if post and code.startswith("x_bao_cao"):          # đánh số lại các mục còn lại (mục 1 là danh sách tự đánh số của mẫu)
        k = 1
        for p in list(paragraphs(doc)):
            t = para_text(p)
            m = re.match(r"^(\d)\. (Kết quả làm việc với đối tượng liên quan:|Kết quả xác minh vi phạm)", t)
            if m:
                k += 1
                if int(m.group(1)) != k:
                    set_para_text(p, "%d. %s" % (k, t[3:]))
    doc._pcache = None
    return n


def prune_members(doc, values):
    """Biên bản kiểm tra ĐK5a: mẫu có sẵn 4 dòng thành viên đoàn; người 3, 4 để trống thì bỏ dòng (người 1, 2 luôn giữ).
    Dòng 'Các giấy tờ khác' và dòng ghi chú sau hồ sơ pháp lý cũng chỉ giữ khi có nội dung."""
    from engine import paragraphs, para_text
    n = 0
    for p in list(paragraphs(doc)):
        t = para_text(p)
        m = re.match(r"^- Họ tên: \[họ tên thành viên ([3-8])\]", t)
        kill = bool(m and not values.get("kt_tv%s_hoten" % m.group(1)) and int(m.group(1)) > int(values.get("xr_kt_tv") or 0))
        kill = kill or (t.startswith("- Các giấy tờ khác: [") and not values.get("kt_giay_to_khac"))
        kill = kill or (t.strip() == "[ghi chú hồ sơ pháp lý]" and (not values.get("kt_ghi_chu_hoso") or values.get("kt_hide_kt_ghi_chu_hoso")))
        kill = kill or (t.startswith("- Các giấy tờ khác: [") and values.get("kt_hide_kt_giay_to_khac"))
        kill = kill or (t.startswith("- [nội dung kiểm tra bổ sung]") and values.get("kt_hide_kt_noidung_them"))
        kill = kill or (t.startswith("- [nội dung kiểm tra khác]") and values.get("kt_hide_kt_noidung_khac"))
        kill = kill or (t.startswith("Căn cứ [căn cứ khác]") and values.get("kt_hide_kt_can_cu"))
        if kill:
            p._p.getparent().remove(p._p)
            n += 1
    doc._pcache = None
    return n


def split_breaks(doc, skip=()):
    """Ô nhập nhiều dòng (bấm Enter) → tách thành các đoạn riêng, mỗi đoạn giữ nguyên định dạng (thụt đầu dòng, căn đều)."""
    import copy
    from engine import paragraphs
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    n = 0
    for p in list(paragraphs(doc)):
        el = p._p
        if el in skip:                      # đoạn mẫu vốn đã có ngắt dòng (quốc hiệu, tiêu ngữ...): giữ nguyên
            continue
        for r in [k for k in el if k.tag == W + "r" and k.find(W + "br") is not None and len([c for c in k if c.tag != W + "rPr"]) > 1]:
            parts, cur = [], []
            for c in r:
                if c.tag == W + "rPr":
                    continue
                if c.tag == W + "br":
                    parts += [cur, [c]]
                    cur = []
                else:
                    cur.append(c)
            parts.append(cur)
            at = r
            for grp in parts:
                if not grp:
                    continue
                nr = copy.deepcopy(r)
                for c in list(nr):
                    if c.tag != W + "rPr":
                        nr.remove(c)
                for c in grp:
                    nr.append(c)
                at.addnext(nr)
                at = nr
            el.remove(r)
        kids = list(el)
        if not any(k.tag == W + "r" and k.find(W + "br") is not None and k.find(W + "br").get(W + "type") in (None, "textWrapping") for k in kids):
            continue
        segs, cur = [[]], 0
        for k in kids:
            if k.tag == W + "pPr":
                continue
            br = k.find(W + "br") if k.tag == W + "r" else None
            if br is not None and br.get(W + "type") in (None, "textWrapping"):
                segs.append([])
                continue
            segs[-1].append(k)
        segs = [sg for sg in segs if sg and "".join(x.itertext() for x in sg if True).strip()] if False else segs
        keep = [sg for sg in segs if "".join("".join(x.itertext()) for x in sg).strip()]
        if len(keep) < 2:
            continue
        pprs = el.find(W + "pPr")
        for k in kids:
            if k.tag != W + "pPr":
                el.remove(k)
        prev = el
        for i, sg in enumerate(keep):
            tgt = el
            if i:
                tgt = copy.deepcopy(el)
                for k in list(tgt):
                    if k.tag != W + "pPr":
                        tgt.remove(k)
                prev.addnext(tgt)
                prev = tgt
            for k in sg:
                tgt.append(k)
        n += len(keep) - 1
    doc._pcache = None
    return n


_BASE = {}


def build(code, raw, tdir, edits=None, strip=True, sdt=False, split=False):
    """Trả về (doc_đã_điền, doc_mẫu_gốc, thông_tin) hoặc (None, None, lỗi)."""
    import engine
    engine.reset_cache()
    import mau_them
    raw = mau_them.backfill(raw)
    if code.startswith("x_"):
        raw = mau_them.derive(raw, code)
    values, bad = normalize(raw)
    t = scan_templates(tdir).get(code)
    if not t or t["status"] != "ok":
        return None, None, ("Chưa có file .docx của mẫu này (hãy lưu bản .doc thành .docx)" if t and t["status"] == "doc"
                            else "Không tìm thấy file mẫu")
    if code == "qd2":                                  # chọn "Không" → ghi rõ "Không có" thay vì bỏ trống/bỏ mục
        if values.get("co_bo_sung") == "Không":
            values["phat_bo_sung"] = "Không có"
        if values.get("co_khac_phuc") == "Không":
            values["khac_phuc"] = "Không có"
    nb = int(values.get("n_beh") or 0)
    ng = bool(values.get("gt_none"))
    nx = numbered_need(raw, code)
    values["xr_kt_tv"] = str(raw.get("xr_kt_tv") or "")                  # dòng thêm chỉ áp dụng cho file xuất lần này, không sửa file mẫu gốc
    doc = _load(t["path"], strip, nb, ng, nx)
    opt = (code == "qd2", values.get("co_bo_sung"), values.get("co_khac_phuc"),
           tuple(bool(values.get(k)) for k in ["kt_tv%d_hoten" % i for i in range(3, 9)] + [values.get("xr_kt_tv"), "kt_giay_to_khac", "kt_ghi_chu_hoso", "kt_hide_kt_noidung_them", "kt_hide_kt_noidung_khac", "kt_hide_kt_giay_to_khac", "kt_hide_kt_ghi_chu_hoso", "kt_hide_kt_can_cu"]) if code == "dk5a" else None)
    key = (t["path"], os.path.getmtime(t["path"]), bool(strip), nb, ng, values.get("loai_vp"), opt, bool(values.get("hkd")), nx)      # bản gốc chỉ đọc: nạp một lần, dùng lại
    base = _BASE.get(key)
    if base is None:
        base = _load(t["path"], strip, nb, ng, nx)
        if values.get("hkd"):
            import mau_them
            mau_them.hkd_swap(base)
        prune_subject(base, values.get("loai_vp"))        # giữ bản gốc cùng cấu trúc đoạn với bản đang điền (để so sánh khi xem trước)
        if code == "qd2":
            prune_optional(base, values)
        prune_blank(base, code, values)
        if code == "dk5a":
            prune_members(base, values)
        _BASE.clear() if len(_BASE) > 20 else None
        _BASE[key] = base
    filled = 0
    doc._sdt = bool(sdt)                              # chế độ "mở bằng Word": bọc chỗ điền thành ô nhập có thẻ để đồng bộ ngược
    if values.get("hkd") and code.startswith("x_"):
        import mau_them
        mau_them.hkd_swap(doc)                        # hộ kinh doanh: đổi chữ "doanh nghiệp" theo mẫu hộ kinh doanh
    prune_subject(doc, values.get("loai_vp"))        # bỏ khối cá nhân/tổ chức không dùng (chỉ trên bản đang điền, bản gốc `base` giữ nguyên)
    if code == "qd2":
        prune_optional(doc, values)
    prune_blank(doc, code, values)
    if code == "dk5a":
        prune_members(doc, values)
    from engine import paragraphs as _ps, para_text as _pt
    had_br = {p._p for p in _ps(doc) if "\n" in _pt(p)}
    for rule in mapping.RULES:
        if code in rule["forms"] and apply_rule(doc, rule, values) == "ok":
            filled += 1
    prune_blank(doc, code, values, post=True)
    if values.get("hkd") and not code.startswith("x_"):
        import mau_them
        mau_them.hkd_swap(doc)                        # mẫu có sẵn: đổi nhãn sau khi đã điền (để quy tắc điền vẫn nhận ra nhãn gốc)
    if values.get("loai_vp") in ("Cá nhân", "Tổ chức"):
        choose_placeholders(doc, values["loai_vp"])
    from engine import paragraphs, para_text
    ids = {p._p: i for i, p in enumerate(paragraphs(doc))}          # mã đoạn cố định: sửa chữ vẫn đúng chỗ sau khi thêm/bớt
    ops = [e for e in (edits or []) if e.get("op") and e["op"] != "fmt"]
    if ops:
        apply_struct(doc, ops, ids)
        doc._pcache = None
    gen = {ids[p._p]: para_text(p) for p in paragraphs(doc) if p._p in ids}
    applied = apply_edits(doc, edits, ids) + len(ops)
    fmts = [e for e in (edits or []) if e.get("op") == "fmt"]
    if fmts:
        apply_fmt(doc, fmts, ids)
        applied += len(fmts)
    doc._ids = ids
    if split and not sdt:
        split_breaks(doc, had_br)
    info = dict(file=t["file"], filled=filled, edits=applied, gen=gen)
    if sdt:
        from engine import finalize_sdt
        info["sdt"] = finalize_sdt(doc, {f[0]: f[2] for f in mapping.FIELDS})
    return doc, base, info


def preview(raw, codes, tdir, edits=None, strip=True):
    from render import render_doc
    import json
    res = {}
    global _USED
    if _USED is None:
        _USED = field_forms()
    import mau_them
    filled_raw = mau_them.backfill(raw)
    for code in codes:
        # bộ nhớ đệm: chỉ dựng lại khi dữ liệu mà biểu mẫu này thực sự dùng thay đổi
        src = filled_raw
        if code.startswith("x_"):                 # mẫu thêm: tính cả giá trị tự lấy từ ô khác, để bản xem trước không bị cũ
            src = mau_them.derive(filled_raw, code)
        rel = {k: v for k, v in src.items() if (code in _USED.get(k, ()) or k == "loai_vp" or k.startswith("xr_") or (code.startswith("x_") and k.startswith(code + "_"))) and str(v or "").strip()}
        t = scan_templates(tdir).get(code)
        mt = os.path.getmtime(t["path"]) if t and t.get("path") else 0
        key = (code, json.dumps(rel, sort_keys=True, ensure_ascii=False),
               json.dumps((edits or {}).get(code) or [], sort_keys=True, ensure_ascii=False), bool(strip), mt)
        hit = _PV.get(key)
        if hit is not None:
            res[code] = hit
            continue
        doc, base, info = build(code, raw, tdir, (edits or {}).get(code), strip)
        if doc is None:
            res[code] = dict(error=info)
            continue
        h, todo, fill = render_doc(doc, base, gen=info["gen"])
        res[code] = dict(html=h, todo=todo, fill=fill, file=info["file"], edits=info["edits"])
        if len(_PV) > 60:
            _PV.clear()
        _PV[key] = res[code]
    return res


_PV, _USED = {}, None


_NAME_KEYS = {"vphc": ("vphc_so", "vphc_ngay"), "xm": ("xm_so", "xm_ngay"), "lv": ("lv_so", "lv_ngay"), "qd2": ("qd_so", "qd_ngay")}


def short_name(stem):
    """Tên mẫu gọn: bỏ số thứ tự đầu tên và mã trong ngoặc cuối tên, VD "2 Biên bản vi phạm hành chính (BB01)" -> "Biên bản vi phạm hành chính"."""
    s = re.sub(r"^\s*\d+[\s.\-_)]*", "", stem or "")
    s = re.sub(r"\s*\([^()]{1,12}\)\s*$", "", s)
    return s.strip() or stem


def _file_date(code, raw):
    """Ngày dùng đặt tên tệp: ngày kiểm tra/lập của chính biểu mẫu đó, không có thì lấy ngày kiểm tra chung."""
    get = lambda k: str(raw.get(k) or "").strip()
    if code in _NAME_KEYS:
        d = get(_NAME_KEYS[code][1])
        if d:
            return d
    if code.startswith("x_"):
        for key, _g, label, typ, _n in mapping.FIELDS:
            if key.startswith(code + "_") and typ == "date" and label.lower().startswith("ngày") and get(key):
                return get(key)
    for k in ("kt_ngay", "vphc_ngay", "xm_ngay", "lv_ngay", "qd_ngay"):
        if get(k):
            return get(k)
    return ""


def case_folder(raw, codes):
    """Tên thư mục hồ sơ: "Hồ sơ XPHC - tên tổ chức/cá nhân/hộ kinh doanh - ngày kiểm tra". Rỗng nếu chưa có tên."""
    org = raw.get("loai_vp") in ("Tổ chức", "Hộ kinh doanh")
    ten = str((raw.get("tc_ten") or raw.get("cn_hoten")) if org else (raw.get("cn_hoten") or raw.get("tc_ten")) or "").strip()
    ten = re.sub(r"\s+", " ", ten)
    if not ten:
        return ""
    if len(ten) > 50:
        ten = ten[:50].rsplit(" ", 1)[0]
    ngay = ""
    for c in sorted(codes, key=lambda x: not x.startswith("x_")):
        ngay = _file_date(c, raw)
        if ngay:
            break
    s = "Hồ sơ XPHC - " + ten + (" - " + ngay.replace("/", "-") if ngay else "")
    return re.sub(r'[\\/:*?"<>|]+', " ", s).strip(" .")[:110]


def custom_filename(pattern, code, stem, raw):
    """Đặt tên tệp theo mẫu của đơn vị. Thẻ: {mau} tên mẫu (đã rút gọn), {ten} tên công ty/đối tượng, {so} số văn bản, {ngay} ngày kiểm tra/lập (dd-mm-yyyy)."""
    org = raw.get("loai_vp") in ("Tổ chức", "Hộ kinh doanh")
    ten = str((raw.get("tc_ten") or raw.get("cn_hoten")) if org else (raw.get("cn_hoten") or raw.get("tc_ten")) or "").strip()
    ten = re.sub(r"\s+", " ", ten)
    if len(ten) > 45:
        ten = ten[:45].rsplit(" ", 1)[0]
    k_so, k_ngay = _NAME_KEYS.get(code, ("", ""))
    so = str(raw.get(k_so) or "").strip().replace("/", "-")
    ngay = _file_date(code, raw).replace("/", "-")
    s = pattern.replace("{mau}", short_name(stem)).replace("{ten}", ten).replace("{so}", so).replace("{ngay}", ngay)
    s = re.sub(r'[\\/:*?"<>|]+', " ", s)
    s = re.sub(r"\(\s*\)|\[\s*\]", "", s)                       # thẻ rỗng trong ngoặc
    s = re.sub(r"(\s*[-–_,]\s*){2,}", " - ", s)                 # dấu nối thừa do thẻ rỗng
    s = re.sub(r"^[\s\-–_,.]+|[\s\-–_,.]+$", "", s)
    s = re.sub(r"\s{2,}", " ", s)
    return (s[:120] or stem) + ".docx"


def generate(raw, codes, tdir, outdir, edits=None, strip=True, sdt=False, naming=None, hide_heads=False):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    report = []
    _PV.clear()      # không giữ lại nội dung xem trước trong bộ nhớ sau khi xuất
    for code in codes:
        item = dict(code=code, name=FORM_LABELS[code][0])
        doc, _b, info = build(code, raw, tdir, (edits or {}).get(code), strip, sdt, True)
        if doc is None:
            item.update(ok=False, error=info)
        else:
            if not sdt:
                if code.startswith("x_"):
                    import mau_them
                    mau_them.hide_blank(doc, hide_heads)       # mẫu thêm: chỗ chưa điền không hiện
                else:
                    blank_to_dots(doc)
            fname = info["file"]
            if naming and not sdt:
                fname = custom_filename(naming, code, Path(fname).stem, raw)
            if code in FORM_ORDER:                       # đánh số theo thứ tự biểu mẫu để thư mục hồ sơ xếp đúng thứ tự
                fname = "%02d %s" % (FORM_ORDER.index(code) + 1, re.sub(r"^\s*\d+[\s.\-_)]*", "", fname))
            out = outdir / fname
            try:
                doc.save(str(out))
                item.update(ok=True, file=fname, path=str(out), filled=info["filled"], edits=info["edits"])
                if sdt:
                    item["sdt"] = info.get("sdt", {})
            except PermissionError:
                item.update(ok=False, error="File đang mở trong Word - hãy đóng rồi xuất lại")
        report.append(item)
    return report


def word_changes(path, init):
    """So file Word đã lưu với lúc mở: trả về {khoá thông tin: giá trị mới} cho các ô nhập mà người dùng đã sửa."""
    from engine import read_sdt
    cur = read_sdt(path)
    ch = {}
    for tag, i in init.items():
        c = cur.get(tag)
        if c is None:
            continue
        new = "" if c["ph"] else c["text"].strip()
        old = "" if i["ph"] else i["text"].strip()
        if new != old and i["key"] not in ch:
            ch[i["key"]] = new
    return ch


_BLANK = re.compile(r"\[[^\[\]\n]{0,80}\]")


def blank_to_dots(doc):
    """Khi xuất file: chỗ chưa điền còn dạng [.....] / [nội dung gợi ý] → chuyển thành dấu chấm ........ để viết tay."""
    from engine import paragraphs, para_text, replace_span
    from docx.shared import Pt
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    sec = doc.sections[0]
    page_w = (sec.page_width - sec.left_margin - sec.right_margin) / 12700.0          # pt

    def line_width(p):
        tc = p._p.getparent()
        if tc is not None and tc.tag == W + "tc":                       # đoạn trong ô bảng: lấy bề rộng của ô
            w = tc.find(W + "tcPr/" + W + "tcW")
            try:
                if w is not None and w.get(W + "type") in (None, "dxa") and int(w.get(W + "w")) > 0:
                    return int(w.get(W + "w")) / 20.0 - 11
            except ValueError:
                pass
            return None
        return page_w

    n = 0
    for p in paragraphs(doc):
        for _ in range(60):
            t = para_text(p)
            m = _BLANK.search(t)
            if not m:
                break
            tail = t[m.end():]
            lw = line_width(p)
            # chỗ trống ở cuối dòng → kéo dấu chấm đến hết dòng (tab có đường dẫn chấm, canh lề phải)
            if lw and re.fullmatch(r"\s*[.;,]*\s*", tail) and "\t" not in t[:m.start()] and not t[:m.start()].endswith("\t"):
                try:
                    pf = p.paragraph_format
                    ri = pf.right_indent.pt if pf.right_indent else 0
                    pos = lw - ri - 2
                    if pos > 60:
                        pf.tab_stops.clear_all()
                        pf.tab_stops.add_tab_stop(Pt(pos), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
                        replace_span(p, m.start(), m.end(), "\t")
                        n += 1
                        continue
                except Exception:
                    pass
            inner = m.group(0)[1:-1]
            k = len(inner.strip()) if re.fullmatch(r"[\s.…·_\-]*", inner) else len(inner)
            replace_span(p, m.start(), m.end(), "." * max(12, min(k * 2 if k else 12, 50)))
            n += 1
    return n


def find_edge():
    import os
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if os.path.exists(p):
            return p
    return None
