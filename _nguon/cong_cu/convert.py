# -*- coding: utf-8 -*-
"""Chuyển file .doc cũ sang .docx bằng Microsoft Word (đọc XML của tài liệu rồi dựng lại gói .docx)."""
import base64, subprocess, tempfile, zipfile, os
from pathlib import Path
from lxml import etree

PKG = "http://schemas.microsoft.com/office/2006/xmlPackage"
PS = r"""
param($src,$dst)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($src, $false, $true, $false)
  [IO.File]::WriteAllText($dst, $d.Content.WordOpenXML, (New-Object Text.UTF8Encoding($false)))
  $d.Close($false)
} finally { $w.Quit() }
"""


def flat_to_docx(xml_path, out_path):
    root = etree.parse(str(xml_path)).getroot()
    parts, ctypes = [], {}
    for part in root.findall("{%s}part" % PKG):
        name = part.get("{%s}name" % PKG)
        ctype = part.get("{%s}contentType" % PKG)
        xd = part.find("{%s}xmlData" % PKG)
        bd = part.find("{%s}binaryData" % PKG)
        if xd is not None and len(xd):
            data = etree.tostring(xd[0], xml_declaration=True, encoding="UTF-8", standalone=True)
        elif bd is not None:
            data = base64.b64decode(bd.text or "")
        else:
            continue
        parts.append((name, data))
        ctypes[name] = ctype
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
          '<Default Extension="xml" ContentType="application/xml"/>']
    for name, ctype in ctypes.items():
        if not name.endswith(".rels"):
            ct.append(f'<Override PartName="{name}" ContentType="{ctype}"/>')
    ct.append("</Types>")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(ct))
        for name, data in parts:
            z.writestr(name.lstrip("/"), data)


def doc_to_docx(doc_path, out_path, timeout=60):
    tmp = Path(tempfile.mkdtemp())
    ps1, xml = tmp / "w.ps1", tmp / "x.xml"
    ps1.write_text(PS, encoding="utf-8-sig")
    p = subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), str(doc_path), str(xml)],
                         creationflags=0x08000000)
    try:
        p.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        raise RuntimeError("Word không phản hồi khi chuyển file .doc")
    if not xml.exists():
        raise RuntimeError("Không đọc được file .doc bằng Word")
    flat_to_docx(xml, out_path)
    return out_path
