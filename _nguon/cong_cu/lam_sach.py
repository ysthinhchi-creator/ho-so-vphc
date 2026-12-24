# -*- coding: utf-8 -*-
"""Bản sao file mẫu .docx đưa lên web: bỏ tên tác giả / người sửa / cơ quan trong thuộc tính file. File gốc KHÔNG bị sửa.
Dùng trong build_web.py, hoặc:  python -X utf8 lam_sach.py <thư mục mẫu> <thư mục đích>"""
import io, re, sys, zipfile
from pathlib import Path

_PROP = re.compile(r"(<(dc:creator|cp:lastModifiedBy|Company|Manager)>)[^<]+(</\2>)")
_AUTHOR = re.compile(r'(\s(?:w|w15):(?:author|initials|userId)=")[^"]*(")')


def sach(path):
    out = io.BytesIO()
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith(".xml") and info.filename.startswith(("docProps/", "word/")):
                text = data.decode("utf-8")
                new = _AUTHOR.sub(r"\1\2", _PROP.sub(r"\1\3", text))
                if new != text:
                    data = new.encode("utf-8")
            dst.writestr(info, data)
    return out.getvalue()


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    for p in src.glob("*.docx"):
        if not p.name.startswith("~$"):
            (dst / p.name).write_bytes(sach(p))
