# -*- coding: utf-8 -*-
"""Thư viện hành vi vi phạm: tách văn bản nghị định thành các hành vi (Điều / khoản / điểm) để tra cứu và dán vào biểu mẫu.

Dùng:  python luat.py <file_văn_bản.txt> [Điều_đầu-Điều_cuối]     (tạo data/luat/<số>.json)
Trong app chỉ cần thư mục data/luat/ có các file .json này; app tự nạp khi khởi động.
"""
import re, sys, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = HERE / "data" / "luat"
SUPERSEDED = ("144/2021/NĐ-CP", "73/2010/NĐ-CP", "167/2013/NĐ-CP")     # đã được thay thế - không dùng làm căn cứ
MONEY = re.compile(r"(?:từ|phạt tiền)\s*([\d.]+)\s*đồng\s*đến\s*([\d.]+)\s*đồng", re.I)
LEAD = re.compile(r"^(?:(?:Phạt )?[Cc]ảnh cáo hoặc phạt tiền|(?:Phạt )?[Cc]ảnh cáo|Phạt tiền|Phạt)[^:]*?đối với\s+", re.I)


def meta_of(text):
    g = lambda k: (re.search(r"\|\s*%s\s*\|\s*([^|\n]+?)\s*\|" % k, text) or [None, ""])[1]
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    so = g("Số ký hiệu")
    ten = re.sub(r"^(Nghị định|Thông tư|Luật)\s+số\s+\S+\s*", "", title)
    ngay = g("Ngày ban hành")
    iso = re.match(r"(\d{4})-(\d{2})-(\d{2})$", ngay)
    if iso:
        ngay = f"{iso.group(3)}/{iso.group(2)}/{iso.group(1)}"
    cq = g("Cơ quan ban hành")
    if cq.isupper():
        cq = cq.capitalize()
    return dict(so=so, loai=g("Loại văn bản"), ngay=ngay, co_quan=cq,
                hieu_luc=g("Tình trạng hiệu lực"), ten=ten)


def cite(m, dieu, khoan, diem):
    """Trích dẫn theo thể thức: điểm … khoản … Điều … Nghị định số …/… ngày … tháng … năm … của Chính phủ."""
    d, mo, y = m["ngay"].split("/")
    parts = []
    if diem:
        parts.append(f"điểm {diem}")
    if khoan:
        parts.append(f"khoản {khoan}")
    parts.append(f"Điều {dieu}")
    loai = m["loai"] or "Nghị định"
    return f"{' '.join(parts)} {loai} số {m['so']} ngày {int(d)} tháng {int(mo)} năm {y} của {m['co_quan']}"


def clean_behaviour(s):
    s = LEAD.sub("", s.strip())
    s = re.sub(r"^một trong (?:những|các) hành vi sau đây:?\s*", "", s, flags=re.I)
    s = re.sub(r"^(?:một trong (?:những|các) )?hành vi\s+", "", s, flags=re.I)
    s = s.strip().rstrip(";:,").strip()
    if len(s) > 2 and s[0].isupper() and s[1].islower():     # "Dùng vũ lực…" → "dùng vũ lực…" (nối vào câu "hành vi: …")
        s = s[0].lower() + s[1:]
    if s and not s.endswith("."):
        s += "."
    return s


def flatten(body):
    """Văn bản Lawgical dạng bảng 1 ô (đoạn cách nhau bằng 2 dấu cách) → mỗi đoạn một dòng."""
    if body.count("\n") > 200:
        return body
    b = body.replace("\\_", "_").replace("**", "")
    b = re.sub(r"(?<!\w)\*(?=\S)|(?<=\S)\*(?!\w)", "", b)
    b = b.replace("|", "\n")
    b = re.sub(r"[ \t]{2,}", "\n", b)
    return b


def parse(text, lo=None, hi=None):
    m = meta_of(text)
    body = flatten(text.split("\n---\n", 2)[-1])
    lines = [l.rstrip() for l in body.split("\n")]
    # gom theo Điều
    arts, cur = [], None
    for l in lines:
        h = re.match(r"^Điều\s+(\d+[a-z]?)\.\s*(.+)$", l)
        if h:
            cur = dict(n=int(h.group(1)) if h.group(1).isdigit() else h.group(1),       # 'Điều 10a' (điều bổ sung) giữ dạng chữ
                       title=h.group(2).strip(), lines=[])
            arts.append(cur)
        elif cur is not None and l.strip():
            cur["lines"].append(l.strip())
    entries = []
    for a in arts:
        so_dieu = int(re.match(r"\d+", str(a["n"])).group(0))
        if (lo and so_dieu < lo) or (hi and so_dieu > hi):
            continue
        # khoản
        khoans, k = [], None
        for l in a["lines"]:
            mk = re.match(r"^(\d+[a-z]?)\.\s+(.*)$", l)
            md = re.match(r"^([a-zđ])\)\s+(.*)$", l)
            if mk:
                k = dict(n=mk.group(1), text=mk.group(2), diems=[])
                khoans.append(k)
            elif md and k is not None:
                k["diems"].append(dict(c=md.group(1), text=md.group(2)))
            elif k is not None:
                (k["diems"][-1] if k["diems"] else k)["text"] += " " + l
        remedy = []
        for k in khoans:
            if re.match(r"^Biện pháp khắc phục hậu quả", k["text"], re.I):
                remedy.append(" ".join([k["text"].split(":", 1)[-1].strip()] + [d["text"] for d in k["diems"]]).strip())
        bosung = " ".join(
            " ".join([k["text"].split(":", 1)[-1].strip()] + [d["text"] for d in k["diems"]]).strip()
            for k in khoans if re.match(r"^Hình thức xử phạt bổ sung", k["text"], re.I))
        for k in khoans:
            if not re.match(r"^(?:Phạt|Cảnh cáo)", k["text"]):
                continue
            mm = MONEY.search(k["text"])
            fine = dict(min=mm.group(1), max=mm.group(2)) if mm else None
            canh_cao = bool(re.match(r"^(?:Phạt )?cảnh cáo", k["text"], re.I))
            base = dict(dieu=a["n"], dieu_ten=a["title"], khoan=k["n"], fine=fine, canh_cao=canh_cao,
                        khac_phuc=" ".join(remedy), bo_sung=bosung, kcap=k["text"][:400])
            nested = (not mm) and k["diems"] and any(MONEY.search(d["text"]) for d in k["diems"])
            if nested:      # "Phạt tiền … theo các mức sau: a) Từ … đến … đối với …"
                lead = re.sub(r"^Phạt(?: cảnh cáo hoặc phạt)?(?: tiền)?\s*(?:đối với\s+)?", "", k["text"]).strip()
                lead = re.sub(r"\s*(?:theo|như)\s+(?:một trong )?(?:các )?(?:mức|hành vi)[^:]*:?\s*$|:\s*$", "", lead).strip()
                for d in k["diems"]:
                    md = MONEY.search(d["text"])
                    if md:
                        rest = re.sub(r"^[\s,:;]*(?:đối với|khi|với)\s+", "", d["text"][md.end():]).strip()
                        if lead and re.match(r"(?:vi phạm|trường hợp|mỗi|trên|dưới|từ|\d)", rest):
                            hv = clean_behaviour(lead).rstrip(".") + " (" + rest.rstrip(" ;.") + ")."
                        else:
                            hv = clean_behaviour(rest or d["text"])
                        fd = dict(min=md.group(1), max=md.group(2))
                    else:
                        hv, fd = clean_behaviour(d["text"]), None
                    e = dict(base, diem=d["c"], hanh_vi=hv, fine=fd)
                    e["quy_dinh"] = cite(m, a["n"], k["n"], d["c"])
                    entries.append(e)
            elif k["diems"]:
                lead_rest = LEAD.sub("", k["text"]).strip()
                frag = (not re.search(r"một trong (?:những|các) hành vi|như sau\s*:?\s*$", lead_rest, re.I)) and len(lead_rest) > 25 \
                    and (all(len(d["text"]) < 60 for d in k["diems"])      # các điểm chỉ là mảnh nội dung của một hành vi
                         or re.search(r"một trong (?:các|những) (?:nội dung|thông tin|trường hợp|yếu tố)", lead_rest, re.I))
                for d in k["diems"]:
                    hv = clean_behaviour(d["text"])
                    if frag:
                        lead_c = re.sub(r"\s*(?:sau đây|như sau)\s*:?\s*$|:\s*$", "", clean_behaviour(k["text"]).rstrip("."))
                        hv = lead_c + ": " + d["text"].strip().rstrip(";:,")
                        hv = hv + ("" if hv.endswith(".") else ".")
                    e = dict(base, diem=d["c"], hanh_vi=hv)
                    e["quy_dinh"] = cite(m, a["n"], k["n"], d["c"])
                    entries.append(e)
            else:
                e = dict(base, diem="", hanh_vi=clean_behaviour(k["text"]))
                e["quy_dinh"] = cite(m, a["n"], k["n"], "")
                entries.append(e)
    return dict(van_ban=m, entries=entries)


# Phạm vi hành vi thuộc thẩm quyền xử phạt của Công an nhân dân theo từng nghị định (không có = lấy toàn bộ)
SCOPE = {
    "87/2026/NĐ-CP": {"chuong": ["II", "III"]},     # Điều 92 khoản 2
    "283/2026/NĐ-CP": {"clause": True},               # Điều 62 khoản 5 (liệt kê điểm, khoản, Điều)
    "90/2026/NĐ-CP": {"clause": True},               # Điều 112 khoản 4 (liệt kê Điều, khoản, điểm)
    "341/2025/NĐ-CP": {"clause": True},   # Điều 51 khoản 4
    "174/2026/NĐ-CP": {"chuong": ["II", "III", "IV", "V", "VI"]},   # Điều 113 khoản 4: toàn bộ hành vi tại Chương II–VI
    "330/2026/NĐ-CP": {"chuong": ["II"]},             # Điều 78 khoản 1 (toàn bộ Chương II)
    "106/2025/NĐ-CP": {"dieu": (6, 28)},              # Điều 37 khoản 2
}


def _chapter_ranges(text):
    """Chương → (Điều đầu, Điều cuối), quét tuần tự từng dòng."""
    body = text.split("\n---\n", 2)[-1]
    cur, first, order = None, {}, []
    for l in body.split("\n"):
        l = l.strip().strip("*").strip()
        mc = re.match(r"^Chương\s+([IVXL]+)\b", l)
        if mc:
            cur = mc.group(1)
            continue
        md = re.match(r"^Điều\s+(\d+)\.", l)
        if md and cur and cur not in first:
            first[cur] = int(md.group(1))
            order.append(cur)
    res = {}
    for i, c in enumerate(order):
        res[c] = (first[c], first[order[i + 1]] - 1 if i + 1 < len(order) else 9999)
    return res

_SCOPE_TOK = re.compile(
    r"(?:các\s+)?điểm\s+([a-zđ](?:\s*,\s*[a-zđ](?![a-zà-ỹ]))*)\s+khoản\s+(\d+)"
    r"|(?:các\s+)?khoản\s+(\d+(?:\s*(?:,|và)\s*\d+)*)"
    r"|Điều\s+(\d+(?:\s*(?:,|và)\s*\d+)*)")


def parse_scope(clause):
    """'điểm a, b khoản 3 Điều 25; khoản 4 Điều 28; các Điều 7, 10; các điểm c, d khoản 2, các khoản 4, 5 Điều 60 …'
    → [(dieu, khoan|None, {điểm}|None)]"""
    rules, pend = [], []
    for m in _SCOPE_TOK.finditer(clause):
        if m.group(1):
            pend.append((m.group(2), set(re.findall(r"[a-zđ]", m.group(1)))))
        elif m.group(3):
            pend += [(n, None) for n in re.findall(r"\d+", m.group(3))]
        else:
            nums = [int(n) for n in re.findall(r"\d+", m.group(4))]
            if pend:
                rules += [(nums[0], k, d) for k, d in pend]
                rules += [(n, None, None) for n in nums[1:]]
            else:
                rules += [(n, None, None) for n in nums]
            pend = []
    return rules

def in_scope(rules, e):
    for dieu, khoan, diems in rules:
        if e["dieu"] != dieu:
            continue
        if khoan is None or (str(e["khoan"]) == khoan and (diems is None or e.get("diem") in diems)):
            return True
    return False


def apply_scope(data, text):
    so = data["van_ban"]["so"]
    cfg = SCOPE.get(so)
    if not cfg:
        return data
    es = data["entries"]
    if cfg.get("dieu"):
        lo, hi = cfg["dieu"]
        keep = [e for e in es if lo <= e["dieu"] <= hi]
    elif cfg.get("chuong"):
        rg = _chapter_ranges(text)
        keep = [e for e in es if any(rg[c][0] <= e["dieu"] <= rg[c][1] for c in cfg["chuong"] if c in rg)]
    else:
        flat = re.sub(r"\s+", " ", text)
        mc = re.search(r"Công an nhân dân có thẩm quyền xử phạt vi phạm hành chính và áp dụng các biện pháp khắc phục hậu quả "
                       r"đối với các hành vi vi phạm hành chính quy định tại (.*?) của Nghị định này theo thẩm quyền", flat)
        if not mc:
            mc = re.search(r"Công an nhân dân có thẩm quyền lập biên bản[^.]*?đối với (?:các )?hành vi vi phạm(?: hành chính)? quy định tại (.*?) (?:của )?Nghị định này", flat)
        if not mc:
            mc = re.search(r"Công an nhân dân có thẩm quyền xử phạt vi phạm hành chính, áp dụng các biện pháp khắc phục hậu quả đối với hành vi vi phạm hành chính quy định tại (.*?) của Nghị định này theo quy định tại Điều \d+", flat)
        rules = parse_scope(mc.group(1)) if mc else []
        keep = [e for e in es if in_scope(rules, e)] if rules else es
    data["van_ban"]["pham_vi"] = "Hành vi thuộc thẩm quyền xử phạt của Công an nhân dân"
    data["entries"] = keep
    return data


def main():
    src = Path(sys.argv[1])
    lo = hi = None
    if len(sys.argv) > 2:
        lo, hi = map(int, sys.argv[2].split("-"))
    text0 = src.read_text(encoding="utf-8")
    data = apply_scope(parse(text0, lo, hi), text0)
    DIR.mkdir(parents=True, exist_ok=True)
    out = DIR / (data["van_ban"]["so"].replace("/", "-") + ".json")
    out.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print("Đã tạo", out, "-", len(data["entries"]), "hành vi")


def _items(s):
    return [x.strip() for x in re.split(r",|\s+và\s+", s) if x.strip()]


def covered(bo_sung, khoan, diem):
    """Hành vi (khoản, điểm) có bị áp dụng hình thức Tước quyền sử dụng giấy phép/GCN có thời hạn hoặc Đình chỉ hoạt động có thời hạn
    theo phần 'hình thức xử phạt bổ sung' của Điều đó không (căn cứ Điều 61 Luật XLVPHC: quyền giải trình)."""
    for clause in re.split(r";\s+(?=[A-ZĐ])", bo_sung or ""):
        if not re.match(r"\s*(Tước quyền sử dụng|Đình chỉ hoạt động)", clause) or re.search(r"không thời hạn", clause, re.I):
            continue
        m = re.search(r"quy định tại\s+(.*?)\s+Điều này", clause)
        if not m:
            if "Điều này" not in clause:
                return True
            continue
        for part in m.group(1).split(";"):
            pm = re.match(r"\s*(?:các\s+)?(?:điểm\s+(.+?)\s+)?(?:các\s+)?khoản\s+(.+?)\s*$", part.strip())
            if not pm:
                continue
            kh = _items(pm.group(2))
            if str(khoan) in kh and (not pm.group(1) or diem in _items(pm.group(1))):
                return True
    return False


_HEAD = re.compile(r"\s+(?:Chương\s+[IVXL]+|Mục\s+\d+)\.?\s+(?=[A-ZÀ-ỸĐ]{2,}\s+[A-ZÀ-ỸĐ]{2,}).*$", re.S)


def clean_clause(s):
    """Bỏ tiêu đề Chương/Mục kế tiếp bị dính vào cuối phần bổ sung, khắc phục của Điều (nếu không sẽ in ra quyết định)."""
    return re.sub(r"(^|;\s+)Biện pháp khắc phục hậu quả\s+(?=Buộc)", r"\1", _HEAD.sub("", s or "").strip())


def load_cu():
    """Luật cũ (data/luat/cu/): chỉ dùng cho vi phạm đã kết thúc trước ngày văn bản mới có hiệu lực; mỗi văn bản có 'tu', 'den' (không gồm ngày 'den')."""
    res = []
    for p in sorted((DIR / "cu").glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if not d["van_ban"].get("den"):
                continue
            for e in d["entries"]:
                e["bo_sung"], e["khac_phuc"] = clean_clause(e.get("bo_sung")), clean_clause(e.get("khac_phuc"))
                e["gt"] = covered(e.get("bo_sung"), e.get("khoan"), e.get("diem")) or bool(e.get("gt_force"))
            res.append(d)
        except Exception as x:
            print(f"[luat] không đọc được {p.name}: {x}")
    return res


def load_all():
    res = []
    for p in sorted(DIR.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            hl = str(d.get("van_ban", {}).get("hieu_luc", "Còn hiệu lực"))
            if hl.startswith("Chưa") or (hl.startswith("Hết hiệu lực") and "một phần" not in hl):   # 'Hết hiệu lực một phần' = đã được sửa đổi; phần sửa đổi đã áp dụng qua patches.py
                print(f"[luat] BỎ QUA {p.name}: văn bản không còn hiệu lực ({d['van_ban'].get('hieu_luc')})")
                continue          # không bao giờ đưa văn bản hết hiệu lực vào thư viện
            ten = str(d.get("van_ban", {}).get("ten", ""))
            if ten.isupper():                       # tên văn bản lấy về dạng chữ in hoa: đưa về chữ thường để in vào phần căn cứ
                d["van_ban"]["ten"] = ten.capitalize()
            for e in d.get("entries", []):
                e["bo_sung"], e["khac_phuc"] = clean_clause(e.get("bo_sung")), clean_clause(e.get("khac_phuc"))
                e["gt"] = covered(e.get("bo_sung"), e.get("khoan"), e.get("diem")) or bool(e.get("gt_force"))
            res.append(d)
        except Exception:
            pass
    return res


if __name__ == "__main__":
    main()
