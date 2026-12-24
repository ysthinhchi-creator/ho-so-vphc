# -*- coding: utf-8 -*-
"""Bộ máy điền dữ liệu vào biểu mẫu .docx (chỉ sửa đúng đoạn cần điền, giữ nguyên định dạng)."""
import re
from docx.text.paragraph import Paragraph
from docx.table import Table

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PH = re.compile(r"\{(\w+)(?:\.(\w))?\}")
_TXT = {}
OPTIONAL = {"tc_gcn_thaydoi"}


def reset_cache():
    _TXT.clear()


def unwrap_sdt(doc):
    """Biểu mẫu dùng ô nhập của Word (content control): gỡ vỏ ô, giữ nguyên chữ gợi ý bên trong
    (VD: [số BB-VPHC], ....) để toàn bộ bộ máy điền làm việc trên chữ thường."""
    body = doc.element.body
    for s in reversed(list(body.iter(W + "sdt"))):
        c = s.find(W + "sdtContent")
        par = s.getparent()
        if par is None:
            continue
        if c is not None:
            idx = par.index(s)
            for k, ch in enumerate(list(c)):
                par.insert(idx + k, ch)
        par.remove(s)
    return doc


def load_doc(path):
    from docx import Document
    return unwrap_sdt(Document(str(path)))


def _unred(r):
    """Chữ đã điền thì bỏ màu đỏ của chữ gợi ý (C00000)."""
    rpr = r.find(W + "rPr")
    if rpr is None:
        return
    for c in rpr.findall(W + "color"):
        if (c.get(W + "val") or "").upper() == "C00000":
            rpr.remove(c)


def run_text(r):
    """Chữ của một run (r là phần tử w:r) - nhanh hơn run.text của python-docx."""
    out = []
    for c in r:
        t = c.tag
        if t == W + "t":
            out.append(c.text or "")
        elif t == W + "tab":
            out.append("\t")
        elif t == W + "br":
            if c.get(W + "type") in (None, "textWrapping"):   # ngắt trang/cột không tính là chữ (khớp python-docx)
                out.append("\n")
        elif t == W + "cr":
            out.append("\n")
        elif t == W + "noBreakHyphen":
            out.append("-")
    return "".join(out)


def iter_paragraphs(doc):
    """Duyệt mọi đoạn văn: thân bài + trong bảng (bỏ trùng do ô gộp)."""
    seen = set()

    def walk(element, parent):
        for child in element.iterchildren():
            tag = child.tag.split("}")[1]
            if tag == "p":
                yield Paragraph(child, parent)
            elif tag == "tbl":
                t = Table(child, parent)
                for row in t.rows:
                    for cell in row.cells:
                        if cell._tc in seen:
                            continue
                        seen.add(cell._tc)
                        yield from walk(cell._tc, cell)

    yield from walk(doc.element.body, doc)


def paragraphs(doc):
    """Danh sách đoạn văn của tài liệu (lưu tạm để khỏi duyệt lại nhiều lần)."""
    c = getattr(doc, "_pcache", None)
    if c is None:
        c = list(iter_paragraphs(doc))
        doc._pcache = c
    return c


def para_text(p):
    # dấu cách không ngắt (\xa0) coi như dấu cách thường; độ dài giữ nguyên nên vị trí không lệch
    el = p._p
    t = _TXT.get(el)
    if t is None:
        t = "".join(run_text(r) for r in el.findall(W + "r")).replace("\xa0", " ")
        _TXT[el] = t
    return t


def _is_sup(r):
    va = r.find(W + "rPr/" + W + "vertAlign")
    return va is not None and va.get(W + "val") in ("superscript", "subscript")


def _put_normal(r, before, new, after):
    """Đặt `new` vào run thường (bỏ chỉ số trên); phần chữ trước/sau giữ nguyên định dạng cũ."""
    import copy
    from docx.text.run import Run
    parent = r.getparent()
    mid = copy.deepcopy(r)
    rpr = mid.find(W + "rPr")
    for va in rpr.findall(W + "vertAlign"):
        rpr.remove(va)
    _unred(mid)
    for sz in rpr.findall(W + "sz") + rpr.findall(W + "szCs"):      # cỡ chữ nhỏ của chú thích cũng bỏ
        rpr.remove(sz)
    for sib in parent.findall(W + "r"):                             # lấy cỡ chữ của đoạn văn xung quanh
        if sib is not r and not _is_sup(sib):
            s = sib.find(W + "rPr/" + W + "sz")
            if s is not None:
                rpr.append(copy.deepcopy(s))
                break
    Run(r, None).text = before
    r.addnext(mid)
    Run(mid, None).text = new
    if after:
        aft = copy.deepcopy(r)
        mid.addnext(aft)
        Run(aft, None).text = after


def replace_span(p, start, end, new):
    """Thay ký tự [start,end) của đoạn bằng `new`, giữ định dạng của run chứa điểm bắt đầu."""
    pos, placed = 0, False
    _TXT.pop(p._p, None)
    for r in p.runs:
        t = r.text
        a, b = pos, pos + len(t)
        pos = b
        if not placed:
            if b > start and a < end:
                lo, hi = start - a, min(end, b) - a
                if new.strip() and _is_sup(r._r):
                    _put_normal(r._r, t[:lo], new, t[hi:])      # chữ điền vào không được thừa hưởng "chỉ số trên"
                else:
                    r.text = t[:lo] + new + t[hi:]
                    if new.strip():
                        _unred(r._r)
                placed = True
        else:
            if a >= end:
                break
            r.text = t[min(end, b) - a:]
    return placed


def render(fmt, values):
    """Thay {khoa} / {khoa.d|m|y|h|p}; trả về None nếu thiếu dữ liệu."""
    missing = []

    def sub(m):
        key, part = m.group(1), m.group(2)
        if key == "g1":
            return "\0G1\0"
        v = values.get(key)
        if v in (None, "") and key in OPTIONAL:      # thông tin tùy chọn: không có thì bỏ qua, không coi là thiếu
            return ""
        if v in (None, ""):
            missing.append(key)
            return ""
        if isinstance(v, dict):
            v = v.get(part or "full")
            if v in (None, ""):
                missing.append(key)
                return ""
        return str(v)

    out = PH.sub(sub, fmt)
    return None if missing else out


def _register(doc, p, keys):
    fk = getattr(doc, "_fk", None)
    if fk is None:
        fk = doc._fk = {}
    s = fk.setdefault(p._p, [])
    for k in keys:
        if k not in s:
            s.append(k)


# ---- Chế độ "mở bằng Word": bọc chỗ điền trong ô nhập (content control) có gắn thẻ = tên thông tin, để đọc ngược lại khi người dùng sửa trong Word
MK_T = "{urn:vphc-sync}t"
MK_P = "{urn:vphc-sync}ph"


def _split_run(p, off):
    import copy
    from docx.text.run import Run
    pos = 0
    for r in p._p.findall(W + "r"):
        t = run_text(r)
        a, b = pos, pos + len(t)
        pos = b
        if a < off < b:
            r2 = copy.deepcopy(r)
            r.addnext(r2)
            Run(r, None).text = t[:off - a]
            Run(r2, None).text = t[off - a:]
            _TXT.pop(p._p, None)
            return


def mark_span(p, start, end, tag, ph):
    if end <= start:
        return
    _split_run(p, start)
    _split_run(p, end)
    pos = 0
    for r in p._p.findall(W + "r"):
        t = run_text(r)
        a, b = pos, pos + len(t)
        pos = b
        if b > a and a >= start and b <= end:
            r.set(MK_T, tag)
            if ph:
                r.set(MK_P, "1")


def _sdt_tag(doc, key):
    doc._sdt_n = getattr(doc, "_sdt_n", 0) + 1
    return "%s#%d" % (key, doc._sdt_n)


def finalize_sdt(doc, labels=None):
    """Gom các run đã đánh dấu thành ô nhập Word (w:sdt, thẻ = khoá thông tin). Trả về {thẻ: {key, text, ph}}."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    labels = labels or {}
    info = {}
    for p in paragraphs(doc):
        el = p._p
        kids = list(el)
        i = 0
        while i < len(kids):
            r = kids[i]
            tag = r.get(MK_T) if r.tag == W + "r" else None
            if not tag:
                i += 1
                continue
            grp = [r]
            j = i + 1
            while j < len(kids) and kids[j].tag == W + "r" and kids[j].get(MK_T) == tag:
                grp.append(kids[j])
                j += 1
            ph = r.get(MK_P) == "1"
            key = tag.split("#")[0]
            sdt = OxmlElement("w:sdt")
            pr = OxmlElement("w:sdtPr")
            al = OxmlElement("w:alias")
            al.set(qn("w:val"), labels.get(key, key))
            tg = OxmlElement("w:tag")
            tg.set(qn("w:val"), tag)
            lk = OxmlElement("w:lock")
            lk.set(qn("w:val"), "sdtLocked")
            pr.extend([al, tg, lk])
            if ph:
                pr.append(OxmlElement("w:showingPlcHdr"))
            pr.append(OxmlElement("w:text"))
            ct = OxmlElement("w:sdtContent")
            sdt.extend([pr, ct])
            grp[0].addprevious(sdt)
            text = ""
            for g in grp:
                text += run_text(g)
                for a in (MK_T, MK_P):
                    if a in g.attrib:
                        del g.attrib[a]
                ct.append(g)
            info[tag] = dict(key=key, text=text, ph=ph)
            i = j
    doc._pcache = None
    return info


def read_sdt(path):
    """Đọc ô nhập trong file Word đã lưu: {thẻ: {text, ph}} (ph = còn là chữ gợi ý)."""
    from docx import Document
    doc = Document(str(path))
    out = {}
    for s in doc.element.body.iter(W + "sdt"):
        pr = s.find(W + "sdtPr")
        tg = pr.find(W + "tag") if pr is not None else None
        if tg is None:
            continue
        ct = s.find(W + "sdtContent")
        text = ""
        if ct is not None:
            for t in ct.iter(W + "t"):
                text += t.text or ""
        out[tg.get(W + "val")] = dict(text=text, ph=pr.find(W + "showingPlcHdr") is not None)
    return out


def _single_key(rule):
    ph = PH.findall(rule["fmt"])
    if any(m[1] for m in ph):
        return None
    ks = list(dict.fromkeys(m[0] for m in ph if m[0] != "g1" and m[0] not in OPTIONAL))
    return ks[0] if len(ks) == 1 else None


def apply_rule(doc, rule, values):
    out = render(rule["fmt"], values)
    keys = [m[0] for m in PH.findall(rule["fmt"]) if m[0] != "g1"]
    sk = _single_key(rule) if getattr(doc, "_sdt", False) else None
    allp = paragraphs(doc)
    anchor = rule.get("anchor")
    if anchor:      # chỉ xét các đoạn nằm sau đoạn neo (VD: ô "họ tên người ký" nằm dưới tiêu đề từng chức danh)
        ia = next((i for i, p in enumerate(allp) if re.search(anchor, para_text(p), re.M)), None)
        allp = allp[ia + 1:] if ia is not None else []
    paras = [p for p in allp if re.search(rule["para"], para_text(p), re.M)]
    nth = rule.get("nth", 0)
    targets = paras if nth == "all" else paras[nth:nth + 1]
    if out is None:
        for p in targets:                      # vẫn ghi nhận vị trí để giao diện biết ô này ứng với chỗ nào
            _register(doc, p, keys)
            if sk:                             # chế độ Word: chữ gợi ý [..] thành ô nhập để điền ngay trong Word
                for m in list(re.finditer(rule["find"], para_text(p), re.M)):
                    sub = re.search(r"\[[^\[\]\n]+\]", m.group(0))
                    if sub:
                        mark_span(p, m.start() + sub.start(), m.start() + sub.end(), _sdt_tag(doc, sk), True)
        return "bỏ qua (chưa có dữ liệu)"
    if not targets:
        return "LỖI: không thấy đoạn văn"
    done = 0
    for p in targets:
        for _ in range(6 if rule.get("rep") else 1):
            text = para_text(p)
            m = re.search(rule["find"], text, re.M)
            if not (m and m.end() > m.start()):
                break
            g1 = m.group(1) if m.re.groups and m.group(1) else ""
            new = out.replace("\0G1\0", g1)
            if m.start() > 0 and text[m.start() - 1] not in " \t\n([/" and new[:1] not in (" ", "", ";", ",", "."):
                new = " " + new      # tránh dính chữ liền với từ đứng trước
            nxt = text[m.end():m.end() + 1]
            if nxt.isalpha() and new and (new[-1].isalnum() or new[-1] in ",;:)"):
                new += " "           # tránh dính vào từ đứng sau (VD: "…Công ty Bchấp hành")
            if replace_span(p, m.start(), m.end(), new):
                done += 1
                _register(doc, p, keys)
                if sk:
                    v = render("{%s}" % sk, values)
                    ix = new.rfind(v) if v else -1
                    if ix >= 0:
                        mark_span(p, m.start() + ix, m.start() + ix + len(v), _sdt_tag(doc, sk), False)
                _trim_leader(p, m.start() + len(new))
    return "ok" if done else "LỖI: không thấy vị trí điền"


_LEAD = re.compile(r"[ .…\t]*")


def _trim_leader(p, pos):
    """Sau khi điền xong một giá trị: xoá dấu chấm/tab dẫn (leader) thừa ngay phía sau nó."""
    text = para_text(p)
    m = _LEAD.match(text, pos)
    g = m.group(0)
    if not g or ("\t" not in g and g.count(".") + 3 * g.count("…") < 2):
        return
    rest = text[m.end():]
    if rest.strip() == "" or rest.lstrip().startswith(";"):
        sep = ""                                   # cuối dòng / liền dấu ; → bỏ hẳn
    elif rest[0].islower():
        sep = " "                                  # câu văn đang chạy tiếp (VD: "... là cá nhân")
    else:
        sep = "   "                                # ngăn cách với nhãn kế tiếp (VD: "Chức vụ:")
    if g != sep:
        replace_span(p, pos, m.end(), sep)


PLACEHOLDER = re.compile(
    r"<(ông \(bà\)|cá nhân|Ông \(bà\)|Cá nhân)\s*/\s*(tổ chức|Tổ chức|người đại diện[^>]*)>"
    r"(?!(?:\(\*+\))?\s*(?:bị thiệt hại|cung cấp))(?:\(\*+\))?")


def choose_placeholders(doc, loai):
    """Chọn 'cá nhân' hay 'tổ chức' cho các cụm <ông (bà)/tổ chức>(*) liên quan người vi phạm."""
    n = 0
    for p in paragraphs(doc):
        if "<" not in para_text(p):
            continue
        for _ in range(8):
            text = para_text(p)
            m = PLACEHOLDER.search(text)
            if not m:
                break
            pick = m.group(1) if loai == "Cá nhân" else m.group(2)
            if replace_span(p, m.start(), m.end(), pick):
                n += 1
    return n
