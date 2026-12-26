# -*- coding: utf-8 -*-
"""Máy chủ cục bộ cho công cụ lập hồ sơ xử phạt VPHC. Chạy: python app.py (hoặc bấm Mo_cong_cu.bat)."""
import subprocess, sys, io, os, json, re, time, threading, webbrowser, socket, traceback, zipfile, shutil
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if sys.stdout and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import core, render, luat, thuvien
import kiem_tham_quyen

TEMPLATES = Path(os.environ["VPHC_TEMPLATES"]) if os.environ.get("VPHC_TEMPLATES") else HERE.parent / "biểu mẫu mới chuẩn"
OUT_ROOT = Path(os.environ["VPHC_OUT"]) if os.environ.get("VPHC_OUT") else HERE.parent / "Hồ sơ đã lập"
DATA = HERE / "data"
CASES = DATA / "cases"
SETTINGS = DATA / "settings.json"
PORTFILE = DATA / "port.txt"
DRAFT = DATA / "nhap_tam.json"
THUVIEN = Path(os.environ["VPHC_LIB"]) if os.environ.get("VPHC_LIB") else HERE.parent / "Thư viện"
TVCACHE = DATA / "thuvien_cache.json"
TRASH = DATA / "thung_rac"
HIST = DATA / "lich_su_ho_so"
TRASH_DAYS = 30


def _snapshot(name, cach=0):
    src = CASES / (name + ".json")
    if not src.exists():
        return
    HIST.mkdir(parents=True, exist_ok=True)
    try:
        if HIST.glob(name + "__*.json"):
            last = max(HIST.glob(name + "__*.json"), key=lambda x: x.stat().st_mtime, default=None)
            if last and (last.read_bytes() == src.read_bytes() or time.time() - last.stat().st_mtime < cach):
                return
    except Exception:
        pass
    shutil.copyfile(str(src), str(HIST / ("%s__%d.json" % (name, int(time.time())))))
    old = sorted(HIST.glob(name + "__*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
    for p in old[15:]:
        p.unlink(missing_ok=True)


def _purge_trash():
    if TRASH.exists():
        for p in TRASH.glob("*.json"):
            if time.time() - p.stat().st_mtime > TRASH_DAYS * 86400:
                p.unlink(missing_ok=True)


DRAFT_DAYS = 3                      # bản nháp tự hết hạn sau 3 ngày
CASES.mkdir(parents=True, exist_ok=True)
OUT_ROOT.mkdir(parents=True, exist_ok=True)
THUVIEN.mkdir(parents=True, exist_ok=True)
if not (THUVIEN / 'ĐỌC TÔI.txt').exists():
    (THUVIEN / 'ĐỌC TÔI.txt').write_text('THƯ VIỆN HỒ SƠ\n\nBỏ vào thư mục này các hồ sơ đã làm trước đây (file Word .docx hoặc hồ sơ lưu .json của công cụ).\nCông cụ tự đọc và học câu từ để gợi ý khi bạn điền (phát hiện vi phạm, kết luận, hồ sơ pháp lý...).\nCông cụ cũng tự học từ thư mục Hồ sơ đã lập và các hồ sơ đã lưu. Dữ liệu chỉ đọc trên máy này.\nThư mục hoặc file có tên bắt đầu bằng dấu _ sẽ bị bỏ qua.\n', encoding='utf-8')

SEED = {
    "defaults": {"dia_danh": "Thành phố Hồ Chí Minh", "cn_quoctich": "Việt Nam", "qd_hieu_luc": "ngày ký",
                 "han_nop_phat": "10", "ma_co_quan": "0090000918", "so_tk_nsnn": "7111.0.1053629",
                 "ma_chuong": "009", "ma_tieu_muc": "4278"},
    "presets": [],
    "history": [],
    "counters": {},
}
LOCK = threading.Lock()
SLOCK = threading.Lock()      # khoá riêng cho file cài đặt


def load_settings():
    if SETTINGS.exists():
        try:
            return json.loads(SETTINGS.read_text(encoding="utf-8"))
        except Exception:
            pass
    return json.loads(json.dumps(SEED))


def save_settings(s):
    SETTINGS.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


def safe_name(s):
    s = re.sub(r'[\\/:*?"<>|]+', " ", s or "").strip(" .")
    return s[:80] or "Hồ sơ mới"


def list_cases():
    out = []
    for p in sorted(CASES.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            v = (d.get("state") or {}).get("values") or {}
            org = v.get("loai_vp") in ("Tổ chức", "Hộ kinh doanh")
            sub = " · ".join(x for x in (v.get("tc_ten") if org else v.get("cn_hoten"), v.get("cn_hoten") if org else v.get("tc_ten")) if x)
            nb = len((d.get("state") or {}).get("behs") or [])
            stt = d.get("state") or {}
            out.append(dict(name=p.stem, title=d.get("title", p.stem), sub=sub, loai=v.get("loai_vp", ""), nbeh=nb,
                            when=time.strftime("%d/%m/%Y %H:%M", time.localtime(p.stat().st_mtime)),
                            status=stt.get("status", ""), tien=sum((b.get("amount") or 0) for b in (stt.get("behs") or [])),
                            ngay=v.get("qd_ngay") or v.get("vphc_ngay") or "", so_bb=v.get("vphc_so", ""), so_qd=v.get("qd_so", ""),
                            hv=[(b.get("quy_dinh") or "") for b in (stt.get("behs") or [])],
                            vphc_ngay=v.get("vphc_ngay", ""), qd_ngay=v.get("qd_ngay", ""), giao=stt.get("giao", ""), cap=stt.get("cap") or 0, gtyc=bool(stt.get("gtYeuCau")), ts=int(p.stat().st_mtime * 1000)))
        except Exception:
            pass
    return out


def read_draft():
    """Bản nháp còn hạn (≤ DRAFT_DAYS ngày) hoặc None; bản quá hạn/hỏng bị xóa."""
    try:
        if not DRAFT.exists():
            return None
        d = json.loads(DRAFT.read_text(encoding="utf-8"))
        if time.time() - d.get("when", 0) > DRAFT_DAYS * 86400:
            DRAFT.unlink(missing_ok=True)
            return None
        d["when_txt"] = time.strftime("%H:%M %d/%m/%Y", time.localtime(d["when"]))
        return d
    except Exception:
        DRAFT.unlink(missing_ok=True)
        return None


WORD = {}          # file Word đang mở có đồng bộ: đường dẫn -> {init, mtime, code}


def open_path(p):
    p = Path(p)
    if OUT_ROOT.resolve() not in p.resolve().parents and p.resolve() != OUT_ROOT.resolve():
        raise ValueError("Đường dẫn không hợp lệ")
    os.startfile(str(p))


import gzip as _gzip
_LIB = {}


def _gz(b):
    return _gzip.compress(b, 5)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        if len(body) > 4096 and "gzip" in (self.headers.get("Accept-Encoding") or "") and not (extra or {}).get("Content-Encoding"):
            body = _gz(body)
            extra = dict(extra or {}, **{"Content-Encoding": "gzip"})
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        try:
            if u.path == "/":
                self._send(200, (HERE / "web" / "index.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
            elif u.path == "/api/hello":
                self._send(200, {"app": "vphc"})
            elif u.path == "/api/meta":
                tpl = core.scan_templates(TEMPLATES)      # quét trước: nhận biểu mẫu thêm rồi mới dựng meta
                m = core.meta()
                for f in m["forms"]:
                    f["status"] = tpl[f["code"]]["status"]
                    f["file"] = tpl[f["code"]]["file"]
                self._send(200, dict(meta=m, settings=load_settings(), cases=list_cases(), css=render.PAGE_CSS,
                                     outRoot=str(OUT_ROOT), draft=read_draft()))
            elif u.path == "/api/library":
                sig = tuple((p.name, p.stat().st_mtime_ns) for p in sorted(luat.DIR.glob("*.json")) + sorted((luat.DIR / "cu").glob("*.json")) + [x for x in (kiem_tham_quyen.GHI, kiem_tham_quyen.MOC) if x.exists()])
                if _LIB.get("sig") != sig:
                    _LIB["sig"] = sig
                    _LIB["gz"] = _gz(json.dumps(dict(docs=luat.load_all(), cu=luat.load_cu(), canh_bao=kiem_tham_quyen.canh_bao()), ensure_ascii=False).encode("utf-8"))
                self._send(200, _LIB["gz"], extra={"Content-Encoding": "gzip"})
            elif u.path == "/download":
                p = Path(unquote(parse_qs(u.query)["path"][0]))
                if OUT_ROOT.resolve() not in p.resolve().parents:
                    return self._send(403, {"error": "forbidden"})
                ct = "application/pdf" if p.suffix == ".pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                self._send(200, p.read_bytes(), ct, {"Content-Disposition": "attachment; filename*=UTF-8''" + __import__("urllib.parse").parse.quote(p.name)})
            else:
                self._send(404, {"error": "not found"})
        except Exception as e:
            traceback.print_exc()
            self._send(500, {"error": str(e)})

    def do_POST(self):
        u = urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        d = json.loads(self.rfile.read(n) or b"{}")
        try:
            r = getattr(self, "api_" + u.path.strip("/").split("/")[-1])(d)
            self._send(200, r)
        except Exception as e:
            traceback.print_exc()
            self._send(500, {"error": str(e)})

    # ---- API
    def api_quit(self, d):
        threading.Timer(0.3, lambda: os._exit(0)).start()
        return {"ok": True}

    def api_preview(self, d):
        with LOCK:
            return core.preview(d["values"], d["codes"], TEMPLATES, d.get("edits"), d.get("strip", True))

    def api_export(self, d):
        title = core.case_folder(d["values"], d["codes"]) or safe_name(d.get("case"))
        folder = OUT_ROOT / title
        with LOCK:
            rep = core.generate(d["values"], d["codes"], TEMPLATES, folder, d.get("edits"), d.get("strip", True), naming=d.get("naming") or None, hide_heads=bool(d.get("hide_heads")))
        try:                                    # tự lưu bản vừa xuất vào Thư viện để công cụ học thêm câu từ
            lib = THUVIEN / title
            lib.mkdir(parents=True, exist_ok=True)
            for it in rep:
                if it.get("ok") and it.get("path"):
                    shutil.copy2(it["path"], lib / Path(it["path"]).name)
            (lib / "dữ liệu.json").write_text(json.dumps({"state": {"values": d["values"]}}, ensure_ascii=False), encoding="utf-8")
        except Exception:
            traceback.print_exc()
        if d.get("zip"):
            z = folder / (title + ".zip")
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
                for it in rep:
                    for k in ("path",):
                        if it.get(k):
                            zf.write(it[k], Path(it[k]).name)
            rep.append(dict(ok=True, code="zip", name="Gói nén (.zip)", file=z.name, path=str(z)))
        # ghi nhớ số văn bản để gợi ý số kế tiếp
        with SLOCK:
            s = load_settings()
            year = str(time.localtime().tm_year)
            for key, code in (("vphc_so", "vphc"), ("xm_so", "xm"), ("lv_so", "lv"), ("qd_so", "qd")):
                m = re.match(r"^\s*(\d+)", str(d["values"].get(key, "")))
                if m:
                    c = s.setdefault("counters", {}).setdefault(code, {})
                    if c.get("year") != year or int(m.group(1)) > c.get("last", 0):
                        c["year"], c["last"] = year, int(m.group(1))
            save_settings(s)
        return dict(folder=str(folder), report=rep)

    # ---- Mở bằng Word có đồng bộ: các chỗ điền là ô nhập Word (có thẻ); người dùng sửa rồi lưu trong Word → công cụ đọc lại, đẩy sang các mẫu khác
    def api_open_word(self, d):
        code = d["codes"][0]
        folder = OUT_ROOT / "_xem tạm bằng Word"
        with LOCK:
            it = core.generate(d["values"], [code], TEMPLATES, folder, d.get("edits"), d.get("strip", True), sdt=True)[0]
        if not it.get("ok"):
            return dict(ok=False, error=it.get("error", "Không tạo được file"))
        p = Path(it["path"])
        WORD[str(p)] = dict(init=it["sdt"], mtime=p.stat().st_mtime, code=code)
        os.startfile(str(p))
        return dict(ok=True, path=str(p), code=code, n=len(it["sdt"]))

    def api_word_poll(self, d):
        """Kiểm tra file Word đang mở: nếu đã lưu lại thì trả về các thông tin người dùng đã sửa/điền."""
        out = []
        for path, s in list(WORD.items()):
            try:
                mt = Path(path).stat().st_mtime
            except OSError:
                WORD.pop(path, None)
                continue
            if mt == s["mtime"]:
                continue
            time.sleep(0.4)                      # Word vừa lưu: chờ ghi xong
            try:
                ch = core.word_changes(path, s["init"])
            except Exception:
                continue                         # file đang bị khóa/ghi dở: thử lại lần sau
            s["mtime"] = mt
            if ch:
                for tag, i in s["init"].items():     # coi giá trị mới là mốc so sánh cho lần lưu kế tiếp
                    if i["key"] in ch:
                        i["text"], i["ph"] = ch[i["key"]], not ch[i["key"]]
                out.append(dict(code=s["code"], changes=ch))
        return dict(updates=out, watching=len(WORD))

    def api_word_push(self, d):
        """Đẩy giá trị vừa nhập ở cột trái vào file Word ĐANG MỞ (qua ô nhập có thẻ), để gợi ý / nhập nhanh / kho vi phạm dùng được cả khi đang ở chế độ Word."""
        vals = d.get("values") or {}
        done = 0
        for path, s in list(WORD.items()):
            m = {tag: vals[i["key"]] for tag, i in s["init"].items() if i["key"] in vals}
            if not m:
                continue
            tmp = Path(os.environ.get("TEMP", ".")) / "vphc_word_push.json"
            tmp.write_text(json.dumps(dict(path=path, map=m), ensure_ascii=False), encoding="utf-8")
            ps = (r"$ErrorActionPreference='Stop';$j=Get-Content -Raw -Encoding UTF8 '%s'|ConvertFrom-Json;"
                  r"$w=[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application');$doc=$null;"
                  r"foreach($d in $w.Documents){if($d.FullName -eq $j.path){$doc=$d}};if(-not $doc){exit 3};$n=0;"
                  r"foreach($cc in $doc.ContentControls){$p=$j.map.PSObject.Properties[$cc.Tag];if($p){$v=[string]$p.Value;"
                  r"if($v -ne ''){$cc.Range.Text=$v}else{try{$cc.Range.Text=''}catch{}};$n++}};Write-Output $n") % str(tmp).replace("'", "''")
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], capture_output=True, text=True, timeout=25)
                if r.returncode == 0:
                    done += int((r.stdout.strip() or "0").splitlines()[-1])
                    for tag, v in m.items():
                        s["init"][tag]["text"], s["init"][tag]["ph"] = v, not v
            except Exception:
                pass
        return dict(ok=True, n=done)

    def api_convert(self, d):
        """Tự chuyển các mẫu .doc cũ sang .docx (cùng tên) bằng Word."""
        import convert
        out = []
        tpl = core.scan_templates(TEMPLATES)
        for code, t in tpl.items():
            if t["status"] != "doc":
                continue
            src = Path(t["path"])
            dst = src.with_suffix(".docx")
            try:
                convert.doc_to_docx(src, dst)
                out.append(dict(code=code, ok=True, file=dst.name))
            except Exception as e:
                out.append(dict(code=code, ok=False, file=src.name, error=str(e)))
        return dict(results=out)

    def api_open(self, d):
        open_path(d["path"])
        return {"ok": True}

    def api_open_root(self, d):
        """Mở thư mục tổng chứa mọi hồ sơ đã xuất."""
        OUT_ROOT.mkdir(parents=True, exist_ok=True)
        os.startfile(str(OUT_ROOT))
        return {"ok": True, "path": str(OUT_ROOT)}

    def api_save_case(self, d):
        CASES.mkdir(parents=True, exist_ok=True)
        cur = safe_name(d["file"]) if d.get("file") else None
        if cur and (CASES / (cur + ".json")).exists():       # hồ sơ đã lưu/đã mở: lưu đè đúng hồ sơ đó
            name = cur
            _snapshot(name, 600 if d.get("auto") else 0)      # giữ bản trước khi ghi đè (nhật ký thay đổi, tối đa 15 bản/hồ sơ)
        else:                                                # hồ sơ mới: không bao giờ ghi đè hồ sơ khác trùng tên
            base = safe_name(d.get("name"))
            name, n = base, 2
            while (CASES / (name + ".json")).exists():
                name = f"{base} ({n})"
                n += 1
        d["data"]["title"] = d.get("name") or name
        tmp = CASES / (name + ".tmp")
        tmp.write_text(json.dumps(d["data"], ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, CASES / (name + ".json"))
        return dict(name=name, file=name, cases=list_cases())

    # ---- bản nháp tự động: giữ hồ sơ đang làm dở để không mất khi tắt máy/mất điện. Xóa sau khi xuất file hoặc khi bỏ nháp.
    def api_save_draft(self, d):
        tmp = DRAFT.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(when=time.time(), title=d.get("title", ""), state=d["state"]), ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, DRAFT)                      # ghi nguyên tử: mất điện giữa chừng cũng không làm hỏng bản nháp cũ
        return {"ok": True}

    def api_clear_draft(self, d):
        DRAFT.unlink(missing_ok=True)
        DRAFT.with_suffix(".tmp").unlink(missing_ok=True)
        return {"ok": True}

    def api_load_case(self, d):
        return json.loads((CASES / (safe_name(d["name"]) + ".json")).read_text(encoding="utf-8"))

    def api_delete_case(self, d):                            # không xóa hẳn: chuyển vào thùng rác 30 ngày
        n = safe_name(d["name"])
        src = CASES / (n + ".json")
        if src.exists():
            TRASH.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(TRASH / ("%s__%d.json" % (n, int(time.time())))))
        return dict(cases=list_cases())

    def api_list_trash(self, d):
        _purge_trash()
        out = []
        for p in sorted(TRASH.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True) if TRASH.exists() else []:
            nm, _, ts = p.stem.rpartition("__")
            try:
                dd = json.loads(p.read_text(encoding="utf-8"))
                v = (dd.get("state") or {}).get("values") or {}
                out.append(dict(file=p.stem, name=nm, title=dd.get("title", nm), sub=v.get("tc_ten") or v.get("cn_hoten") or "", del_=int(ts) * 1000 if ts.isdigit() else 0))
            except Exception:
                pass
        return dict(items=out)

    def api_restore_trash(self, d):
        p = TRASH / (safe_name(d["file"]) + ".json")
        if not p.exists():
            raise ValueError("Không còn trong thùng rác")
        nm = p.stem.rpartition("__")[0] or p.stem
        name, n = nm, 2
        while (CASES / (name + ".json")).exists():
            name = "%s (%d)" % (nm, n)
            n += 1
        CASES.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(CASES / (name + ".json")))
        return dict(name=name, cases=list_cases())

    def api_purge_trash(self, d):
        (TRASH / (safe_name(d["file"]) + ".json")).unlink(missing_ok=True)
        return {"ok": True}

    def api_case_versions(self, d):
        out = []
        for p in sorted(HIST.glob(safe_name(d["name"]) + "__*.json"), reverse=True) if HIST.exists() else []:
            ts = p.stem.rpartition("__")[2]
            out.append(dict(file=p.stem, ts=int(ts) * 1000 if ts.isdigit() else 0))
        return dict(items=out)

    def api_restore_version(self, d):                        # khôi phục: bản hiện tại cũng được giữ lại trước khi thay
        p = HIST / (safe_name(d["file"]) + ".json")
        name = safe_name(d["name"])
        if not p.exists():
            raise ValueError("Không tìm thấy bản cũ")
        _snapshot(name)
        shutil.copyfile(str(p), str(CASES / (name + ".json")))
        return dict(name=name, cases=list_cases())

    def api_phrases(self, d):
        if d.get("open"):
            os.startfile(str(THUVIEN))
        with LOCK:
            try:
                cache = json.loads(TVCACHE.read_text(encoding="utf-8")) if TVCACHE.exists() else {}
            except Exception:
                cache = {}
            if d.get("reset"):
                cache = {}
            lib, cache = thuvien.scan([THUVIEN, CASES], cache)
            TVCACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        return dict(lib=lib, files=len(cache), phrases=sum(len(v) for v in lib.values()), folder=str(THUVIEN))

    def api_settings(self, d):
        with SLOCK:
            s = load_settings()
            s.update({k: v for k, v in d.items() if k in ("defaults", "presets", "history", "recent", "hidden", "pairs", "naming", "kho", "to", "hide_heads", "lib", "abbr", "diaban", "nghi")})
            save_settings(s)
        return s


def free_port(start=8765):
    for p in range(start, start + 30):
        with socket.socket() as s:          # thử bind (tức thì); connect_ex trên Windows mất ~2 giây mỗi cổng đóng
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                pass
    raise RuntimeError("Không tìm được cổng trống")


def find_running():
    """Nếu công cụ đang chạy sẵn (lần mở trước) thì dùng lại, không mở bản thứ hai."""
    import urllib.request
    try:                                   # chỉ hỏi đúng cổng đã ghi lần trước (trước đây dò 30 cổng nên khởi động chậm)
        p = int(PORTFILE.read_text().strip())
        with urllib.request.urlopen(f"http://127.0.0.1:{p}/api/hello", timeout=0.5) as r:
            if json.loads(r.read()).get("app") == "vphc":
                return p
    except Exception:
        pass
    return None


def reset_session():
    """Phiên làm việc mới: xoá bộ đếm số văn bản của phiên trước (hồ sơ đã lưu & mặc định ★ vẫn giữ)."""
    s = load_settings()
    if s.get("counters") or s.get("defaults"):
        s["counters"] = {}
        s["defaults"] = {}          # giá trị mặc định ★ cũng xoá: chỉ giữ lại các hành vi đã dùng (history)
        save_settings(s)
    old = [h for h in s.get("history", []) if any(k in (h.get("quy_dinh") or "") for k in luat.SUPERSEDED)]
    if old:                       # bỏ hành vi dẫn chiếu nghị định đã hết hiệu lực/được thay thế: chỉ giữ căn cứ pháp lý hiện hành
        s["history"] = [h for h in s["history"] if h not in old]
        save_settings(s)
    if "history" not in s:        # chuyển "bộ hành vi" cũ sang danh sách hành vi đã dùng (dạng trích dẫn)
        s["history"] = [dict(hanh_vi=p["values"].get("hanh_vi", ""), quy_dinh=p["values"].get("quy_dinh", ""),
                             hinh_thuc_chinh=p["values"].get("hinh_thuc_chinh", ""), muc_phat=p["values"].get("muc_phat", ""),
                             muc_phat_chu=p["values"].get("muc_phat_chu", ""), count=0, last=0)
                        for p in s.get("presets", [])
                        if p.get("values", {}).get("hanh_vi") and p["values"].get("quy_dinh")
                        and not p["values"]["quy_dinh"].startswith("Khoản")]   # mẫu cũ ghi sai thể thức: bỏ, dùng thư viện
        s["presets"] = []
        save_settings(s)


def main():
    running = find_running()
    if running and not os.environ.get("VPHC_FORCE_NEW"):
        print("Công cụ đang chạy sẵn - mở lại trang.")
        webbrowser.open(f"http://127.0.0.1:{running}/")
        return
    reset_session()
    port = free_port()
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    url = f"http://127.0.0.1:{port}/"
    PORTFILE.write_text(str(port))
    print("Công cụ lập hồ sơ xử phạt VPHC đang chạy tại", url)
    print("KHÔNG đóng cửa sổ đen này khi đang làm việc. Muốn tắt: bấm nút ⏻ trong công cụ.")
    if not os.environ.get("VPHC_NO_BROWSER"):
        threading.Timer(0.2, lambda: webbrowser.open(url)).start()
    srv.serve_forever()


if __name__ == "__main__":
    main()
