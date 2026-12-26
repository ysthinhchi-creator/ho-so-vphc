# -*- coding: utf-8 -*-
"""Canh thay đổi về thẩm quyền xử phạt. Bảng thẩm quyền (AUTH) trong web/index.html được nhập tay, nên mỗi khi điều khoản thẩm quyền
trong văn bản nguồn hoặc danh sách nghị định sửa đổi khác với lần đối chiếu gần nhất thì tạo một cảnh báo để người dùng thấy trong công cụ.
  python -X utf8 kiem_tham_quyen.py            xem cảnh báo hiện có
  python -X utf8 kiem_tham_quyen.py --da-doi-chieu   ghi nhận: đã đối chiếu xong bảng AUTH với văn bản hiện tại"""
import sys, re, json, hashlib, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LUAT = HERE / "data" / "luat"
MOC = HERE / "data" / "tham_quyen_doi_chieu.json"      # dấu vân tay lần đối chiếu gần nhất
GHI = HERE / "data" / "canh_bao_luat.json"             # cảnh báo do tác vụ cập nhật luật ghi vào


def _doc(p, d):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return d


def hien_tai():
    o = {}
    for p in sorted(LUAT.glob("*.json")):
        vb = json.loads(p.read_text(encoding="utf-8"))["van_ban"]
        src = LUAT / "nguon" / (p.stem + ".txt")
        t = src.read_text(encoding="utf-8") if src.exists() else ""
        khoi = [m.group(0) for m in re.finditer(r"(?ms)^\W{0,3}Điều \d+[a-zđ]?\. [^\n]*[Tt]hẩm quyền[^\n]*Công an.*?(?=^\W{0,3}Điều \d+[a-zđ]?\. |\Z)", t)]
        o[vb["so"]] = dict(khoi=len(khoi), dau=hashlib.sha256(re.sub(r"\s+", " ", " ".join(khoi)).encode("utf-8")).hexdigest()[:20], sua_doi=vb.get("sua_doi", []))
    return o


def canh_bao():
    g = _doc(GHI, {})
    muc = [m for m in g.get("muc", []) if m.get("noi_dung") and not m.get("xong")]
    moc = _doc(MOC, {})
    for so, x in hien_tai().items():
        cu = moc.get("vb", {}).get(so)
        if cu and cu["dau"] == x["dau"] and cu["sua_doi"] == x["sua_doi"]:
            continue
        ly = "nghị định mới nạp, chưa có bảng thẩm quyền" if not cu else "điều khoản thẩm quyền đã thay đổi" if cu["dau"] != x["dau"] else "có văn bản sửa đổi mới"
        muc.append(dict(id="tq-" + so + "-" + x["dau"][:6] + str(len(x["sua_doi"])), ngay="", noi_dung=f"NĐ {so}: {ly}. Cần đối chiếu lại người có thẩm quyền."))
    return dict(kiem=g.get("kiem") or moc.get("ngay", ""), muc=muc)


if __name__ == "__main__":
    if "--da-doi-chieu" in sys.argv:
        MOC.write_text(json.dumps(dict(ngay=datetime.date.today().strftime("%d/%m/%Y"), vb=hien_tai()), ensure_ascii=False, indent=1), encoding="utf-8")
    for so, x in hien_tai().items():
        print(so, "điều thẩm quyền Công an:", x["khoi"], x["dau"])
    print(json.dumps(canh_bao(), ensure_ascii=False, indent=1))
