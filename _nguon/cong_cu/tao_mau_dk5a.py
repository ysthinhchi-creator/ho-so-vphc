# -*- coding: utf-8 -*-
"""Dựng biểu mẫu chuẩn "Biên bản kiểm tra cơ sở kinh doanh có điều kiện về ANTT (ĐK5a)" từ nội dung mẫu NĐ 187.
Cùng quy ước với các biểu mẫu chuẩn khác: chỗ cần điền là ô nhập Word (chữ đỏ [tên ô]) có đặt tên;
chỗ giờ/phút/ngày dùng ô "Điền số" với dấu chấm. Chạy lại file này để dựng lại mẫu:  python tao_mau_dk5a.py
"""
import zipfile, sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
TPL = HERE.parent / "biểu mẫu mới chuẩn"
BASE = TPL / "04 TB kết quả kiểm tra TT187.docx"          # lấy gói styles/settings của mẫu chuẩn làm nền
OUT = TPL / "02 Biên bản kiểm tra cơ sở (ĐK5a).docx"

F = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'
_id = [1000]
NB = '<w:tcBorders><w:top w:val="none" w:color="FFFFFF" w:sz="0"/><w:left w:val="none" w:color="FFFFFF" w:sz="0"/><w:bottom w:val="none" w:color="FFFFFF" w:sz="0"/><w:right w:val="none" w:color="FFFFFF" w:sz="0"/></w:tcBorders><w:tcMar><w:left w:type="dxa" w:w="0"/><w:right w:type="dxa" w:w="0"/></w:tcMar>'
TB = '<w:tblBorders><w:top w:val="none" w:color="FFFFFF" w:sz="0"/><w:left w:val="none" w:color="FFFFFF" w:sz="0"/><w:bottom w:val="none" w:color="FFFFFF" w:sz="0"/><w:right w:val="none" w:color="FFFFFF" w:sz="0"/><w:insideH w:val="none" w:color="FFFFFF" w:sz="0"/><w:insideV w:val="none" w:color="FFFFFF" w:sz="0"/></w:tblBorders>'


def rpr(sz=26, b=False, i=False, u=False, color=None, sup=False):
    return ("<w:rPr>" + F + ("<w:b/>" if b else "") + ("<w:i/><w:iCs/>" if i else "")
            + (f'<w:color w:val="{color}"/>' if color else "") + f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
            + ('<w:u w:val="single"/>' if u else "") + ('<w:vertAlign w:val="superscript"/>' if sup else "") + "</w:rPr>")


def run(t, **k):
    return f'<w:r>{rpr(**k)}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def sdt(alias, ph=None, sz=26, b=False):
    """Ô nhập: alias = tên ô (cũng là thẻ); ph = chữ gợi ý (mặc định [alias])."""
    _id[0] += 1
    ph = ph if ph is not None else "[" + alias + "]"
    return (f'<w:sdt><w:sdtPr>{rpr(sz=sz, b=b)}<w:alias w:val="{escape(alias)}"/><w:tag w:val="{escape(alias)}"/>'
            f'<w:id w:val="{_id[0]}"/><w:showingPlcHdr/><w:text/></w:sdtPr><w:sdtContent>'
            f'<w:r>{rpr(sz=sz, b=b, color="C00000")}<w:t xml:space="preserve">{escape(ph)}</w:t></w:r></w:sdtContent></w:sdt>')


def num(ph="...."):
    return sdt("Điền số", ph)


def para(parts, jc="both", before=0, after=60, first=567, keep=False, line=288):
    body = "".join(x if x.startswith("<w:") else run(x) for x in parts)
    ind = f'<w:ind w:firstLine="{first}"/>' if first else ""
    ln = f' w:line="{line}"' if line else ""
    return (f'<w:p><w:pPr>{"<w:keepNext/>" if keep else ""}<w:spacing w:after="{after}" w:before="{before}"{ln}/>{ind}'
            f'<w:jc w:val="{jc}"/></w:pPr>{body}</w:p>')


def cell(w, paras):
    return f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{w}"/>{NB}</w:tcPr>{paras}</w:tc>'


def cp(parts, jc="center", before=0, after=0, keep=True):
    body = "".join(x if x.startswith("<w:") else run(x) for x in parts)
    return (f'<w:p><w:pPr>{"<w:keepNext/>" if keep else ""}<w:spacing w:after="{after}" w:before="{before}"/>'
            f'<w:jc w:val="{jc}"/></w:pPr>{body}</w:p>')


def bold(t):
    return run(t, b=True)


# ------------------------------------------------------------------------------------------ nội dung
P = []
P.append('<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="9271"/><w:tblInd w:type="dxa" w:w="-100"/>' + TB + '<w:tblLayout w:type="fixed"/></w:tblPr>'
         '<w:tblGrid><w:gridCol w:w="4300"/><w:gridCol w:w="4971"/></w:tblGrid><w:tr>'
         + cell(4300, cp([], keep=False))
         + cell(4971, cp([run("Mẫu ĐK5a ban hành kèm theo", sz=22, i=True)]) + cp([run("Thông tư số 187/2026/TT-BCA ngày 13/11/2026", sz=22, i=True)], keep=False))
         + '</w:tr></w:tbl>')
P.append('<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="9271"/><w:tblInd w:type="dxa" w:w="-100"/>' + TB + '<w:tblLayout w:type="fixed"/></w:tblPr>'
         '<w:tblGrid><w:gridCol w:w="3550"/><w:gridCol w:w="5721"/></w:tblGrid><w:tr>'
         + cell(3550, cp([run("CÔNG AN TP. HỒ CHÍ MINH")]) + cp([run("PHÒNG CSQLHC VỀ TTXH", b=True, u=True)], keep=False))
         + cell(5721, cp([run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", b=True)]) + cp([run("Độc lập - Tự do - Hạnh phúc", sz=28, b=True, u=True)], keep=False))
         + '</w:tr></w:tbl>')
P.append(para([run("BIÊN BẢN KIỂM TRA", sz=28, b=True)], jc="center", before=360, after=0, first=0, keep=True))
P.append(para([run("Cơ sở kinh doanh ngành, nghề đầu tư kinh doanh có điều kiện về an ninh, trật tự", b=True)], jc="center", before=60, after=240, first=0, keep=True))

P.append(para(["Căn cứ Nghị định số 96/2016/NĐ-CP ngày 01/7/2016 quy định điều kiện về an ninh, trật tự đối với một số ngành, nghề đầu tư kinh doanh có điều kiện được sửa đổi, bổ sung bởi Nghị định số 56/2023/NĐ-CP, Nghị định số 58/2026/NĐ-CP và Nghị định số 392/2026/NĐ-CP;"]))
P.append(para(["Căn cứ ", sdt("căn cứ khác"), "."]))
P.append(para(["Vào hồi ", num(), " giờ ", num(), " phút, ngày ", num(), " tháng ", num(), " năm ", num("....")]))
P.append(para(["Tại cơ sở kinh doanh: ", sdt("tên cơ sở")]))
P.append(para(["Địa chỉ: ", sdt("địa chỉ cơ sở")]))

P.append(para([bold("I. Thành phần đoàn/tổ kiểm tra")], keep=True))
for n in range(1, 9):
    P.append(para(["- Họ tên: ", sdt(f"họ tên thành viên {n}"), "; Cấp bậc: ", sdt(f"cấp bậc thành viên {n}"), "; Chức vụ: ", sdt(f"chức vụ thành viên {n}")]))
P.append(para(["Đã tiến hành kiểm tra việc chấp hành các quy định, điều kiện về an ninh, trật tự đối với cơ sở kinh doanh trên đang hoạt động ngành, nghề đầu tư kinh doanh: ", sdt("ngành, nghề kinh doanh")]))
P.append(para(["Đại diện cơ sở kinh doanh:"], keep=True))
P.append(para(["Ông/bà: ", sdt("họ tên đại diện cơ sở"), "; Chức vụ/Chức danh: ", sdt("chức vụ đại diện cơ sở")]))

P.append(para([bold("II. Nội dung và kết quả kiểm tra")], keep=True))
P.append(para([bold("1. Nội dung kiểm tra "), run("(kiểm tra hồ sơ pháp lý, tài liệu liên quan; kiểm tra thực tế tại cơ sở kinh doanh).", i=True)], keep=True))
for t in ("- Kiểm tra các giấy tờ pháp lý liên quan đến hoạt động kinh doanh của cơ sở.",
          "- Kiểm tra tình hình thực tế hoạt động kinh doanh của cơ sở, việc chấp hành các quy định của pháp luật.",
          "- Kiểm tra các điều kiện thực tế của cơ sở kinh doanh.",
          "- Kiểm tra phương tiện, hàng hóa, nhân viên, khách nghi vấn"):
    P.append(para([t]))
P.append(para(["- ", sdt("nội dung kiểm tra bổ sung")]))
P.append(para([bold("2. Kết quả kiểm tra:")], keep=True))
P.append(para(["Kiểm tra hồ sơ pháp lý: Tại thời điểm kiểm tra cơ sở xuất trình được hồ sơ pháp lý như sau:"], keep=True))
P.append(para(["- Giấy chứng nhận đăng ký doanh nghiệp số ", sdt("số GCN đăng ký"), " do ", sdt("nơi cấp GCN đăng ký"), " cấp lần đầu ngày ",
               num("..../..../........"), " (", sdt("bản GCN đăng ký"), ");"]))
P.append(para(["- Giấy chứng nhận đủ điều kiện về an ninh, trật tự số ", sdt("số GCN"), " do ", sdt("cơ quan cấp GCN"), " cấp ngày ",
               sdt("ngày cấp GCN"), " (", sdt("bản GCN ANTT"), ")."]))
P.append(para(["- Các giấy tờ khác: ", sdt("giấy tờ khác"), "."]))
P.append(para([sdt("ghi chú hồ sơ pháp lý")]))
P.append(para(["Kiểm tra thực tế:"], keep=True))
P.append(para(["- Cơ sở hoạt động, kinh doanh dịch vụ ", sdt("loại hình dịch vụ"), " với quy mô ", sdt("số phòng"), " phòng, có ", sdt("số phòng có khách"),
               " phòng/", sdt("số khách"), " khách sử dụng dịch vụ (có danh sách kèm theo)."]))
P.append(para(["- ", sdt("nội dung kiểm tra khác")]))

P.append(para([bold("III. Phát hiện vi phạm, tồn tại")], keep=True, before=60))
P.append(para([sdt("phát hiện vi phạm, tồn tại")]))
P.append(para([bold("IV. Ý kiến của cơ sở kinh doanh: "), sdt("ý kiến của cơ sở kinh doanh")], before=60))
P.append(para([bold("V. Kết luận và kiến nghị của cơ quan Công an")], keep=True, before=60))
P.append(para([sdt("kết luận, kiến nghị")]))
P.append(para(["Biên bản lập xong hồi ", num(), " giờ ", num(), " phút cùng ngày, đã đọc lại cho những người có tên trong biên bản này cùng nghe, công nhận đúng và đại diện ký tên dưới đây."], before=60))
P.append(para(["Biên bản lập thành ", num(), " bản và giao lại cho cơ sở kinh doanh một bản để tổ chức thực hiện./."], after=120))


def sig(title, name=False, note="(Ký, ghi rõ họ và tên)", pad=0):
    last = cp([sdt("họ tên người ký", sz=26, b=True)], after=240) if name else cp([], after=240)
    return cell(3024, cp([run(title, b=True)]) + cp([]) * pad + cp([run(note, i=True)]) + cp([]) + cp([]) + cp([]) + cp([]) + last)


P.append('<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="9071"/>' + TB + '<w:tblLayout w:type="fixed"/></w:tblPr>'
         '<w:tblGrid><w:gridCol w:w="3024"/><w:gridCol w:w="3024"/><w:gridCol w:w="3023"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>'
         + sig("ĐẠI DIỆN CƠ SỞ KINH DOANH") + sig("ĐẠI DIỆN ĐOÀN/TỔ KIỂM TRA")
         + sig("CÁN BỘ GHI BIÊN BẢN", name=True, note="(Ký, ghi rõ cấp bậc, họ và tên)", pad=1) + '</w:tr></w:tbl>')

SECT = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838" w:orient="portrait"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" '
        'w:header="708" w:footer="708" w:gutter="0"/><w:pgNumType/><w:docGrid w:linePitch="360"/></w:sectPr>')


def main():
    zin = zipfile.ZipFile(BASE)
    doc = zin.read("word/document.xml").decode("utf8")
    head = doc[:doc.index("<w:body>") + len("<w:body>")]
    xml = head + "".join(P) + SECT + "</w:body></w:document>"
    tmp = OUT.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for it in zin.infolist():
            z.writestr(it.filename, xml.encode("utf8") if it.filename == "word/document.xml" else zin.read(it.filename))
    tmp.replace(OUT)
    print("Đã dựng:", OUT, "—", _id[0] - 1000, "ô nhập")


if __name__ == "__main__":
    main()
