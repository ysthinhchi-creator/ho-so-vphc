# -*- coding: utf-8 -*-
"""Dựng LUẬT CŨ còn cần dùng trong thời hiệu xử phạt → data/luat/cu/*.json
   python -X utf8 build_luat_cu.py
Vi phạm đã kết thúc trước ngày nghị định mới có hiệu lực thì áp dụng nghị định cũ (điều khoản chuyển tiếp của từng nghị định mới).
Nguồn: data/luat/nguon/cu/*.txt (văn bản hợp nhất hoặc bản gốc, ghi ở dòng 'Nguồn'); bản trước khi sửa của NĐ 106, 282 dựng từ data/luat/nguon/.
Luật cũ là dữ liệu cố định: tác vụ cập nhật luật hằng ngày KHÔNG sửa, KHÔNG xóa thư mục này."""
import re, json, copy
from datetime import date
import luat, patches
import build_luat as bl

NGUON = luat.DIR / "nguon" / "cu"
OUT = luat.DIR / "cu"
_l = r"(?:\s*(?:,|và)\s*(?:%s\s+)?%s)*"
TOK = re.compile(r"điểm\s+([a-zđ](?![\wà-ỹ])" + _l % ("điểm", r"[a-zđ](?![\wà-ỹ])") + r")\s+khoản\s+(\d+[a-z]?)"
                 r"|khoản\s+(\d+[a-z]?" + _l % ("khoản", r"\d+[a-z]?(?![\d.])") + r")"
                 r"|[Đđ]iều\s+(\d+[a-z]?" + _l % ("Điều", r"\d+[a-z]?") + r")")


def quy_tac(s):
    """'các điểm a, b và e khoản 2, khoản 5 Điều 58; các Điều 62 và 63' → [(điều, khoản|None, {điểm}|None)]"""
    r, cho = [], []
    for m in TOK.finditer(s):
        if m.group(1):
            cho.append((m.group(2), set(re.findall(r"(?<![\wà-ỹ])[a-zđ](?![\wà-ỹ])", m.group(1)))))
        elif m.group(3):
            cho += [(n, None) for n in re.findall(r"\d+[a-z]?", m.group(3))]
        else:
            so = re.findall(r"\d+[a-z]?", m.group(4))
            r += [(so[0], k, d) for k, d in cho] or [(so[0], None, None)]
            r += [(n, None, None) for n in so[1:]]
            cho = []
    return r


def trong(r, e):
    return any(str(e["dieu"]) == d and (k is None or (str(e["khoan"]) == k and (ds is None or e.get("diem") in ds))) for d, k, ds in r)


so_d = lambda e: int(re.match(r"\d+", str(e["dieu"])).group(0))


def dieu(text, n):
    return re.search(r"(?ms)^Điều %s\. .*?(?=^Điều \d+[a-z]?\. |\Z)" % n, text).group(0)


def doan(s, dau, cuoi):
    i = s.index(dau)
    return s[i:s.index(cuoi, i + len(dau))]


def khoan_to_chuc(bang, ca=(), diem=()):
    return lambda e: str(e["dieu"]) in ca or str(e["khoan"]) in bang.get(str(e["dieu"]), "").split() or (str(e["dieu"]), str(e["khoan"]), e.get("diem") or "") in diem


# ------------------------------------------------------------------ từng nghị định
def nd38(t, es):
    rg = luat._chapter_ranges("\n---\n" + t)
    bo = quy_tac(doan(dieu(t, 71), "trừ những hành vi", "Nghị định này."))            # khoản 2 Điều 71
    es = [e for e in es if rg["II"][0] <= so_d(e) <= rg["III"][1] and not trong(bo, e)]
    k10 = {"10": "2 5 6 7", "10a": "4 5 6 7", "14": "3 5 6", "21": "1 2 3 4", "23": "1 2 3 4", "24": "1"}      # khoản 2 Điều 5
    org = khoan_to_chuc(k10, ("30", "38", "39", "40"), {("14", "2", "a"), ("21", "5", "b"), ("23", "5", "b")} | {("14", "7", x) for x in "abcd"})
    return es, org, None


def nd117(t, es):
    r = quy_tac(doan(dieu(t, 112), "4. Người có thẩm quyền xử phạt của cơ quan Công an", "Nghị định này.").split("quy định tại", 2)[-1])
    r.append(("26a", None, None))                                                       # khoản 2 Điều 2 NĐ 371/2025: thêm '26a' vào khoản 4 Điều 112
    for e in es:
        if str(e["dieu"]) == "26a":
            e["tu"] = "2025-12-31"
    return [e for e in es if trong(r, e)], None, None


def nd12(t, es):
    d53 = dieu(t, 53)
    tp = quy_tac(doan(d53, "2. Trưởng Công an cấp huyện", "3. Giám đốc"))
    gd = quy_tac(doan(d53, "a) Phạt tiền đến 37.500.000", "b) Áp dụng"))
    cuc = quy_tac(doan(d53, "a) Phạt tiền đến 75.000.000", "c) Áp dụng")) + quy_tac(d53[d53.index("5. Cục trưởng"):].split("và áp dụng")[0])
    iv = luat._chapter_ranges("\n---\n" + t)["IV"][0]
    ra = []
    for e in es:
        c = 1 if trong(tp, e) else 2 if trong(gd, e) else 3 if trong(cuc, e) else 0
        if not c:
            continue
        e["tq"] = c
        if so_d(e) in (25, 26):
            e["luu_y_tq"] = "Công an chỉ có thẩm quyền với hành vi giả mạo văn bản, tài liệu, giấy chứng nhận, chứng chỉ (khoản 4 Điều 53 NĐ 12/2022)."
        if so_d(e) == 42 and str(e["khoan"]) == "9" and e.get("diem") == "d":
            e["luu_y_tq"] = "Công an chỉ có thẩm quyền với hành vi xúc phạm danh dự, nhân phẩm của người lao động (khoản 4 Điều 53 NĐ 12/2022)."
        if so_d(e) >= iv:
            e["th"] = 2
        ra.append(e)
    k = {"7": "1 2 3 5", "13": "3 4 6", "25": "2", "26": "1", "27": "1 5 6 7", "39": "8", "41": "5", "42": "1 2 3 4 5 6 7 8 9 10 11 12",
         "43": "1 2 3 4 5 6 7 8", "45": "1 2 3 4 5 6", "46": "3"}                                                       # khoản 1 Điều 6
    return ra, khoan_to_chuc(k), "Điều 53 NĐ 12/2022"


def nd15(t, es):
    rg = luat._chapter_ranges("\n---\n" + t)
    es = [e for e in es if rg["II"][0] <= so_d(e) <= rg["VII"][1]]
    d120 = dieu(t, 120)
    ca = doan(d120, "2. Công an nhân dân", "\n3. ")
    tp = quy_tac(doan(ca, "\nd) Trưởng Công an cấp huyện", "\nđ) ").split("có quyền xử phạt", 1)[1])
    gd = quy_tac(doan(ca, "\nđ) Giám đốc", "\ne) "))
    hai = quy_tac(doan(dieu(t, 4), "trừ các hành vi vi phạm quy định tại", "có thời hiệu xử phạt là 02 năm"))
    con = {str(x) for x in (74, 76, 97, *range(78, 96))}     # khoản 2 Điều 117 NĐ 174/2026 không bãi bỏ; NĐ 330/2026 (an ninh mạng) áp dụng từ 19/8/2026
    for e in es:
        e["tq"] = 1 if trong(tp, e) else 2 if trong(gd, e) else 3
        if trong(hai, e):
            e["th"] = 2
        if str(e["dieu"]) in con:
            e["den"] = "2026-08-19"
    return es, lambda e: str(e["dieu"]) != "106", "khoản 2 Điều 120 NĐ 15/2020"


def nd131(t, es):
    rg = luat._chapter_ranges("\n---\n" + t)
    es = [e for e in es if rg["II"][0] <= so_d(e) <= rg["II"][1]]
    for e in es:
        e["th"] = 2
    return es, khoan_to_chuc({"5": "1 2 3 4", "7": "1"}, (), {("7", "2", "b")}), None       # khoản 2 Điều 2


CU = [("38-2021", nd38, "2021-06-01", "2026-05-15", "87/2026/NĐ-CP", "Văn hóa, quảng cáo"),
      ("117-2020", nd117, "2020-11-15", "2026-05-15", "90/2026/NĐ-CP", "Y tế"),
      ("12-2022", nd12, "2022-01-17", "2026-09-10", "283/2026/NĐ-CP", "Lao động, bảo hiểm xã hội, người lao động đi làm việc ở nước ngoài"),
      ("15-2020", nd15, "2020-04-15", "2026-07-01", "174/2026/NĐ-CP", "Bưu chính, viễn thông, tần số, giao dịch điện tử, công nghệ thông tin"),
      ("131-2013", nd131, "2013-12-15", "2026-02-15", "341/2025/NĐ-CP", "Quyền tác giả, quyền liên quan")]
vn = lambda s: "/".join(s.split("-")[::-1])


def ghi(ten, data, ma, tu, den, thay, sua=()):
    v = data["van_ban"]
    v.update(cu=True, ma=ma, tu=tu, den=den, thay=thay, hieu_luc=f"Áp dụng cho vi phạm kết thúc trước ngày {vn(den)}", cap_nhat=date.today().strftime("%d/%m/%Y"),
             pham_vi="Hành vi thuộc thẩm quyền xử phạt của Công an nhân dân")
    v["sua_doi"] = list(sua)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{ten}.json").write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{ma}: {len(data['entries'])} hành vi, {vn(tu)} đến trước {vn(den)}")


def main():
    sd = json.loads((NGUON / "sua_doi.json").read_text(encoding="utf-8"))
    cau = lambda L: " và ".join(f"Nghị định số {x}/NĐ-CP ngày {sd['ngay'][x]} của Chính phủ" for x in L)
    for ten, ham, tu, den, thay, lv in CU:
        text = (NGUON / f"{ten}-NĐ-CP.txt").read_text(encoding="utf-8")
        than = text.split("\n---\n", 2)[-1]
        data = luat.parse(text)
        es = [e for e in data["entries"] if "được bãi bỏ" not in e["hanh_vi"] and "được bãi bỏ" not in e["kcap"]]
        for e in es:
            for k in ("bo_sung", "khac_phuc"):
                e[k] = re.sub(r"\s*\(được bãi bỏ\)[;.]?", "", e[k])
        es, org, tq = ham(than, es)
        moc = sd["vb"].get(ten, {})
        muc1 = bl.section_range(than, "1") if ten == "38-2021" else (0, -1)                 # Mục 1 Chương II được thay toàn bộ (khoản 4 Điều 1 NĐ 128/2022)
        cham = {}
        for e in es:
            d, k, m = str(e["dieu"]), str(e["khoan"]), e.get("diem") or ""
            L = sorted({x for q in (f"{d}|{k}|{m}", f"{d}|{k}|", f"{d}||") for x in moc.get(q, [])}, key=lambda x: (x[-4:], int(x.split("/")[0])))
            if muc1[0] <= so_d(e) <= muc1[1]:
                L = ["128/2022"]
            if d == "26a" and ten == "117-2020":
                L = ["371/2025"]
            if L:
                cham[(e["dieu"], k, e.get("diem") or None)] = cau(L)
        bl.chuan(es, data["van_ban"]["so"], cham)
        for e in es:
            if org and org(e):
                e["fine_org"] = True
        data["entries"] = es
        data["van_ban"]["linh_vuc"] = lv
        if tq:
            data["van_ban"]["tq_ref"] = tq
        dung = {x for v in moc.values() for x in v} | ({"371/2025"} if ten == "117-2020" else set())
        ghi(ten, data, data["van_ban"]["so"], tu, den, thay, [f"{x}/NĐ-CP" for x in sorted(dung, key=lambda x: x[-4:])])
        print("   mục được gắn văn bản sửa đổi:", len(cham), "| khung của tổ chức:", sum(bool(e.get("fine_org")) for e in es))
    # ---- NĐ 106/2025 trước khi sửa
    for ten, fn, tu, den, sua in (("106-2025-a", lambda d: None, "2025-07-01", "2026-04-20", []),
                                  ("106-2025-b", lambda d: patches.patch_106(d, False), "2026-04-20", "2026-09-15", ["69/2026/NĐ-CP"])):
        so, data, _ = bl.tao("106-2025-NĐ-CP", fn)
        data["van_ban"]["linh_vuc"] = patches.LINH_VUC[so]
        ghi(ten, data, f"{so} (trước {vn(den)})", tu, den, so, sua)
    # ---- NĐ 282/2025 trước khi NĐ 347/2026 sửa: lấy bản hiện hành, trả lại nội dung gốc
    goc = luat.parse((luat.DIR / "nguon" / "282-2025-NĐ-CP.txt").read_text(encoding="utf-8"))
    nay = json.loads((luat.DIR / "282-2025-NĐ-CP.json").read_text(encoding="utf-8"))
    khoa = lambda e: (e["dieu"], str(e["khoan"]), e.get("diem") or "")
    N, g = {khoa(e): e for e in nay["entries"]}, lambda s: re.sub(r"\s+", " ", luat.clean_clause(s or "")).strip(" .;")
    es, doi = [], 0
    for e in goc["entries"]:
        if e["dieu"] > 53:
            continue
        x = copy.deepcopy(N.get(khoa(e))) if khoa(e) in N else e
        if x is e:
            doi += 1
        else:
            if "347/2026" in x["quy_dinh"]:
                x["quy_dinh"] = e["quy_dinh"]
                x["hanh_vi"], x["fine"] = re.sub(r"\bĐiều này\b", f"Điều {e['dieu']}", e["hanh_vi"]), e["fine"]
                doi += 1
            for k in ("bo_sung", "khac_phuc"):
                if g(x[k]) != g(e[k]):
                    x[k] = e[k]
        if x["dieu"] == 14:
            x["tu"] = "2026-01-01"
        es.append(x)
    ghi("282-2025-a", dict(van_ban=dict(nay["van_ban"]), entries=es), "282/2025/NĐ-CP (trước 15/09/2026)", "2025-12-15", "2026-09-15", "282/2025/NĐ-CP")
    print("   hành vi khác bản hiện hành:", doi)


if __name__ == "__main__":
    main()
