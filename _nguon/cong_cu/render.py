# -*- coding: utf-8 -*-
"""Vẽ .docx thành HTML giống tờ A4 để xem và sửa trực tiếp trên trình duyệt."""
import re, difflib, html
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from engine import paragraphs, para_text, run_text

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TODO = re.compile(r"[.…]{3,}|\[[^\[\]]{2,}\]|\(\d+\)|<[^<>]{2,}>(?:\(\*+\))?|\(\*+\)")
NOTE = re.compile(r"^\s*(?:\(\d+\)\s|\(\*+\)|\*\s)")


def _onoff(el):
    v = el.get(W + "val")
    return v not in ("0", "false", "off", "none")


def _fmt(r, st):
    """Định dạng một run (r là w:r); st = (đậm, nghiêng, gạch chân, cỡ) của kiểu đoạn."""
    b, i, u, size = st
    sup = False
    rpr = r.find(W + "rPr")
    if rpr is not None:
        for c in rpr:
            t = c.tag
            if t == W + "b":
                b = _onoff(c)
            elif t == W + "i":
                i = _onoff(c)
            elif t == W + "u":
                u = _onoff(c)
            elif t == W + "sz":
                try:
                    size = int(c.get(W + "val")) / 2
                except Exception:
                    pass
            elif t == W + "vertAlign":
                sup = c.get(W + "val") == "superscript"
    return (bool(b), bool(i), bool(u), sup, size)


_STY = {}


def _style_fmt(p):
    sid = p._p.xpath("string(./w:pPr/w:pStyle/@w:val)")
    if sid not in _STY:
        s = p.style
        f = s.font if s is not None else None
        _STY[sid] = (bool(f.bold) if f is not None else False, bool(f.italic) if f is not None else False,
                     bool(f.underline) if f is not None else False, f.size.pt if f is not None and f.size else None)
    return _STY[sid]


def para_html(p, idx, base_text, default_pt, with_edit=True, gen_text=None):
    runs = p._p.findall(W + "r")
    sfmt = _style_fmt(p)
    texts = [run_text(r) for r in runs]
    raw = "".join(texts)
    norm = raw.replace("\xa0", " ")
    fm = []
    for r, tx in zip(runs, texts):
        fm += [_fmt(r, sfmt)] * len(tx)
    cls = [""] * len(raw)
    note = bool(NOTE.match(norm))
    if base_text is not None and base_text != norm:
        sm = difflib.SequenceMatcher(None, base_text, norm, autojunk=False)
        for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
            if tag in ("replace", "insert"):
                for j in range(j1, j2):
                    cls[j] = "fill"
    if not note:
        for m in TODO.finditer(norm):
            for j in range(m.start(), m.end()):
                if not cls[j]:
                    cls[j] = "todo"
    # tách thành các đoạn theo ký tự Tab
    segs, cur = [], []
    for ch, f, c in zip(raw, fm, cls):
        if ch == "\t":
            segs.append(cur)
            cur = []
        else:
            cur.append((ch, f, c))
    segs.append(cur)

    def seg_html(seg):
        out, i = [], 0
        while i < len(seg):
            ch, f, c = seg[i]
            j = i
            buf = []
            while j < len(seg) and seg[j][1] == f and seg[j][2] == c:
                buf.append(seg[j][0])
                j += 1
            t = html.escape("".join(buf)).replace("\n", "<br>")
            k = [x for x, on in (("b", f[0]), ("i", f[1]), ("u", f[2]), ("sup", f[3])) if on]
            if c:
                k.append(c)
            style = f' style="font-size:{f[4]}pt"' if f[4] and abs(f[4] - default_pt) > 0.1 else ""
            out.append(f'<span class="{" ".join(k)}"{style}>{t}</span>' if (k or style) else t)
            i = j
        body = "".join(out)
        fi = p.paragraph_format.first_line_indent
        if fi and fi.pt > 0:      # xuống dòng trong đoạn: file xuất tách thành đoạn riêng nên bản xem trước cũng thụt đầu dòng
            body = body.replace("<br>", f'<br><span contenteditable="false" style="display:inline-block;width:{fi.pt:.1f}pt;text-indent:0"></span>')
        return body

    pf = p.paragraph_format
    al = p.alignment if p.alignment is not None else (p.style.paragraph_format.alignment if p.style is not None else None)
    css = []
    amap = {0: "left", 1: "center", 2: "right", 3: "justify"}
    a = amap.get(int(al)) if al is not None else None
    if a:
        css.append("text-align:" + a)
    if pf.left_indent:
        css.append(f"margin-left:{pf.left_indent.pt:.1f}pt")
    if pf.space_before:
        css.append(f"margin-top:{pf.space_before.pt:.1f}pt")
    if pf.space_after:
        css.append(f"margin-bottom:{pf.space_after.pt:.1f}pt")
    dots = False
    try:
        dots = any(int(t.leader) == 1 for t in pf.tab_stops)
    except Exception:
        pass
    attrs = ""
    if idx is not None:
        gt = gen_text if gen_text is not None else norm
        attrs = f' data-i="{idx}" data-t="{html.escape(gt, quote=True)}"' + (' contenteditable="true" spellcheck="false"' if with_edit else "")
    klass = "p" + (" note" if note else "") + (" tabs" if len(segs) > 1 else "") + (
        " edited" if gen_text is not None and gen_text != norm else "")
    if len(segs) == 1:
        if pf.first_line_indent:
            css.append(f"text-indent:{pf.first_line_indent.pt:.1f}pt")
        body = seg_html(segs[0]) or "<br>"
        return f'<div class="{klass}"{attrs} style="{";".join(css)}">{body}</div>'
    if len(norm) > 60 or "\n" in norm:   # đoạn dài hoặc có ngắt dòng: dùng chế độ chữ chạy liền, tab là khoảng chấm cố định
        if pf.first_line_indent:
            css.append(f"text-indent:{pf.first_line_indent.pt:.1f}pt")
        out = []
        for n, seg in enumerate(segs):
            if n:
                out.append(f'<span class="lead il{" dot" if dots else ""}{" end" if n == len(segs) - 1 and not seg else ""}" data-tab="1" contenteditable="false"></span>')
            out.append(seg_html(seg))
        klass = klass.replace(" tabs", "")
        return f'<div class="{klass}"{attrs} style="{";".join(css)}">{"".join(out)}</div>'
    if a in ("center", "right"):
        css.append("justify-content:" + ("center" if a == "center" else "flex-end"))
    parts = []
    for n, seg in enumerate(segs):
        if n:
            last = n == len(segs) - 1
            fixed = (n == 1 and not segs[0]) or (not dots)
            lead = "lead" + (" dot" if dots else "") + (" fixed" if fixed and not (last and dots) else "")
            parts.append(f'<span class="{lead}" data-tab="1" contenteditable="false"></span>')
        if seg or n == 0:
            parts.append(f'<span class="seg">{seg_html(seg)}</span>')
    return f'<div class="{klass}"{attrs} style="{";".join(css)}">{"".join(parts)}</div>'


def _borders(tbl):
    if tbl.xpath("./w:tblPr/w:tblBorders"):
        return bool(tbl.xpath("./w:tblPr/w:tblBorders/*[@w:val and not(@w:val='nil') and not(@w:val='none')]"))
    if tbl.xpath(".//w:tcBorders/*[@w:val and not(@w:val='nil') and not(@w:val='none')]"):
        return True
    st = tbl.xpath("./w:tblPr/w:tblStyle/@w:val")
    return bool(st and ("grid" in st[0].lower() or "lưới" in st[0].lower()))


def render_doc(doc, base_doc=None, with_edit=True, gen=None):
    """Trả về (html, số_chỗ_còn_thiếu, số_chỗ_đã_điền)."""
    paras = paragraphs(doc)
    index = getattr(doc, "_ids", None) or {p._p: i for i, p in enumerate(paras)}
    fkeys = getattr(doc, "_fk", {})
    base_txt = [para_text(p) for p in paragraphs(base_doc)] if base_doc is not None else None
    if base_txt is not None and len(base_txt) != sum(1 for v in index.values() if v < 100000) and not any(v >= 100000 for v in index.values()) and len(base_txt) != len(paras):
        base_txt = None
    st = doc.styles["Normal"].font.size
    default_pt = st.pt if st else 13.0
    stats = {"todo": 0, "fill": 0}

    def block(el, parent):
        out = []
        for ch in el.iterchildren():
            if ch.tag == W + "p":
                i = index.get(ch)
                p = Paragraph(ch, parent)
                bt = base_txt[i] if (i is not None and base_txt is not None and i < len(base_txt)) else None
                gt = gen.get(i) if (gen is not None and i is not None) else None
                h = para_html(p, i, bt, default_pt, with_edit, gt)
                if i is not None and i >= 100000:
                    h = h.replace('<div class="p', '<div class="p new', 1)
                ks = fkeys.get(ch)
                if ks and i is not None:
                    h = h.replace(' data-i=', f' data-k="{" ".join(ks)}" data-i=', 1)
                stats["todo"] += len(re.findall(r'class="[^"]*\btodo\b', h))
                stats["fill"] += len(re.findall(r'class="[^"]*\bfill\b', h))
                out.append(h)
            elif ch.tag == W + "tbl":
                out.append(table(ch, parent))
        return "".join(out)

    def table(tbl, parent):
        bd = _borders(tbl)
        rows = []
        for tr in tbl.iterchildren(W + "tr"):
            cells = []
            for tc in tr.iterchildren(W + "tc"):
                span = tc.xpath("./w:tcPr/w:gridSpan/@w:val")
                wd = tc.xpath("./w:tcPr/w:tcW[@w:type='dxa']/@w:w")
                vm = tc.xpath("./w:tcPr/w:vMerge")
                if vm and not tc.xpath("./w:tcPr/w:vMerge/@w:val"):
                    continue
                style = f"width:{int(wd[0]) / 20:.0f}pt" if wd else ""
                cells.append(f'<td colspan="{span[0] if span else 1}" style="{style}">{block(tc, parent)}</td>')
            rows.append("<tr>" + "".join(cells) + "</tr>")
        return f'<table class="{"bd" if bd else ""}">{"".join(rows)}</table>'

    sec = doc.sections[0]
    pw, ml, mr = sec.page_width.pt, sec.left_margin.pt, sec.right_margin.pt
    mt, mb = sec.top_margin.pt, sec.bottom_margin.pt
    body = block(doc.element.body, doc)
    page = (f'<div class="page" data-w="{pw:.0f}" style="width:{pw:.0f}pt;padding:{mt:.0f}pt {mr:.0f}pt {mb:.0f}pt {ml:.0f}pt;'
            f'font-size:{default_pt}pt">{body}</div>')
    return page, stats["todo"], stats["fill"]


PAGE_CSS = """
.page{background:#fff;box-sizing:border-box;font-family:'Times New Roman',Times,serif;line-height:1.28;color:#000;
 transform-origin:top left}
.p{tab-size:36pt;white-space:pre-wrap;word-break:break-word;margin:0;min-height:1em;outline:none;border-radius:2px}
.p.tabs{display:flex;align-items:baseline}
.p .seg{min-width:0}
.lead{flex:1 1 1.5em;min-width:1.2em;height:.8em;margin:0 2px;align-self:flex-end}
.lead.dot{border-bottom:1.5px dotted #444}
.lead.il{display:inline-block;min-width:2em;height:.75em;margin:0 2px;vertical-align:baseline}
.lead.il.end{min-width:5em}
.lead.fixed{flex:none;width:2.2em}
.lead.fixed.dot{border-bottom:0}
.b{font-weight:bold}.i{font-style:italic}.u{text-decoration:underline}.sup{vertical-align:super;font-size:.75em}
.fill{background:#d9f2e3;border-radius:2px;box-shadow:0 0 0 1px #d9f2e3}
.todo{background:#fff1d6;box-shadow:0 0 0 1px #fff1d6}
.note{color:#958f8d;font-size:.82em}
@keyframes flash{0%{box-shadow:0 0 0 0 #d72f26aa;background:#f5ded9}60%{box-shadow:0 0 0 8px #d72f2600;background:#f9ece9}100%{box-shadow:0 0 0 0 #d72f2600;background:transparent}}
.p.flash{animation:flash 1.4s ease-out}
.p[contenteditable=true]:hover{background:#fdf7f5}
.p[contenteditable=true]:focus{background:#fbf1ee;box-shadow:0 0 0 2px #f0b0ad}
.p.edited{box-shadow:inset 3px 0 0 #e05851}
.p.new{box-shadow:inset 3px 0 0 #e05851;background:#fff5f5;min-height:1.3em}
table{border-collapse:collapse;table-layout:fixed;width:100%}
td{vertical-align:top;padding:0 3px}
table.bd td{border:1px solid #333;padding:2px 4px}
"""
