# -*- coding: utf-8 -*-
"""Dựng thư viện hành vi vi phạm từ các văn bản nguồn trong data/luat/nguon/ → data/luat/<số>.json
   python build_luat.py            (dựng tất cả nguồn, trừ 282/2025 đã dựng riêng)
   python build_luat.py 87-2026-NĐ-CP
Nguồn: văn bản đầy đủ từ Lawgical (get_document). Nghị định sửa đổi được áp dụng bằng patches.py. Chỉ giữ hành vi thuộc thẩm quyền
xử phạt của Công an nhân dân (luat.SCOPE)."""
import re, sys, json
from datetime import date
from pathlib import Path
import luat, patchlib, patches

HERE = Path(__file__).resolve().parent
NGUON = HERE / "data" / "luat" / "nguon"
SKIP = {"282-2025-NĐ-CP"}          # đã dựng và vá sửa đổi (NĐ 347/2026) từ trước


def fmt(n):
    return f"{n:,}".replace(",", ".")


def num(s):
    return int(s.replace(".", ""))


def _muc6(text):                     # NĐ 330/2026 Điều 7: Mục 6 (bảo vệ dữ liệu cá nhân) - mức phạt áp dụng với tổ chức
    lo, hi = section_range(text, "6")
    return lambda e: lo <= e["dieu"] <= hi


def _nd174(text):                    # NĐ 174/2026 Điều 5 khoản 3: Chương II–VI áp dụng với tổ chức, trừ Điều 101
    rg = luat._chapter_ranges(text)
    lo, hi = rg["II"][0], rg["VI"][1]
    return lambda e: lo <= e["dieu"] <= hi and e["dieu"] != 101


def _nd341(text):                    # NĐ 341/2025 Điều 5 khoản 2: mức phạt Chương II là của cá nhân, trừ các khoản dưới đây (của tổ chức)
    whole = {45, 46, 48}
    khoan = {13: {"2"}, 16: {"2"}, 20: {"2"}, 22: {"2"}, 26: {"2"}, 27: {"2"}, 32: {"2"}, 35: {"2"}, 37: {"2", "3", "4"}, 41: {"1", "2", "3", "4", "5", "7"}}
    return lambda e: (e["dieu"] in whole or str(e["khoan"]) in khoan.get(e["dieu"], ())
                      or (e["dieu"] == 47 and str(e["khoan"]) == "5" and e.get("diem") == "d"))


# Hành vi mà Công an nhân dân chỉ có thẩm quyền ở MỘT PHẦN của khoản (theo văn bản quy định phạm vi thẩm quyền)
LUU_Y_TQ = {"341/2025/NĐ-CP": {
    (39, "3"): "Công an chỉ có thẩm quyền với hành vi phân phối, chào bán, bán, cho thuê, tàng trữ nhằm mục đích thương mại, giới thiệu hoặc cung cấp dịch vụ (khoản 4 Điều 51 NĐ 341/2025).",
    (39, "5"): "Công an chỉ có thẩm quyền với hành vi sản xuất, lắp ráp, biến đổi, phân phối, chào bán, bán hoặc cho thuê (khoản 4 Điều 51 NĐ 341/2025).",
    (40, "2"): "Công an chỉ có thẩm quyền với hành vi phân phối (khoản 4 Điều 51 NĐ 341/2025).",
}}


def _nd87(text):                     # NĐ 87/2026 Điều 6 khoản 2: các khoản, Điều có mức phạt quy định cho tổ chức
    khoan = {15: {"2", "5", "6", "7"}, 16: {"4", "5", "6", "7"}, 33: {"1", "2", "3", "4"}, 34: {"1", "2", "3", "4"}, 35: {"1", "2", "3", "4"}}
    diem = {(33, "5"): "b", (34, "5"): "b", (35, "5"): "a"}
    return lambda e: (e["dieu"] in (57, 58, 59) or str(e["khoan"]) in khoan.get(e["dieu"], ())
                      or diem.get((e["dieu"], str(e["khoan"]))) == (e.get("diem") or "-"))


def _nd283(text):                    # NĐ 283/2026 Điều 7 khoản 1: các khoản, Điều có mức phạt quy định cho tổ chức
    khoan = {10: {"3"}, 19: {"3", "4", "5", "6"}, 36: {"2", "4"}, 37: {"1"}, 38: {"1", "5", "6", "7", "8"}, 42: {"3"}, 48: {"6", "11"},
             50: set("12345678"), 52: set("123456"), 53: {"4"}}
    return lambda e: e["dieu"] in (8, 9, 49) or str(e["khoan"]) in khoan.get(e["dieu"], ())


ORG_BASE = {"330/2026/NĐ-CP": _muc6, "174/2026/NĐ-CP": _nd174, "341/2025/NĐ-CP": _nd341,
            "87/2026/NĐ-CP": _nd87, "283/2026/NĐ-CP": _nd283}


def section_range(text, muc):
    """(Điều đầu, Điều cuối) của 'Mục <muc>'."""
    lo = hi = None
    on = False
    for l in text.split("\n"):
        l = l.strip().strip("*").strip()
        head = len(l) < 120 and "quy định" not in l and "Chương" not in l[4:]       # chỉ lấy dòng tiêu đề, không lấy câu văn
        if head and re.match(r"^Mục\s+%s\b" % re.escape(muc), l):
            on = True
            continue
        if on and len(l) < 120 and re.match(r"^(?:Mục|Chương)\s+[\dIVX]+\b", l):
            break
        md = re.match(r"^Điều\s+(\d+)\.", l)
        if on and md:
            n = int(md.group(1))
            lo = n if lo is None else lo
            hi = n
    return lo or 0, hi or -1


def double_fines(entries):
    """'Phạt tiền gấp hai lần mức tiền phạt đối với các hành vi quy định tại khoản … Điều này khi để xảy ra cháy…'."""
    for e in entries:
        if e["fine"] or e["canh_cao"]:
            continue
        m = re.search(r"(?:gấp|bằng)\s+(?:hai|02|2)\s+l[ầà]n\s+mức\s+(?:tiền\s+)?phạt(?:\s+tiền)?(?:\s+đối\s+với\s+(?:các\s+)?hành\s+vi)?\s+quy\s+định\s+tại\s+(.*?)\s+Điều\s+này", e["kcap"])
        if not m:
            continue
        refs = set(re.findall(r"\d+", re.sub(r"điểm\s+[a-zđ](?:\s*(?:,|và)\s*(?:điểm\s+)?[a-zđ])*\s+khoản\s+(\d+)", r"\1", m.group(1))))
        src = [x for x in entries if x["dieu"] == e["dieu"] and str(x["khoan"]) in refs and x["fine"]]
        if src:
            e["fine"] = dict(min=fmt(2 * min(num(x["fine"]["min"]) for x in src)), max=fmt(2 * max(num(x["fine"]["max"]) for x in src)))
            e["fine_note"] = "Gấp 02 lần mức tiền phạt quy định tại " + m.group(1) + f" Điều {e['dieu']}"


def tao(name, fn=None):
    """Văn bản nguồn + bản vá → dữ liệu hành vi (chưa ghi file)."""
    text = (NGUON / f"{name}.txt").read_text(encoding="utf-8")
    so = luat.meta_of(text)["so"]
    touched = {}
    fn = fn or patches.PATCHES.get(so)
    if fn:
        doc = patchlib.Doc(text)
        fn(doc)
        text, touched = doc.text(), doc.touched
    data = luat.apply_scope(luat.parse(text), text)
    chuan(data["entries"], so, touched)
    org = ORG_BASE.get(so)             # phần có mức phạt quy định cho TỔ CHỨC (cá nhân = 1/2)
    if org:
        pred = org(text)
        for e in data["entries"]:
            if pred(e):
                e["fine_org"] = True
    return so, data, touched


def chuan(es, so, touched):
    """Gắn trích dẫn văn bản sửa đổi, tính khung 'gấp hai lần', ghi chú thẩm quyền, quyền giải trình."""
    for e in es:
        cite = touched.get((e["dieu"], str(e["khoan"]), e.get("diem") or None)) or touched.get((e["dieu"], str(e["khoan"]), None))
        if cite:
            e["quy_dinh"] += ", được sửa đổi, bổ sung bởi " + cite
        e["hanh_vi"] = re.sub(r"\bĐiều này\b", f"Điều {e['dieu']}", e["hanh_vi"])
        e["hanh_vi"] = re.sub(r"\bkhoản này\b", f"khoản {e['khoan']} Điều {e['dieu']}", e["hanh_vi"])
    double_fines(es)
    for e in es:
        note = LUU_Y_TQ.get(so, {}).get((e["dieu"], str(e["khoan"])))
        if note:
            e["luu_y_tq"] = note
        if not e["fine"] and not e["canh_cao"]:
            e["fine_note"] = e.get("fine_note") or e["kcap"][:220]
            mx = re.search(r"tối đa không quá\s+([\d.]+)\s*đồng", e["kcap"])       # phạt theo tỷ lệ % nhưng có mức trần
            if (mx and num(mx.group(1)) >= 15_000_000) or re.search(r"doanh thu|lần khoản thu", e["kcap"]):
                e["gt_force"] = True      # mức phạt có thể từ 15 triệu đồng trở lên → có quyền giải trình (Điều 61 Luật XLVPHC)


def build(name):
    so, data, touched = tao(name)
    es = data["entries"]
    if so in patches.SUA_DOI:
        data["van_ban"]["sua_doi"] = patches.SUA_DOI[so]
    data["van_ban"]["cap_nhat"] = date.today().strftime("%d/%m/%Y")
    if so in patches.LINH_VUC:
        data["van_ban"]["linh_vuc"] = patches.LINH_VUC[so]
    out = luat.DIR / (so.replace("/", "-") + ".json")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{so}: {len(es)} hành vi | hiệu lực: {data['van_ban']['hieu_luc']} | sửa đổi: {len(touched)} vị trí → {out.name}")


if __name__ == "__main__":
    names = sys.argv[1:] or [p.stem for p in sorted(NGUON.glob("*.txt")) if p.stem not in SKIP]
    for n in names:
        build(n)
