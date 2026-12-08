# -*- coding: utf-8 -*-
"""Đóng gói công cụ để chép sang máy khác (chạy trên máy chính).
   python dong_goi.py            → tạo 2 file trong thư mục 'Gói chia sẻ':
       Cong_cu_VPHC_<ngày>.zip   bản cài đầy đủ, giải nén là chạy (kèm Python di động, KHÔNG có dữ liệu vụ việc)
       CapNhat_<ngày>.zip        gói cập nhật nhỏ (mã chương trình, biểu mẫu, thư viện luật) cho máy đã cài
   Cần sẵn thư mục runtime_src\\ gồm python\\ (Python embeddable) và pkgs\\ (python-docx, lxml) - xem HUONG_DAN."""
import sys, json, zipfile, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TPL = ROOT / "biểu mẫu mới chuẩn"
OUTD = ROOT / "Gói chia sẻ"
RT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "runtime_src"
TOOL = HERE.name
TPLN = TPL.name

HUONG_DAN = """CÔNG CỤ LẬP HỒ SƠ XỬ PHẠT VPHC
================================
CÀI ĐẶT (làm 1 lần):
  1. Giải nén file zip vào một thư mục bất kỳ (ví dụ D:\\VPHC). Không chạy trực tiếp trong file zip.
  2. Bấm đúp  Mo_cong_cu.bat  để mở công cụ (trình duyệt tự bật). Không cần cài Python.
  3. Hồ sơ xuất ra nằm trong thư mục  Hồ sơ đã lập.

CẬP NHẬT (khi nhận được file CapNhat_xxxx.zip):
  1. Tắt công cụ (đóng cửa sổ đen).
  2. Chép file CapNhat_xxxx.zip vào CÙNG thư mục với Mo_cong_cu.bat.
  3. Bấm đúp  Cap_nhat.bat  → chờ báo "Đã cập nhật". Mở lại công cụ.
  Cập nhật chỉ thay mã chương trình, biểu mẫu và thư viện luật; KHÔNG xóa lịch sử "Hay dùng", bản nháp hay hồ sơ đã lập.

LƯU Ý: dữ liệu vụ việc là thông tin cá nhân - không gửi qua ứng dụng bên ngoài khi không cần thiết.
"""

BAT_RUN = """@echo off
chcp 65001 >nul
title Cong cu lap ho so xu phat VPHC
cd /d "%~dp0"
"%~dp0runtime\\python\\python.exe" -I "%~dp0{tool}\\app.py"
if errorlevel 1 pause
"""

BAT_UPD = """@echo off
chcp 65001 >nul
title Cap nhat cong cu VPHC
cd /d "%~dp0"
"%~dp0runtime\\python\\python.exe" -I "%~dp0{tool}\\cap_nhat.py" "%~1"
pause
"""


def code_files():
    """Mã chương trình + giao diện + thư viện luật (không gồm dữ liệu vụ việc, nguồn, bản nháp, lịch sử)."""
    for p in sorted(HERE.glob("*.py")):
        if p.name != "dong_goi.py":
            yield p
    for p in sorted((HERE / "web").rglob("*")):
        if p.is_file():
            yield p
    for p in sorted((HERE / "data" / "luat").glob("*.json")):
        yield p
    for p in sorted(TPL.rglob("*")):
        if p.is_file() and not p.name.startswith("~$"):
            yield p
    p = HERE / "version.json"
    if p.exists():
        yield p


def make_version(stamp):
    luat = {}
    for p in sorted((HERE / "data" / "luat").glob("*.json")):
        try:
            vb = json.loads(p.read_text(encoding="utf-8"))["van_ban"]
            luat[vb.get("so", p.stem)] = vb.get("cap_nhat", "")
        except Exception:
            pass
    v = {"phien_ban": stamp, "tao_luc": datetime.datetime.now().strftime("%d/%m/%Y %H:%M"), "luat": luat}
    (HERE / "version.json").write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding="utf-8")
    return v


def arc(p):
    return p.relative_to(ROOT).as_posix()


def main():
    stamp = datetime.date.today().strftime("%Y.%m.%d")
    tag = datetime.date.today().strftime("%Y%m%d")
    v = make_version(stamp)
    OUTD.mkdir(exist_ok=True)
    upd = OUTD / f"CapNhat_{tag}.zip"
    full = OUTD / f"Cong_cu_VPHC_{tag}.zip"
    files = list(code_files())
    with zipfile.ZipFile(upd, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, arc(p))
    if not (RT / "python" / "python.exe").exists():
        print("Chưa có runtime_src\\python - chỉ tạo gói cập nhật:", upd)
        return
    with zipfile.ZipFile(full, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, arc(p))
        for p in sorted(RT.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                z.write(p, "runtime/" + p.relative_to(RT).as_posix())
        z.writestr("Mo_cong_cu.bat", BAT_RUN.format(tool=TOOL).replace("\n", "\r\n"))
        z.writestr("Cap_nhat.bat", BAT_UPD.format(tool=TOOL).replace("\n", "\r\n"))
        z.writestr("HUONG_DAN.txt", ("\ufeff" + HUONG_DAN).replace("\n", "\r\n"))
        z.writestr("Hồ sơ đã lập/.gitkeep", "")
        z.writestr(f"{TOOL}/data/.gitkeep", "")
    print("Phiên bản", v["phien_ban"])
    print("Bản cài đầy đủ :", full, f"{full.stat().st_size/1048576:.1f} MB")
    print("Gói cập nhật   :", upd, f"{upd.stat().st_size/1048576:.1f} MB")


if __name__ == "__main__":
    main()
