# -*- coding: utf-8 -*-
"""Áp dụng gói CapNhat_*.zip lên bản cài (chạy qua Cap_nhat.bat). Không đụng dữ liệu người dùng."""
import sys, json, shutil, zipfile, datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
KEEP = {"settings.json", "nhap_tam.json", "port.txt"}      # dữ liệu máy này: không ghi đè


def find_zip(arg):
    if arg:
        return Path(arg)
    c = sorted(ROOT.glob("CapNhat_*.zip"), key=lambda p: p.stat().st_mtime)
    return c[-1] if c else None


def ver(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main():
    zp = find_zip(sys.argv[1] if len(sys.argv) > 1 else "")
    if not zp or not zp.exists():
        print("Không thấy file CapNhat_xxxx.zip. Hãy chép file vào cùng thư mục với Cap_nhat.bat rồi chạy lại.")
        return 1
    old = ver(HERE / "version.json")
    with zipfile.ZipFile(zp) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        top = {n.split("/")[0] for n in names}
        if HERE.name not in top:
            print("File này không phải gói cập nhật của công cụ:", zp.name)
            return 1
        bak = ROOT / "Sao lưu trước cập nhật" / datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        n_ok = 0
        for n in names:
            if n.split("/")[-1] in KEEP or "/cases/" in n or n.startswith(HERE.name + "/data/") and "/luat/" not in n:
                continue
            dst = ROOT / n
            if dst.exists():
                b = bak / n
                b.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dst, b)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with z.open(n) as s, open(dst, "wb") as o:
                shutil.copyfileobj(s, o)
            n_ok += 1
    new = ver(HERE / "version.json")
    print(f"Đã cập nhật {n_ok} file. Phiên bản: {old.get('phien_ban', '(chưa rõ)')} → {new.get('phien_ban', '?')}")
    for k, v in (new.get("luat") or {}).items():
        print("  luật", k, "- cập nhật", v)
    print("Bản cũ được lưu tại:", bak)
    print("Hãy mở lại công cụ (Mo_cong_cu.bat).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
