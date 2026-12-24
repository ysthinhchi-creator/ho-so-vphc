# -*- coding: utf-8 -*-
"""
Khai báo: (1) danh sách thông tin cần nhập  (2) vị trí điền của từng thông tin trong từng biểu mẫu.

Mã biểu mẫu:
  vphc = Biên bản VPHC (NĐ 190)            xm  = Biên bản xác minh tình tiết (NĐ 190)
  lv   = Biên bản làm việc (NĐ 118)
  qd2  = Quyết định XPVPHC (NĐ 68-2025)
  tb1  = Thông báo kết quả xử lý VPHC      tb2 = Thông báo kết quả kiểm tra cơ sở      tb3 = Thông báo chấn chỉnh
"""

# Cách nhận diện biểu mẫu theo tên file (không phân biệt hoa/thường)
FORM_BY_FILENAME = [
    ("(đk5a)", "dk5a"),
    ("(bb01)", "vphc"),
    ("(bb02)", "lv"),
    ("(bb05)", "xm"),
    ("(qđ02)", "qd2"),
    ("biên bản vi phạm hành chính", "vphc"),
    ("quyết định xử phạt vphc", "qd2"),
    ("biên bản vphc", "vphc"),
    ("xác minh", "xm"),
    ("làm việc", "lv"),
    ("quyết định xpvphc", "qd2"),
    ("thông báo xử phạt", "tb1"),
    ("kết quả xử phạt", "tb1"),
    ("kết quả xử lý", "tb1"),
    ("kết quả kiểm tra", "tb2"),
    ("kiểm tra về phường", "tb2"),
    ("chấn chỉnh", "tb3"),
]

ALL = ("vphc", "xm", "lv", "qd2")

# ------------------------------------------------------------------ THÔNG TIN CẦN NHẬP
G9 = "9. Biên bản kiểm tra cơ sở (ĐK5a)"
# (khoá, nhóm, tên hiển thị, kiểu, ghi chú/giá trị mặc định)
# kiểu: text | date | time | choice:<a>|<b>
FIELDS = [
    # --- chọn loại
    ("loai_vp", "0. Loại đối tượng vi phạm", "Đối tượng vi phạm là", "choice:Cá nhân|Tổ chức|Hộ kinh doanh",
     "Chọn để các cụm '<ông (bà)/tổ chức>(*)' trong mẫu tự chọn đúng. Hộ kinh doanh: điền ở mục Tổ chức, mức phạt như cá nhân. Bỏ trống = giữ nguyên."),

    # --- cá nhân vi phạm
    ("cn_hoten", "1. Cá nhân vi phạm", "Họ và tên", "text", ""),
    ("cn_gioitinh", "1. Cá nhân vi phạm", "Giới tính", "choice:Nam|Nữ", ""),
    ("cn_ngaysinh", "1. Cá nhân vi phạm", "Ngày, tháng, năm sinh", "date", "dd/mm/yyyy"),
    ("cn_quoctich", "1. Cá nhân vi phạm", "Quốc tịch", "text", "VD: Việt Nam"),
    ("cn_nghenghiep", "1. Cá nhân vi phạm", "Nghề nghiệp", "text", ""),
    ("cn_noio", "1. Cá nhân vi phạm", "Nơi ở hiện tại", "text", ""),
    ("cn_cccd", "1. Cá nhân vi phạm", "Số định danh cá nhân/CMND/Hộ chiếu", "text", "Nhập dạng văn bản để không mất số 0 đầu"),
    ("cn_ngaycap", "1. Cá nhân vi phạm", "Ngày cấp", "date", "dd/mm/yyyy"),
    ("cn_noicap", "1. Cá nhân vi phạm", "Nơi cấp", "text", ""),

    # --- tổ chức vi phạm
    ("tc_ten", "2. Tổ chức vi phạm", "Tên tổ chức / hộ kinh doanh", "text", ""),
    ("tc_diachi", "2. Tổ chức vi phạm", "Địa chỉ trụ sở chính", "text", ""),
    ("tc_msdn", "2. Tổ chức vi phạm", "Mã số doanh nghiệp", "text", ""),
    ("tc_giayphep", "2. Tổ chức vi phạm", "Số GCN đăng ký đầu tư/doanh nghiệp/hộ kinh doanh hoặc GP thành lập", "text", ""),
    ("tc_ngaycap", "2. Tổ chức vi phạm", "Ngày cấp (GCN/GP)", "date", "dd/mm/yyyy"),
    ("tc_noicap", "2. Tổ chức vi phạm", "Nơi cấp (GCN/GP)", "text", ""),
    ("tc_gcn_thaydoi", "2. Tổ chức vi phạm", "Nội dung thay đổi GCN (nếu có)", "text",
     "Điền tự do, bỏ trống nếu không thay đổi. VD: đăng ký thay đổi lần thứ 3 ngày 05/06/2024, do Phòng ĐKKD Sở Tài chính cấp"),
    ("tc_thaydoi_lan", "2. Tổ chức vi phạm", "Đăng ký thay đổi lần thứ (nếu có)", "text", "VD: 1 (bỏ trống nếu chưa thay đổi)"),
    ("tc_thaydoi_ngay", "2. Tổ chức vi phạm", "Ngày đăng ký thay đổi", "date", "dd/mm/yyyy"),
    ("tc_thaydoi_lan2", "2. Tổ chức vi phạm", "Thay đổi ĐKKD lần 2: lần thứ", "text", "VD: 2"),
    ("tc_thaydoi_ngay2", "2. Tổ chức vi phạm", "Thay đổi ĐKKD lần 2: ngày", "date", "dd/mm/yyyy"),
    ("tc_thaydoi_lan3", "2. Tổ chức vi phạm", "Thay đổi ĐKKD lần 3: lần thứ", "text", "VD: 3"),
    ("tc_thaydoi_ngay3", "2. Tổ chức vi phạm", "Thay đổi ĐKKD lần 3: ngày", "date", "dd/mm/yyyy"),
    ("tc_daidien", "2. Tổ chức vi phạm", "Người đại diện theo pháp luật / chủ hộ kinh doanh", "text", ""),
    ("tc_daidien_gt", "2. Tổ chức vi phạm", "Giới tính người đại diện", "choice:Nam|Nữ", ""),
    ("tc_chucdanh", "2. Tổ chức vi phạm", "Chức danh người đại diện", "text", ""),
    ("tc_uyquyen", "2. Tổ chức vi phạm", "Người đại diện theo ủy quyền", "text", "Biên bản VPHC, biên bản làm việc"),
    ("tc_uyquyen_gt", "2. Tổ chức vi phạm", "Giới tính người đại diện theo ủy quyền", "choice:Nam|Nữ", ""),
("tc_uyquyen_chucdanh", "2. Tổ chức vi phạm", "Chức danh người đại diện theo ủy quyền", "text", ""),

    # --- người lập biên bản
    ("nlap_hoten", "3. Người có thẩm quyền lập biên bản", "Họ và tên", "text", ""),
    ("nlap_chucvu", "3. Người có thẩm quyền lập biên bản", "Chức vụ", "text", ""),

    # --- người chứng kiến / phiên dịch / cung cấp thông tin
    ("dcq_hoten", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Đại diện chính quyền - Họ và tên", "text", "BB VPHC"),
    ("dcq_chucvu", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Đại diện chính quyền - Chức vụ", "text", ""),
    ("ccto_hoten", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Đại diện tổ chức cung cấp thông tin - Họ và tên", "text", "BB xác minh"),
    ("ccto_chucvu", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Đại diện tổ chức cung cấp thông tin - Chức vụ", "text", ""),
    ("ccto_coquan", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Tổ chức cung cấp thông tin", "text", ""),
    ("ck_hoten", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người chứng kiến - Họ và tên", "text", "BB VPHC, BB làm việc"),
    ("ck_nghenghiep", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người chứng kiến - Nghề nghiệp", "text", ""),
    ("ck_diachi", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người chứng kiến - Địa chỉ", "text", ""),
    ("pd_hoten", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người phiên dịch - Họ và tên", "text", "BB VPHC"),
    ("pd_nghenghiep", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người phiên dịch - Nghề nghiệp", "text", ""),
    ("pd_diachi", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người phiên dịch - Địa chỉ", "text", ""),
    ("cc_hoten", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người cung cấp thông tin xác minh - Họ và tên", "text", "BB xác minh"),
    ("cc_nghenghiep", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người cung cấp thông tin xác minh - Nghề nghiệp", "text", ""),
    ("cc_diachi", "4. Người chứng kiến, phiên dịch, cung cấp thông tin", "Người cung cấp thông tin xác minh - Địa chỉ", "text", ""),

    # --- nội dung vụ việc
    ("y_kien_vp", "5. Nội dung vụ việc", "Ý kiến trình bày của người vi phạm", "text", "BB VPHC, BB xác minh"),
    ("y_kien_thiet_hai", "5. Nội dung vụ việc", "Ý kiến trình bày của người bị thiệt hại", "text", "BB VPHC, xác minh, làm việc"),
    ("y_kien_ck", "5. Nội dung vụ việc", "Ý kiến của người chứng kiến / đại diện chính quyền", "text", "BB VPHC, BB làm việc"),
    ("hanh_vi", "5. Nội dung vụ việc", "Hành vi vi phạm hành chính", "text", "Mô tả cụ thể hành vi"),
    ("quy_dinh", "5. Nội dung vụ việc", "Quy định tại (điểm, khoản, điều, nghị định)", "text", ""),
    ("dia_diem_vp", "5. Nội dung vụ việc", "Địa điểm xảy ra vi phạm/vụ việc", "text", ""),
    ("thoi_gian_vp", "5. Nội dung vụ việc", "Thời gian xảy ra vụ việc", "text", "BB làm việc"),
    ("nguoi_thiet_hai", "5. Nội dung vụ việc", "Cá nhân/tổ chức bị thiệt hại", "text", ""),
    ("dd_thiet_hai", "5. Nội dung vụ việc", "Đại diện tổ chức bị thiệt hại (người ký)", "text", "Chỉ khi bên bị thiệt hại là tổ chức"),
    ("thiet_hai_muc_do", "5. Nội dung vụ việc", "Tính chất, mức độ thiệt hại", "text", "BB xác minh"),
    ("tinh_tiet_giam_nhe", "5. Nội dung vụ việc", "Tình tiết giảm nhẹ", "text", "BB xác minh, Quyết định"),
    ("tinh_tiet_tang_nang", "5. Nội dung vụ việc", "Tình tiết tăng nặng", "text", "BB xác minh, Quyết định"),
    ("bien_phap_ngan_chan", "5. Nội dung vụ việc", "Biện pháp ngăn chặn đã áp dụng", "text", "BB VPHC"),
    ("co_quan_xu_phat", "5. Nội dung vụ việc", "Chức danh + cơ quan của người có thẩm quyền xử phạt", "text", "BB VPHC (mục giải trình)"),
    ("can_cu_lap_bb", "5. Nội dung vụ việc", "Căn cứ lập biên bản VPHC", "text", "BB VPHC"),
    ("can_cu_xm", "5. Nội dung vụ việc", "Căn cứ lập biên bản xác minh", "text", "BB xác minh"),
    ("dia_diem_lap", "5. Nội dung vụ việc", "Địa điểm lập biên bản", "text", "BB VPHC, BB làm việc"),
    ("vphc_linhvuc", "5. Nội dung vụ việc", "Lĩnh vực quản lý nhà nước (BB VPHC)", "text", "VD: an ninh, trật tự"),
    ("vphc_ly_do_lap", "5. Nội dung vụ việc", "Lý do lập biên bản tại trụ sở/địa điểm khác", "text", "BB VPHC"),
    ("vphc_noi_lap", "5. Nội dung vụ việc", "Nơi lập biên bản (BB VPHC)", "choice:trụ sở cơ quan|địa điểm khác", "BB VPHC"),
    ("vphc_dd_lamviec", "5. Nội dung vụ việc", "Địa điểm làm việc (BB VPHC)", "text", "BB VPHC"),
    ("pt_nhan_dientu", "5. Nội dung vụ việc", "Phương thức nhận điện tử", "text", "BB VPHC; VD: email, VNeID"),
    ("ly_do_khong_ky", "5. Nội dung vụ việc", "Lý do không ký biên bản", "text", "BB VPHC, BB làm việc"),
    ("y_kien_cc", "5. Nội dung vụ việc", "Ý kiến của người cung cấp thông tin", "text", "BB xác minh"),
    ("tang_vat_giam_dinh", "5. Nội dung vụ việc", "Tang vật, phương tiện trưng cầu giám định", "text", "BB xác minh"),
    ("xm_tinh_tiet_khac", "5. Nội dung vụ việc", "Tình tiết xác minh khác", "text", "BB xác minh"),
    ("lv_dien_bien", "5. Nội dung vụ việc", "Diễn biến vụ việc", "text", "BB làm việc"),
    ("lv_hien_truong", "5. Nội dung vụ việc", "Hiện trường", "text", "BB làm việc"),
    ("lv_loi_khai", "5. Nội dung vụ việc", "Lời khai của người có liên quan", "text", "BB làm việc"),
    ("lv_bien_phap", "5. Nội dung vụ việc", "Biện pháp xử lý, ngăn chặn hậu quả", "text", "BB làm việc"),
    ("lv_tang_vat", "5. Nội dung vụ việc", "Tang vật, phương tiện liên quan", "text", "BB làm việc"),
    ("qd_trach_nhiem", "7. Quyết định xử phạt", "Trách nhiệm, thủ tục thực hiện biện pháp khắc phục", "text", "Quyết định"),
    ("qd_kinh_phi", "7. Quyết định xử phạt", "Kinh phí khắc phục phải hoàn trả (bằng số)", "text", "Quyết định"),
    ("qd_kinh_phi_chu", "7. Quyết định xử phạt", "Kinh phí khắc phục phải hoàn trả (bằng chữ)", "text", "Quyết định"),
    ("qd_co_quan_khac_phuc", "7. Quyết định xử phạt", "Cơ quan đã thực hiện biện pháp khắc phục", "text", "Quyết định"),

    # --- số, ngày, giờ của từng văn bản
    ("vphc_so", "6. Số - ngày - giờ các văn bản", "Biên bản VPHC: số (chỉ phần số)", "text", "VD: 15  →  Số: 15/BB-VPHC"),
    ("vphc_ngay", "6. Số - ngày - giờ các văn bản", "Biên bản VPHC: ngày lập", "date", "dd/mm/yyyy"),
    ("vphc_gio", "6. Số - ngày - giờ các văn bản", "Biên bản VPHC: giờ bắt đầu", "time", "hh:mm"),
    ("vphc_gio_xong", "6. Số - ngày - giờ các văn bản", "Biên bản VPHC: giờ lập xong", "time", "hh:mm"),
    ("xm_so", "6. Số - ngày - giờ các văn bản", "Biên bản xác minh: số", "text", ""),
    ("xm_ngay", "6. Số - ngày - giờ các văn bản", "Biên bản xác minh: ngày lập", "date", ""),
    ("lv_so", "6. Số - ngày - giờ các văn bản", "Biên bản làm việc: số", "text", ""),
    ("lv_ngay", "6. Số - ngày - giờ các văn bản", "Biên bản làm việc: ngày lập", "date", ""),
    ("lv_gio", "6. Số - ngày - giờ các văn bản", "Biên bản làm việc: giờ bắt đầu", "time", ""),
    ("lv_gio_xong", "6. Số - ngày - giờ các văn bản", "Biên bản làm việc: giờ lập xong", "time", ""),
    ("hen_gio", "6. Số - ngày - giờ các văn bản", "BB VPHC: hẹn có mặt làm việc - giờ", "time", "hh:mm"),
    ("hen_ngay", "6. Số - ngày - giờ các văn bản", "BB VPHC: hẹn có mặt làm việc - ngày", "date", "dd/mm/yyyy"),
    ("vphc_giao_gio", "6. Số - ngày - giờ các văn bản", "BB VPHC: giao biên bản trực tiếp - giờ", "time", "hh:mm"),
    ("vphc_giao_ngay", "6. Số - ngày - giờ các văn bản", "BB VPHC: giao biên bản trực tiếp - ngày", "date", "dd/mm/yyyy"),
    ("lv_giao_gio", "6. Số - ngày - giờ các văn bản", "BB làm việc: giao biên bản trực tiếp - giờ", "time", "hh:mm"),
    ("lv_giao_ngay", "6. Số - ngày - giờ các văn bản", "BB làm việc: giao biên bản trực tiếp - ngày", "date", "dd/mm/yyyy"),
    ("qd_giao_gio", "6. Số - ngày - giờ các văn bản", "Quyết định: giao trực tiếp - giờ", "time", "hh:mm"),
    ("qd_giao_ngay", "6. Số - ngày - giờ các văn bản", "Quyết định: giao trực tiếp - ngày", "date", "dd/mm/yyyy"),
    ("bb_so_to","6. Số - ngày - giờ các văn bản", "Biên bản gồm … tờ", "text", "VD: 2"),
    ("bb_so_ban", "6. Số - ngày - giờ các văn bản", "Lập thành … bản", "text", "VD: 2"),
    ("qd_so", "6. Số - ngày - giờ các văn bản", "Quyết định xử phạt: số", "text", ""),
    ("qd_ngay", "6. Số - ngày - giờ các văn bản", "Quyết định xử phạt: ngày ký", "date", ""),
    ("dia_danh", "6. Số - ngày - giờ các văn bản", "Địa danh (dòng ngày tháng của Quyết định)", "text", "Thành phố Hồ Chí Minh"),
    ("gttt_so", "6. Số - ngày - giờ các văn bản", "Biên bản giải trình trực tiếp: số", "text", "Căn cứ trong Quyết định"),
    ("gttt_ngay", "6. Số - ngày - giờ các văn bản", "Biên bản giải trình trực tiếp: ngày", "date", ""),
    ("gqxp_so", "6. Số - ngày - giờ các văn bản", "Quyết định giao quyền xử phạt: số", "text", "Căn cứ trong Quyết định"),
    ("gqxp_ngay", "6. Số - ngày - giờ các văn bản", "Quyết định giao quyền xử phạt: ngày", "date", ""),

    # --- quyết định xử phạt
    ("tb_doituong", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Thông báo: mức phạt ghi cho", "choice:tổ chức|cá nhân|hộ kinh doanh", "Bỏ trống = theo loại đối tượng vi phạm"),
    ("tb_vipham", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Thông báo: đoạn hành vi - quy định - mức phạt", "text", "Bỏ trống = tự viết theo hành vi và mức phạt đã chọn."),
    ("qd_thamquyen", "7. Quyết định xử phạt", "Chức danh + tên cơ quan ra quyết định", "text", "Dòng 'THẨM QUYỀN BAN HÀNH' (QĐ-XPVPHC)"),
    ("qd_can_cu_nghidinh", "7. Quyết định xử phạt", "Căn cứ: nghị định quy định xử phạt lĩnh vực cụ thể", "text", "Căn cứ (4) trong QĐ-XPVPHC"),
    ("qd_can_cu_khac", "7. Quyết định xử phạt", "Căn cứ khác (nếu có)", "text", "Căn cứ (5) trong QĐ-XPVPHC"),
    ("hinh_thuc_chinh", "7. Quyết định xử phạt", "Hình thức xử phạt chính", "text", "Cảnh cáo / Phạt tiền / ..."),
    ("muc_phat", "7. Quyết định xử phạt", "Mức tiền phạt (bằng số)", "text", "VD: 400.000 đồng"),
    ("muc_phat_chu", "7. Quyết định xử phạt", "Mức tiền phạt (bằng chữ)", "text", "VD: bốn trăm nghìn đồng"),
    ("phat_bo_sung", "7. Quyết định xử phạt", "Hình thức xử phạt bổ sung", "text", ""),
    ("phat_bo_sung_cu_the", "7. Quyết định xử phạt", "Hình thức xử phạt bổ sung - cụ thể", "text", ""),
    ("khac_phuc", "7. Quyết định xử phạt", "Biện pháp khắc phục hậu quả", "text", ""),
    ("khac_phuc_cu_the", "7. Quyết định xử phạt", "Biện pháp khắc phục hậu quả - cụ thể", "text", ""),
    ("khac_phuc_han", "7. Quyết định xử phạt", "Thời hạn khắc phục (số ngày)", "text", "VD: 10"),
    ("qd_hieu_luc", "7. Quyết định xử phạt", "Quyết định có hiệu lực kể từ", "text", "VD: ngày ký"),
    ("kho_bac", "7. Quyết định xử phạt", "Kho bạc Nhà nước nhận tiền phạt", "text", "VD: khu vực 2 (tự thêm chữ 'Kho bạc Nhà nước')"),
    ("ngan_hang", "7. Quyết định xử phạt", "Ngân hàng thương mại được ủy nhiệm thu", "text", ""),
    ("so_tk_nsnn", "7. Quyết định xử phạt", "Số tài khoản thu NSNN", "text", ""),
    ("ma_co_quan", "7. Quyết định xử phạt", "Mã cơ quan ra quyết định xử phạt", "text", ""),
    ("ma_chuong", "7. Quyết định xử phạt", "Mã chương", "text", ""),
    ("ma_tieu_muc", "7. Quyết định xử phạt", "Mã nội dung kinh tế (tiểu mục)", "text", ""),
    ("han_nop_phat", "7. Quyết định xử phạt", "Thời hạn nộp phạt (số ngày)", "text", "VD: 10"),
    ("tam_giu", "7. Quyết định xử phạt", "Giấy tờ/tang vật tạm giữ bảo đảm thi hành", "text", ""),
    ("nguoi_thi_hanh", "7. Quyết định xử phạt", "Cá nhân/tổ chức chủ trì tổ chức thi hành", "text", ""),
    ("noi_gui_biet", "7. Quyết định xử phạt", "Nơi gửi để biết và phối hợp", "text", ""),
    ("nguoi_ky_chucvu", "7. Quyết định xử phạt", "Chức vụ của người ký", "text", ""),

    # --- các thông báo (PC06)
    ("phuong_xa", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Phường/xã nhận thông báo", "text", "VD: phường Bến Nghé (nhập cả chữ phường/xã)"),
    ("nguoi_soan", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Người soạn (dòng Lưu: VT, Đ3)", "text", "Viết tắt, VD: NVA"),
    ("tb1_so", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB kết quả xử lý VPHC: số", "text", ""),
    ("tb1_ngay", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB kết quả xử lý VPHC: ngày", "date", ""),
    ("tb2_so", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB kết quả kiểm tra cơ sở: số", "text", ""),
    ("tb2_ngay", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB kết quả kiểm tra cơ sở: ngày", "date", ""),
    ("kt_gio", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Kiểm tra: giờ", "time", "hh:mm"),
    ("kt_ngay", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Kiểm tra: ngày", "date", ""),
    ("kt_donvi", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Đơn vị kiểm tra", "text", ""),
    ("kt_gcn_so", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Giấy chứng nhận đủ điều kiện ANTT: số", "text", ""),
    ("kt_gcn_coquan", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Giấy chứng nhận ANTT: cơ quan cấp", "text", ""),
    ("kt_gcn_ngay", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Giấy chứng nhận ANTT: ngày cấp", "date", ""),
    ("kt_ketqua", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Kết quả kiểm tra", "text", ""),
    ("kt_xuly", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Biện pháp xử lý / kiến nghị xử lý", "text", ""),
    ("kt_tailieu", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "Tài liệu gửi kèm", "text", ""),
    ("tb3_so", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB chấn chỉnh: số", "text", ""),
    ("tb3_ngay", "8. Kiểm tra cơ sở và thông báo gửi Công an phường/xã", "TB chấn chỉnh: ngày", "date", ""),

    # --- biên bản kiểm tra cơ sở kinh doanh có điều kiện về ANTT (ĐK5a)
    # (giờ/ngày kiểm tra, GCN ANTT, thông tin cơ sở, số bản dùng chung với các mẫu khác; bỏ trống người đại diện/hành vi thì tự lấy từ phần đã nhập)
    ("kt_gio_xong", G9, "Biên bản kiểm tra: giờ lập xong", "time", "hh:mm (ngày lập xong lấy theo ngày kiểm tra)"),
    ("kt_can_cu", G9, "Căn cứ khác (nếu có)", "text", "Dòng 'Căn cứ ….' sau các nghị định. VD: Kế hoạch số … của …"),
    ("kt_tv1_hoten", G9, "Đoàn kiểm tra - người 1: họ tên", "text", "Người 1 cũng là người ký 'Đại diện đoàn/tổ kiểm tra'"),
    ("kt_tv1_capbac", G9, "Đoàn kiểm tra - người 1: cấp bậc", "text", ""),
    ("kt_tv1_chucvu", G9, "Đoàn kiểm tra - người 1: chức vụ", "text", ""),
    ("kt_tv2_hoten", G9, "Đoàn kiểm tra - người 2: họ tên", "text", ""),
    ("kt_tv2_capbac", G9, "Đoàn kiểm tra - người 2: cấp bậc", "text", ""),
    ("kt_tv2_chucvu", G9, "Đoàn kiểm tra - người 2: chức vụ", "text", ""),
    ("kt_tv3_hoten", G9, "Đoàn kiểm tra - người 3: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv3_capbac", G9, "Đoàn kiểm tra - người 3: cấp bậc", "text", ""),
    ("kt_tv3_chucvu", G9, "Đoàn kiểm tra - người 3: chức vụ", "text", ""),
    ("kt_tv4_hoten", G9, "Đoàn kiểm tra - người 4: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv4_capbac", G9, "Đoàn kiểm tra - người 4: cấp bậc", "text", ""),
    ("kt_tv4_chucvu", G9, "Đoàn kiểm tra - người 4: chức vụ", "text", ""),
    ("kt_tv5_hoten", G9, "Đoàn kiểm tra - người 5: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv5_capbac", G9, "Đoàn kiểm tra - người 5: cấp bậc", "text", ""),
    ("kt_tv5_chucvu", G9, "Đoàn kiểm tra - người 5: chức vụ", "text", ""),
    ("kt_tv6_hoten", G9, "Đoàn kiểm tra - người 6: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv6_capbac", G9, "Đoàn kiểm tra - người 6: cấp bậc", "text", ""),
    ("kt_tv6_chucvu", G9, "Đoàn kiểm tra - người 6: chức vụ", "text", ""),
    ("kt_tv7_hoten", G9, "Đoàn kiểm tra - người 7: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv7_capbac", G9, "Đoàn kiểm tra - người 7: cấp bậc", "text", ""),
    ("kt_tv7_chucvu", G9, "Đoàn kiểm tra - người 7: chức vụ", "text", ""),
    ("kt_tv8_hoten", G9, "Đoàn kiểm tra - người 8: họ tên", "text", "Bỏ trống thì mẫu tự bỏ dòng này"),
    ("kt_tv8_capbac", G9, "Đoàn kiểm tra - người 8: cấp bậc", "text", ""),
    ("kt_tv8_chucvu", G9, "Đoàn kiểm tra - người 8: chức vụ", "text", ""),
    ("kt_nganh_nghe", G9, "Ngành, nghề đầu tư kinh doanh có điều kiện về ANTT", "text", "VD: kinh doanh dịch vụ lưu trú"),
    ("kt_daidien", G9, "Đại diện cơ sở làm việc với đoàn: họ tên", "text", "Bỏ trống = lấy người đại diện theo pháp luật"),
    ("kt_daidien_chucvu", G9, "Đại diện cơ sở làm việc với đoàn: chức vụ", "text", "Bỏ trống = lấy chức danh người đại diện"),
    ("kt_ban_dkkd", G9, "Giấy chứng nhận đăng ký doanh nghiệp: bản", "text", "VD: bản chính, bản sao (có chữ \"bản\" ở đầu)"),
    ("kt_ban_gcn", G9, "Giấy chứng nhận đủ điều kiện ANTT: bản", "text", "VD: bản chính, bản sao (có chữ \"bản\" ở đầu)"),
    ("kt_giay_to_khac", G9, "Các giấy tờ khác", "text", "Bỏ trống thì mẫu tự bỏ dòng 'Các giấy tờ khác'"),
    ("dk5a_hoso_1", G9, "Hồ sơ pháp lý – dòng thêm 1", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_2", G9, "Hồ sơ pháp lý – dòng thêm 2", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_3", G9, "Hồ sơ pháp lý – dòng thêm 3", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_4", G9, "Hồ sơ pháp lý – dòng thêm 4", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_5", G9, "Hồ sơ pháp lý – dòng thêm 5", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_6", G9, "Hồ sơ pháp lý – dòng thêm 6", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_7", G9, "Hồ sơ pháp lý – dòng thêm 7", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_8", G9, "Hồ sơ pháp lý – dòng thêm 8", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_9", G9, "Hồ sơ pháp lý – dòng thêm 9", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_10", G9, "Hồ sơ pháp lý – dòng thêm 10", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_11", G9, "Hồ sơ pháp lý – dòng thêm 11", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_12", G9, "Hồ sơ pháp lý – dòng thêm 12", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_13", G9, "Hồ sơ pháp lý – dòng thêm 13", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_14", G9, "Hồ sơ pháp lý – dòng thêm 14", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_15", G9, "Hồ sơ pháp lý – dòng thêm 15", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_16", G9, "Hồ sơ pháp lý – dòng thêm 16", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_17", G9, "Hồ sơ pháp lý – dòng thêm 17", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_18", G9, "Hồ sơ pháp lý – dòng thêm 18", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_19", G9, "Hồ sơ pháp lý – dòng thêm 19", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_20", G9, "Hồ sơ pháp lý – dòng thêm 20", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_21", G9, "Hồ sơ pháp lý – dòng thêm 21", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_22", G9, "Hồ sơ pháp lý – dòng thêm 22", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_23", G9, "Hồ sơ pháp lý – dòng thêm 23", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_24", G9, "Hồ sơ pháp lý – dòng thêm 24", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_25", G9, "Hồ sơ pháp lý – dòng thêm 25", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_26", G9, "Hồ sơ pháp lý – dòng thêm 26", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_27", G9, "Hồ sơ pháp lý – dòng thêm 27", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_28", G9, "Hồ sơ pháp lý – dòng thêm 28", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_29", G9, "Hồ sơ pháp lý – dòng thêm 29", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_30", G9, "Hồ sơ pháp lý – dòng thêm 30", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_31", G9, "Hồ sơ pháp lý – dòng thêm 31", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_32", G9, "Hồ sơ pháp lý – dòng thêm 32", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_33", G9, "Hồ sơ pháp lý – dòng thêm 33", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_34", G9, "Hồ sơ pháp lý – dòng thêm 34", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_35", G9, "Hồ sơ pháp lý – dòng thêm 35", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_36", G9, "Hồ sơ pháp lý – dòng thêm 36", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_37", G9, "Hồ sơ pháp lý – dòng thêm 37", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_38", G9, "Hồ sơ pháp lý – dòng thêm 38", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_39", G9, "Hồ sơ pháp lý – dòng thêm 39", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_40", G9, "Hồ sơ pháp lý – dòng thêm 40", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_41", G9, "Hồ sơ pháp lý – dòng thêm 41", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_42", G9, "Hồ sơ pháp lý – dòng thêm 42", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_43", G9, "Hồ sơ pháp lý – dòng thêm 43", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_44", G9, "Hồ sơ pháp lý – dòng thêm 44", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_45", G9, "Hồ sơ pháp lý – dòng thêm 45", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_46", G9, "Hồ sơ pháp lý – dòng thêm 46", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_47", G9, "Hồ sơ pháp lý – dòng thêm 47", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_48", G9, "Hồ sơ pháp lý – dòng thêm 48", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_49", G9, "Hồ sơ pháp lý – dòng thêm 49", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_50", G9, "Hồ sơ pháp lý – dòng thêm 50", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_51", G9, "Hồ sơ pháp lý – dòng thêm 51", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_52", G9, "Hồ sơ pháp lý – dòng thêm 52", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_53", G9, "Hồ sơ pháp lý – dòng thêm 53", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_54", G9, "Hồ sơ pháp lý – dòng thêm 54", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_55", G9, "Hồ sơ pháp lý – dòng thêm 55", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_56", G9, "Hồ sơ pháp lý – dòng thêm 56", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_57", G9, "Hồ sơ pháp lý – dòng thêm 57", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_58", G9, "Hồ sơ pháp lý – dòng thêm 58", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_59", G9, "Hồ sơ pháp lý – dòng thêm 59", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_hoso_60", G9, "Hồ sơ pháp lý – dòng thêm 60", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("kt_ghi_chu_hoso", G9, "Ghi chú sau phần hồ sơ pháp lý", "text", "Bỏ trống = không in dòng này"),
    ("kt_dichvu", G9, "Loại hình dịch vụ cơ sở đang kinh doanh", "text", ""),
    ("kt_quymo", G9, "Quy mô (số phòng)", "text", "VD: 09"),
    ("kt_phong_khach", G9, "Số phòng có khách", "text", "VD: 04"),
    ("kt_so_khach", G9, "Số khách sử dụng dịch vụ", "text", "VD: 04"),
    ("kt_noidung_them", G9, "Nội dung kiểm tra bổ sung (mục II.1)", "text", "Gõ \"không\" để ẩn dòng này khi in; bỏ trống = chừa dòng chấm để viết tay. Nhiều ý: Enter xuống dòng."),
    ("kt_noidung_khac", G9, "Nội dung kiểm tra thực tế bổ sung", "text", "Gõ \"không\" để ẩn dòng này khi in; bỏ trống = chừa dòng chấm để viết tay. Nhiều ý: Enter xuống dòng."),
    ("dk5a_thucte_1", G9, "Kết quả kiểm tra thực tế – dòng thêm 1", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_2", G9, "Kết quả kiểm tra thực tế – dòng thêm 2", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_3", G9, "Kết quả kiểm tra thực tế – dòng thêm 3", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_4", G9, "Kết quả kiểm tra thực tế – dòng thêm 4", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_5", G9, "Kết quả kiểm tra thực tế – dòng thêm 5", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_6", G9, "Kết quả kiểm tra thực tế – dòng thêm 6", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_7", G9, "Kết quả kiểm tra thực tế – dòng thêm 7", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_8", G9, "Kết quả kiểm tra thực tế – dòng thêm 8", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_9", G9, "Kết quả kiểm tra thực tế – dòng thêm 9", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_10", G9, "Kết quả kiểm tra thực tế – dòng thêm 10", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_11", G9, "Kết quả kiểm tra thực tế – dòng thêm 11", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_12", G9, "Kết quả kiểm tra thực tế – dòng thêm 12", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_13", G9, "Kết quả kiểm tra thực tế – dòng thêm 13", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_14", G9, "Kết quả kiểm tra thực tế – dòng thêm 14", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_15", G9, "Kết quả kiểm tra thực tế – dòng thêm 15", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_16", G9, "Kết quả kiểm tra thực tế – dòng thêm 16", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_17", G9, "Kết quả kiểm tra thực tế – dòng thêm 17", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_18", G9, "Kết quả kiểm tra thực tế – dòng thêm 18", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_19", G9, "Kết quả kiểm tra thực tế – dòng thêm 19", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_20", G9, "Kết quả kiểm tra thực tế – dòng thêm 20", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_21", G9, "Kết quả kiểm tra thực tế – dòng thêm 21", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_22", G9, "Kết quả kiểm tra thực tế – dòng thêm 22", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_23", G9, "Kết quả kiểm tra thực tế – dòng thêm 23", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_24", G9, "Kết quả kiểm tra thực tế – dòng thêm 24", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_25", G9, "Kết quả kiểm tra thực tế – dòng thêm 25", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_26", G9, "Kết quả kiểm tra thực tế – dòng thêm 26", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_27", G9, "Kết quả kiểm tra thực tế – dòng thêm 27", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_28", G9, "Kết quả kiểm tra thực tế – dòng thêm 28", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_29", G9, "Kết quả kiểm tra thực tế – dòng thêm 29", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_30", G9, "Kết quả kiểm tra thực tế – dòng thêm 30", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_31", G9, "Kết quả kiểm tra thực tế – dòng thêm 31", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_32", G9, "Kết quả kiểm tra thực tế – dòng thêm 32", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_33", G9, "Kết quả kiểm tra thực tế – dòng thêm 33", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_34", G9, "Kết quả kiểm tra thực tế – dòng thêm 34", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_35", G9, "Kết quả kiểm tra thực tế – dòng thêm 35", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_36", G9, "Kết quả kiểm tra thực tế – dòng thêm 36", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_37", G9, "Kết quả kiểm tra thực tế – dòng thêm 37", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_38", G9, "Kết quả kiểm tra thực tế – dòng thêm 38", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_39", G9, "Kết quả kiểm tra thực tế – dòng thêm 39", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_40", G9, "Kết quả kiểm tra thực tế – dòng thêm 40", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_41", G9, "Kết quả kiểm tra thực tế – dòng thêm 41", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_42", G9, "Kết quả kiểm tra thực tế – dòng thêm 42", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_43", G9, "Kết quả kiểm tra thực tế – dòng thêm 43", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_44", G9, "Kết quả kiểm tra thực tế – dòng thêm 44", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_45", G9, "Kết quả kiểm tra thực tế – dòng thêm 45", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_46", G9, "Kết quả kiểm tra thực tế – dòng thêm 46", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_47", G9, "Kết quả kiểm tra thực tế – dòng thêm 47", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_48", G9, "Kết quả kiểm tra thực tế – dòng thêm 48", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_49", G9, "Kết quả kiểm tra thực tế – dòng thêm 49", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_50", G9, "Kết quả kiểm tra thực tế – dòng thêm 50", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_51", G9, "Kết quả kiểm tra thực tế – dòng thêm 51", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_52", G9, "Kết quả kiểm tra thực tế – dòng thêm 52", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_53", G9, "Kết quả kiểm tra thực tế – dòng thêm 53", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_54", G9, "Kết quả kiểm tra thực tế – dòng thêm 54", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_55", G9, "Kết quả kiểm tra thực tế – dòng thêm 55", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_56", G9, "Kết quả kiểm tra thực tế – dòng thêm 56", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_57", G9, "Kết quả kiểm tra thực tế – dòng thêm 57", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_58", G9, "Kết quả kiểm tra thực tế – dòng thêm 58", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_59", G9, "Kết quả kiểm tra thực tế – dòng thêm 59", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_thucte_60", G9, "Kết quả kiểm tra thực tế – dòng thêm 60", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("kt_vipham", G9, "Phát hiện vi phạm, tồn tại", "text", "Bỏ trống = tự viết theo hành vi vi phạm đã chọn. Nhiều ý: bấm Enter để xuống dòng, đầu mỗi ý gõ \"- \"."),
    ("dk5a_vipham_1", G9, "Phát hiện vi phạm – dòng thêm 1", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_2", G9, "Phát hiện vi phạm – dòng thêm 2", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_3", G9, "Phát hiện vi phạm – dòng thêm 3", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_4", G9, "Phát hiện vi phạm – dòng thêm 4", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_5", G9, "Phát hiện vi phạm – dòng thêm 5", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_6", G9, "Phát hiện vi phạm – dòng thêm 6", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_7", G9, "Phát hiện vi phạm – dòng thêm 7", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_8", G9, "Phát hiện vi phạm – dòng thêm 8", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_9", G9, "Phát hiện vi phạm – dòng thêm 9", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_10", G9, "Phát hiện vi phạm – dòng thêm 10", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_11", G9, "Phát hiện vi phạm – dòng thêm 11", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_12", G9, "Phát hiện vi phạm – dòng thêm 12", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_13", G9, "Phát hiện vi phạm – dòng thêm 13", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_14", G9, "Phát hiện vi phạm – dòng thêm 14", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_15", G9, "Phát hiện vi phạm – dòng thêm 15", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_16", G9, "Phát hiện vi phạm – dòng thêm 16", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_17", G9, "Phát hiện vi phạm – dòng thêm 17", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_18", G9, "Phát hiện vi phạm – dòng thêm 18", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_19", G9, "Phát hiện vi phạm – dòng thêm 19", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_20", G9, "Phát hiện vi phạm – dòng thêm 20", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_21", G9, "Phát hiện vi phạm – dòng thêm 21", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_22", G9, "Phát hiện vi phạm – dòng thêm 22", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_23", G9, "Phát hiện vi phạm – dòng thêm 23", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_24", G9, "Phát hiện vi phạm – dòng thêm 24", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_25", G9, "Phát hiện vi phạm – dòng thêm 25", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_26", G9, "Phát hiện vi phạm – dòng thêm 26", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_27", G9, "Phát hiện vi phạm – dòng thêm 27", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_28", G9, "Phát hiện vi phạm – dòng thêm 28", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_29", G9, "Phát hiện vi phạm – dòng thêm 29", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_30", G9, "Phát hiện vi phạm – dòng thêm 30", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_31", G9, "Phát hiện vi phạm – dòng thêm 31", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_32", G9, "Phát hiện vi phạm – dòng thêm 32", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_33", G9, "Phát hiện vi phạm – dòng thêm 33", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_34", G9, "Phát hiện vi phạm – dòng thêm 34", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_35", G9, "Phát hiện vi phạm – dòng thêm 35", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_36", G9, "Phát hiện vi phạm – dòng thêm 36", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_37", G9, "Phát hiện vi phạm – dòng thêm 37", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_38", G9, "Phát hiện vi phạm – dòng thêm 38", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_39", G9, "Phát hiện vi phạm – dòng thêm 39", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_40", G9, "Phát hiện vi phạm – dòng thêm 40", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_41", G9, "Phát hiện vi phạm – dòng thêm 41", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_42", G9, "Phát hiện vi phạm – dòng thêm 42", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_43", G9, "Phát hiện vi phạm – dòng thêm 43", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_44", G9, "Phát hiện vi phạm – dòng thêm 44", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_45", G9, "Phát hiện vi phạm – dòng thêm 45", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_46", G9, "Phát hiện vi phạm – dòng thêm 46", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_47", G9, "Phát hiện vi phạm – dòng thêm 47", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_48", G9, "Phát hiện vi phạm – dòng thêm 48", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_49", G9, "Phát hiện vi phạm – dòng thêm 49", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_50", G9, "Phát hiện vi phạm – dòng thêm 50", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_51", G9, "Phát hiện vi phạm – dòng thêm 51", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_52", G9, "Phát hiện vi phạm – dòng thêm 52", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_53", G9, "Phát hiện vi phạm – dòng thêm 53", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_54", G9, "Phát hiện vi phạm – dòng thêm 54", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_55", G9, "Phát hiện vi phạm – dòng thêm 55", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_56", G9, "Phát hiện vi phạm – dòng thêm 56", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_57", G9, "Phát hiện vi phạm – dòng thêm 57", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_58", G9, "Phát hiện vi phạm – dòng thêm 58", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_59", G9, "Phát hiện vi phạm – dòng thêm 59", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("dk5a_vipham_60", G9, "Phát hiện vi phạm – dòng thêm 60", "text", "Dòng thêm cho lượt làm việc này (không đổi mẫu gốc)."),
    ("kt_y_kien_cs", G9, "Ý kiến của cơ sở kinh doanh", "text", "Bỏ trống = 'Đã đọc và thừa nhận nội dung ghi trong biên bản là đúng.'"),
    ("kt_ket_luan", G9, "Kết luận và kiến nghị của cơ quan Công an", "text", "Bỏ trống mà có nhập ngày mời làm việc: tự viết câu mời. Có thể chọn câu mẫu/câu đã dùng ở gợi ý bên dưới. Nhiều ý: Enter xuống dòng."),
    ("kt_hen_diadiem", G9, "Kết luận: mời làm việc tại (địa điểm)", "text", "Nhập một lần rồi bấm ngôi sao để nhớ (VD: trụ sở đơn vị)"),
    ("kt_hen_gio", G9, "Kết luận: mời làm việc lúc (giờ)", "time", ""),
    ("kt_hen_ngay", G9, "Kết luận: mời làm việc ngày", "date", "Nhập ngày/giờ/địa điểm thì kết luận tự viết câu mời làm việc"),
    ("kt_ghi_bb", G9, "Cán bộ ghi biên bản (cấp bậc, họ tên) - dòng ký", "text", "Bỏ trống = lấy người 1 của đoàn kiểm tra"),
]


# ------------------------------------------------------------------ VỊ TRÍ ĐIỀN
# Biểu mẫu mới dùng ô nhập của Word: sau khi gỡ vỏ ô, chỗ cần điền hiện là [tên ô] hoặc "...." (ô "Điền số").
# - Ô [tên ô]      → điền theo TÊN Ô (cùng tên ô ở nhiều biểu mẫu = cùng một thông tin, nhập một lần dùng chung)
# - Chỗ "...."     → điền theo vị trí (giờ, phút, ngày, tờ, bản...)
RULES = []
BL = "[.…]"                       # ký tự chấm
DATE_BLANK = r"[.…]+ ?/ ?[.…]+ ?/ ?[.…]*"
MK = r"(?:\(\d+\)\s*)?"            # số chú thích đứng trước ô, VD: "(2) [địa điểm]"
MAXB = 30                          # số hành vi tối đa


def R(forms, para, find, fmt, nth=0, rep=False, anchor=None):
    if isinstance(forms, str):
        forms = (forms,)
    RULES.append(dict(forms=forms, para=para, find=find, fmt=fmt, nth=nth, rep=rep, anchor=anchor))


def S(forms, alias, fmt, para=None, nth="all", anchor=None, label=None):
    """Điền ô [alias]. label: nhãn dạng '<Họ và tên>(*):' được đổi thành 'Họ và tên:' khi điền."""
    import re
    br = r"\[" + re.escape(alias) + r"\]"
    if label:
        find = r"<?((?:1\. )?)" + re.escape(label) + r"(?:>\(\*+\))?:\s*" + br
        fmt = "{g1}" + label + ": " + fmt
    else:
        find = MK + br
    R(forms, para or br, find, fmt, nth=nth, rep=True, anchor=anchor)


# ---- Số / ngày / giờ ---------------------------------------------------------------------
S(("vphc", "xm", "qd2", "tb2"), "số BB-VPHC", "{vphc_so}")
S(("lv", "vphc"), "số BB-LV", "{lv_so}")
S(("xm", "qd2"), "số BB-XM", "{xm_so}")
S("qd2", "số BB-GTTT", "{gttt_so}")
S("qd2", "số QĐ giao quyền", "{gqxp_so}")
S(("qd2", "tb1", "tb3"), "số QĐ", "{qd_so}")

LAPNGAY = r"lập ngày\s*" + DATE_BLANK
R(("xm", "qd2"), r"/BB-VPHC lập ngày", r"(?<=/BB-VPHC )" + LAPNGAY, "lập ngày {vphc_ngay}")
R("vphc", r"/BB-LV lập ngày", LAPNGAY, "lập ngày {lv_ngay}")
R("qd2", r"/BB-XM lập ngày", LAPNGAY, "lập ngày {xm_ngay}")
R("qd2", r"/BB-GTTT lập ngày", LAPNGAY, "lập ngày {gttt_ngay}")
R("qd2", r"/QĐ-GQXP ngày", r"ngày\s*" + DATE_BLANK, "ngày {gqxp_ngay}")

TIME_PREFIX = r"hồi\s*[.…]+\s*giờ\s*[.…]+\s*phút,\s*ngày\s*" + DATE_BLANK
for f, d, g, gx in (("vphc", "vphc_ngay", "vphc_gio", "vphc_gio_xong"), ("lv", "lv_ngay", "lv_gio", "lv_gio_xong")):
    R(f, r"^Hôm nay, hồi", TIME_PREFIX, "hồi {%s.h} giờ {%s.p} phút, ngày {%s}" % (g, g, d))
    R(f, r"^Biên bản lập xong hồi", TIME_PREFIX, "hồi {%s.h} giờ {%s.p} phút, ngày {%s}" % (gx, gx, d))
    R(f, r"^Biên bản lập xong hồi", r"gồm\s*[.…]+\s*tờ", "gồm {bb_so_to} tờ")
    R(f, r"^Biên bản lập xong hồi", r"lập thành\s*[.…]+\s*bản", "lập thành {bb_so_ban} bản")

HOI = r"hồi\s*[.…]+\s*giờ\s*[.…]+\s*phút,\s*ngày\s*" + DATE_BLANK
for f, para, g, d in (("vphc", r"^Yêu cầu", "hen_gio", "hen_ngay"),
                      ("vphc", r"^<In ở mặt sau>.*Biên bản đã giao", "vphc_giao_gio", "vphc_giao_ngay"),
                      ("lv", r"^<In ở mặt sau>.*Biên bản đã giao", "lv_giao_gio", "lv_giao_ngay"),
                      ("qd2", r"^<In ở mặt sau>.*Quyết định đã giao", "qd_giao_gio", "qd_giao_ngay")):
    R(f, para, HOI, "hồi {%s.h} giờ {%s.p} phút, ngày {%s}" % (g, g, d))

DATE_LINE =r"ngày\s*[.…]+\s*tháng\s*[.…]+\s*năm\s*[.…\d]+"
R("xm", r"^\s*Thành phố Hồ Chí Minh, ngày", DATE_LINE, "ngày {xm_ngay.d} tháng {xm_ngay.m} năm {xm_ngay.y}")
R("qd2", r"^\s*Thành phố Hồ Chí Minh, ngày", DATE_LINE, "ngày {qd_ngay.d} tháng {qd_ngay.m} năm {qd_ngay.y}")

# ---- Địa điểm / căn cứ lập biên bản --------------------------------------------------------
S(("vphc", "lv"), "địa điểm lập biên bản", "{dia_diem_lap}")
S("vphc", "căn cứ khác", "{can_cu_lap_bb}")
S("xm", "căn cứ khác", "{can_cu_xm}")
S("qd2", "căn cứ khác", "{qd_can_cu_khac}")
S("qd2", "nghị định quy định xử phạt trong lĩnh vực", "{qd_can_cu_nghidinh}")
S("lv", "thời gian xảy ra vụ việc", "{thoi_gian_vp}")
S("lv", "địa điểm xảy ra vụ việc", "{dia_diem_vp}")

# ---- Người lập biên bản / người chứng kiến / phiên dịch / cung cấp thông tin -------------------
BB3 = ("vphc", "xm", "lv")
S(BB3, "người lập biên bản", "{nlap_hoten}")
S(BB3, "chức vụ người lập biên bản", "{nlap_chucvu}")
S(("vphc", "lv"), "người chứng kiến", "{ck_hoten}", label="Họ và tên")
S(("vphc", "lv"), "nghề nghiệp người chứng kiến", "{ck_nghenghiep}")
S(("vphc", "lv"), "địa chỉ người chứng kiến", "{ck_diachi}")
S("vphc", "đại diện chính quyền", "{dcq_hoten}", label="Họ và tên")
S("vphc", "chức vụ đại diện chính quyền", "{dcq_chucvu}")
S("vphc", "người phiên dịch", "{pd_hoten}", label="Họ và tên")
S("vphc", "nghề nghiệp người phiên dịch", "{pd_nghenghiep}")
S("vphc", "địa chỉ người phiên dịch", "{pd_diachi}")
S("xm", "người cung cấp thông tin", "{cc_hoten}")
S("xm", "nghề nghiệp người cung cấp thông tin", "{cc_nghenghiep}")
S("xm", "địa chỉ người cung cấp thông tin", "{cc_diachi}")
S("xm", "đại diện tổ chức cung cấp thông tin", "{ccto_hoten}")
S("xm", "chức vụ đại diện tổ chức cung cấp thông tin", "{ccto_chucvu}")
S("xm", "tổ chức cung cấp thông tin", "{ccto_coquan}")

# ---- Cá nhân vi phạm --------------------------------------------------------------------------
S(ALL, "họ tên cá nhân", "{cn_hoten}", label="Họ và tên", para=r"\[họ tên cá nhân\]; Giới tính")
S(ALL, "giới tính", "{cn_gioitinh}")
R(ALL, r"^Ngày, tháng, năm sinh:", r"Ngày, tháng, năm sinh:\s*" + DATE_BLANK, "Ngày, tháng, năm sinh: {cn_ngaysinh}")
S(ALL, "quốc tịch", "{cn_quoctich}")
S(ALL, "nghề nghiệp", "{cn_nghenghiep}")
S(ALL, "nơi ở hiện tại", "{cn_noio}")
S(ALL, "số định danh/hộ chiếu", "{cn_cccd}")
R(ALL, r"^ngày cấp:", r"ngày cấp:\s*" + DATE_BLANK, "ngày cấp: {cn_ngaycap}")
S(ALL, "nơi cấp", "{cn_noicap}")

# ---- Tổ chức vi phạm ---------------------------------------------------------------------------
S(ALL, "tên cơ sở", "{tc_ten}", label="Tên của tổ chức")
S(ALL, "địa chỉ trụ sở chính", "{tc_diachi}")
S(ALL, "mã số doanh nghiệp", "{tc_msdn}")
S(ALL, "số GCN đăng ký", "{tc_giayphep}")
R(ALL, r"^Số GCN", r"ngày cấp:\s*" + DATE_BLANK, "ngày cấp: {tc_ngaycap}")
S(ALL, "nơi cấp GCN đăng ký", "{tc_noicap}{tc_gcn_thaydoi}")
S(ALL, "người đại diện theo pháp luật", "{tc_daidien}")
S(ALL, "giới tính người đại diện", "{tc_daidien_gt}")
S(ALL, "chức danh người đại diện", "{tc_chucdanh}")
S(("vphc", "lv"), "người đại diện theo ủy quyền", "{tc_uyquyen}")
S(("vphc", "lv"), "giới tính người đại diện theo ủy quyền", "{tc_uyquyen_gt}")
S("lv", "chức danh người đại diện theo ủy quyền", "{tc_uyquyen_chucdanh}")

# ---- Hành vi vi phạm / quy định (nhiều hành vi: Hành vi 1, 2, 3...) --------------------------------
VBB = ("vphc", "xm", "qd2")
# Quyền giải trình (Điều 61 Luật XLVPHC): hành vi nào được / không được giải trình do công cụ tự phân loại
GT = r"☐ đối với hành vi vi phạm quy định tại[^\n]*"
for pre, key in ((r"^a\) Không được quyền giải trình", "khong"), (r"^b\) Được quyền giải trình", "co")):
    R("vphc", pre, GT, "☒ đối với hành vi vi phạm quy định tại {gt_%s_list}" % key)
    R("vphc", pre, GT, "☐ đối với hành vi vi phạm quy định tại {gt_%s_none}" % key)
for k in range(1, MAXB + 1):
    R(VBB, r"^(?:Hành vi %d: )?\[hành vi vi phạm %d\]$" % (k, k), r"\[hành vi vi phạm %d\]" % k, "{hanh_vi_%d_p}" % k)
    R(VBB, r"^(?:Hành vi %d: )?\[điều khoản vi phạm %d\]$" % (k, k), r"\[điều khoản vi phạm %d\]" % k, "{quy_dinh_%d_p}" % k)
    S(VBB, "hành vi vi phạm %d" % k, "{hanh_vi_%d}" % k)
    S(VBB, "điều khoản vi phạm %d" % k, "{quy_dinh_%d}" % k)
    S("qd2", "số tiền phạt %d" % k, "{muc_phat_%d}" % k)

# ---- Nội dung vụ việc dùng chung ------------------------------------------------------------------
S(BB3, "cá nhân/tổ chức bị thiệt hại", "{nguoi_thiet_hai}")
S(("xm", "lv"), "thiệt hại", "{thiet_hai_muc_do}")
S(("vphc", "xm"), "ý kiến người vi phạm", "{y_kien_vp}")
S(BB3, "ý kiến người bị thiệt hại", "{y_kien_thiet_hai}")
S(("vphc", "lv"), "ý kiến người chứng kiến", "{y_kien_ck}")
S(("xm", "qd2"), "tình tiết giảm nhẹ", "{tinh_tiet_giam_nhe}")
S(("xm", "qd2"), "tình tiết tăng nặng", "{tinh_tiet_tang_nang}")
S("vphc", "biện pháp ngăn chặn, bảo đảm xử lý", "{bien_phap_ngan_chan}")
S("vphc", "tang vật, phương tiện bị tạm giữ", "{tam_giu}")
S("vphc", "người có thẩm quyền xử phạt", "{co_quan_xu_phat}")
S(("vphc", "lv"), "họ tên cá nhân/người đại diện", "{nguoi_bb_ten}")      # có người đại diện theo ủy quyền thì ghi người này
S("qd2", "họ tên cá nhân/người đại diện", "{nguoi_vp_ten}")
S("vphc", "lĩnh vực quản lý nhà nước", "{vphc_linhvuc}")
S("vphc", "lý do lập biên bản tại trụ sở/địa điểm khác", "{vphc_ly_do_lap}")
S("vphc", "địa điểm làm việc", "{vphc_dd_lamviec}")
S("vphc", "phương thức nhận điện tử", "{pt_nhan_dientu}")
S(("vphc", "lv"), "lý do không ký", "{ly_do_khong_ky}")
S("xm", "ý kiến người cung cấp thông tin", "{y_kien_cc}")
S("xm", "tang vật, phương tiện trưng cầu giám định", "{tang_vat_giam_dinh}")
S("xm", "tình tiết xác minh khác", "{xm_tinh_tiet_khac}")
S("lv", "diễn biến vụ việc", "{lv_dien_bien}")
S("lv", "hiện trường", "{lv_hien_truong}")
S("lv", "lời khai người có liên quan", "{lv_loi_khai}")
S("lv", "biện pháp xử lý, ngăn chặn hậu quả", "{lv_bien_phap}")
S("lv", "tang vật, phương tiện liên quan", "{lv_tang_vat}")
S("qd2", "trách nhiệm, thủ tục khắc phục hậu quả", "{qd_trach_nhiem}")
S("qd2", "số kinh phí hoàn trả bằng chữ", "{qd_kinh_phi_chu}")
S("qd2", "số kinh phí hoàn trả", "{qd_kinh_phi}")
S("qd2", "cơ quan đã thực hiện biện pháp khắc phục hậu quả", "{qd_co_quan_khac_phuc}")

# ---- Quyết định xử phạt ---------------------------------------------------------------------------------
S("qd2", "hình thức xử phạt chính", "{hinh_thuc_chinh}")
S("qd2", "số tiền phạt bằng chữ", "{muc_phat_chu}")
S("qd2", "hình thức xử phạt bổ sung", "{phat_bo_sung}")
S("qd2", "nội dung xử phạt bổ sung", "{phat_bo_sung_cu_the}")
S("qd2", "biện pháp khắc phục hậu quả", "{khac_phuc}")
S("qd2", "nội dung khắc phục hậu quả", "{khac_phuc_cu_the}")
R("qd2", r"^Thời hạn thực hiện biện pháp khắc phục", r"\(14\)\s*[.…]+\s*ngày", "{khac_phuc_han} ngày")
S("qd2", "ngày có hiệu lực", "{qd_hieu_luc}")
S("qd2", "tên cá nhân/tổ chức bị xử phạt", "{ten_nguoi_bi_phat}")
S("qd2", "giấy tờ/tang vật, phương tiện bị tạm giữ", "{tam_giu}")
R("qd2", r"\[Kho bạc nhận tiền phạt\]", r"(?:Kho bạc Nhà nước\s+)?" + MK + r"\[Kho bạc nhận tiền phạt\]", "{kho_bac_full}", nth="all", rep=True)
S("qd2", "ngân hàng thương mại", "{ngan_hang}")
S("qd2", "mã cơ quan", "{ma_co_quan}")
S("qd2", "mã chương", "{ma_chuong}")
S("qd2", "mã tiểu mục", "{ma_tieu_muc}")
R("qd2", r"^trong thời hạn [.…]+ ngày", r"thời hạn\s*[.…]+\s*ngày", "thời hạn {han_nop_phat} ngày")
S("qd2", "cá nhân/tổ chức chủ trì thi hành", "{nguoi_thi_hanh}")
S("qd2", "cơ quan, tổ chức phối hợp", "{noi_gui_biet}")

# ---- Họ tên người ký (nằm dưới tiêu đề từng chức danh) -------------------------------------------------
SIGN = r"\[họ tên người ký\]"
# Mỗi ô ký là một thông tin riêng của từng mẫu (ky_<mẫu>_<khoá gốc>): bỏ trống thì lấy theo khoá gốc,
# gõ tên khác thì chỉ mẫu đó đổi.
SIGNERS = []                          # (khoá riêng, khoá gốc)
NGUOI_KY = "9. Người ký (chỉ đổi ở mẫu này)"


def _ky(form, base, label):
    key = "ky_%s_%s" % (form, base)
    if all(k != key for k, _b in SIGNERS):
        SIGNERS.append((key, base))
        FIELDS.append((key, NGUOI_KY, label, "text", "Chỉ đổi người ký ở mẫu này; bỏ trống = lấy theo thông tin chung."))
    return "{%s}" % key


def SG(form, anchor, key, label):
    S(form, "họ tên người ký", _ky(form, key, label), nth=0, anchor=anchor)


SG("lv", r"^CỦA TỔ CHỨC CÓ LIÊN QUAN ĐẾN VỤ VIỆC", "nguoi_bb_ten", "BB làm việc - ký: người liên quan / được ủy quyền")
SG("lv", r"^NGƯỜI LẬP BIÊN BẢN", "nlap_hoten", "BB làm việc - ký: người lập biên bản")
SG("lv", r"^NGƯỜI CHỨNG KIẾN", "ck_hoten", "BB làm việc - ký: người chứng kiến")
SG("lv", r"^NGƯỜI NHẬN BIÊN BẢN", "nguoi_bb_ten", "BB làm việc - ký: người nhận")
SG("vphc", r"^CỦA TỔ CHỨC VI PHẠM", "nguoi_bb_ten", "BB vi phạm - ký: người vi phạm / được ủy quyền")
SG("vphc", r"^NGƯỜI LẬP BIÊN BẢN", "nlap_hoten", "BB vi phạm - ký: người lập biên bản")
SG("vphc", r"^ĐẠI DIỆN CHÍNH QUYỀN", "dcq_hoten", "BB vi phạm - ký: đại diện chính quyền")
SG("vphc", r"^NGƯỜI PHIÊN DỊCH", "pd_hoten", "BB vi phạm - ký: người phiên dịch")
SG("vphc", r"^NGƯỜI CHỨNG KIẾN", "ck_hoten", "BB vi phạm - ký: người chứng kiến")
SG("vphc", r"^NGƯỜI NHẬN BIÊN BẢN", "nguoi_bb_ten", "BB vi phạm - ký: người nhận")
SG("xm", r"^CỦA TỔ CHỨC VI PHẠM", "nguoi_vp_ten", "BB xác minh - ký: người vi phạm")
SG("xm", r"^NGƯỜI LẬP BIÊN BẢN", "nlap_hoten", "BB xác minh - ký: người lập biên bản")
SG("xm", r"^THÔNG TIN XÁC MINH", "cc_hoten", "BB xác minh - ký: người cung cấp thông tin")
SG("qd2", r"^NGƯỜI NHẬN QUYẾT ĐỊNH", "nguoi_vp_ten", "Quyết định - ký: người nhận")
SG("vphc", r"^CỦA TỔ CHỨC BỊ THIỆT HẠI", "dd_thiet_hai", "BB vi phạm - ký: bên bị thiệt hại")
SG("xm", r"^CỦA TỔ CHỨC BỊ THIỆT HẠI", "dd_thiet_hai", "BB xác minh - ký: bên bị thiệt hại")
SG("lv", r"^TỔ CHỨC BỊ THIỆT HẠI", "dd_thiet_hai", "BB làm việc - ký: bên bị thiệt hại")
for _f, _n in (("qd2", "Quyết định"), ("tb1", "TB kết quả xử lý"), ("tb2", "TB kết quả kiểm tra"), ("tb3", "TB chấn chỉnh")):
    R(_f, r"^(?:Đại tá|Thượng tá|Trung tá) [^;:,.]{4,40}$", r"^.*$", _ky(_f, "lanhdao", _n + " - cấp bậc, họ tên lãnh đạo ký"))
_BG = "x_bien_ban_ban_giao"
R(_BG, r"^\[cấp bậc thành viên 2\] \[họ tên thành viên 2\]$", r"^.*$", _ky("bg", "giao", "BB bàn giao - ký: bên bàn giao (cấp bậc, họ tên)"))
R(_BG, r"^\[cấp bậc thành viên 8\] \[họ tên thành viên 8\]$", r"^.*$", _ky("bg", "nhan", "BB bàn giao - ký: bên nhận (cấp bậc, họ tên)"))

# ---- Quyết định xử phạt: thẩm quyền ban hành --------------------------------------------------
R("qd2", r"^THẨM QUYỀN BAN HÀNH", r"^THẨM QUYỀN BAN HÀNH.*$", "{qd_thamquyen}")
# ---- Biên bản xác minh: căn cứ thêm biên bản làm việc -----------------------------------------
S("xm", "số BB-LV", "{lv_so}")
R("xm", r"/BB-LV lập ngày", r"(?<=/BB-LV )lập ngày\s*" + DATE_BLANK, "lập ngày {lv_ngay}")
# ---- Thông báo: đoạn hành vi + quy định + mức phạt --------------------------------------------
S(("tb1", "tb2", "tb3"), "nội dung hành vi và mức phạt", "{tb_vipham}")

# ---- Các thông báo PC06 ------------------------------------------------------------------------------------
SO = r"^\s*Số:.*TB-PC06"
NGAY = r"^\s*Thành phố Hồ Chí Minh, ngày"
NGAY_F = r"ngày\s*\d*\s*tháng\s*\d*\s*năm\s*\d*"
for f, so, ng in (("tb1", "tb1_so", "tb1_ngay"), ("tb2", "tb2_so", "tb2_ngay"), ("tb3", "tb3_so", "tb3_ngay")):
    R(f, SO, r"Số:\s*/", "Số: {%s}/" % so)
    R(f, NGAY, NGAY_F, "ngày {%s.d} tháng {%s.m} năm {%s.y}" % (ng, ng, ng))

TB = ("tb1", "tb2", "tb3")
S(TB, "phường/xã", "{phuong_xa}")
R("vphc", r"^Cơ quan:\s*UBND \[phường/xã\]", r"UBND\s*\[phường/xã\]", "." * 40)      # cơ quan của đại diện chính quyền: để dấu chấm, điền tay sau
S(TB, "ngày ký QĐ", "{qd_ngay}")
S(TB + ("dk5a",), "tên cơ sở", "{ten_nguoi_bi_phat}")
S(TB + ("dk5a",), "địa chỉ cơ sở", "{dia_chi_co_so}")
S(TB, "hành vi vi phạm", "{hanh_vi_nt}")
S(TB, "điều khoản vi phạm", "{quy_dinh_nt}")
S(TB + ("qd2",), "số tiền phạt", "{muc_phat_so}")
S(TB, "người soạn", "{nguoi_soan}")
S(TB + ("dk5a",), "số GCN", "{kt_gcn_so}")
S(TB + ("dk5a",), "cơ quan cấp GCN", "{kt_gcn_coquan}")
S(TB + ("dk5a",), "ngày cấp GCN", "{kt_gcn_ngay}")
S("tb2", "giờ kiểm tra", "{kt_gio.h} giờ {kt_gio.p} phút")
S("tb2", "ngày kiểm tra", "{kt_ngay}")
S("tb2", "đơn vị kiểm tra", "{kt_donvi}")
S("tb2", "ngày lập BB-VPHC", "{vphc_ngay}")
R("tb2", r"^Biện pháp xử lý", r"\[đề nghị cơ quan[^\]]*\]", "{kt_xuly}")
R("tb2", r"^Tài liệu gửi kèm:", r"\[biên bản kiểm tra[^\]]*\]", "{kt_tailieu}")

# ---- Biên bản kiểm tra cơ sở kinh doanh có điều kiện về ANTT (ĐK5a) -------------------------------------------------
K = "dk5a"
R(K, r"^Vào hồi", r"hồi\s*[.…]+\s*giờ\s*[.…]+\s*phút,\s*ngày\s*[.…]+\s*tháng\s*[.…]+\s*năm\s*[.…]+", "hồi {kt_gio.h} giờ {kt_gio.p} phút, ngày {kt_ngay.d} tháng {kt_ngay.m} năm {kt_ngay.y}")
R(K, r"^Biên bản lập xong hồi", r"hồi\s*[.…]+\s*giờ\s*[.…]+\s*phút", "hồi {kt_gio_xong.h} giờ {kt_gio_xong.p} phút")
R(K, r"^Biên bản lập thành", r"lập thành\s*[.…]+\s*bản", "lập thành {bb_so_ban} bản")
S(K, "căn cứ khác", "{kt_can_cu}")
for _n in range(1, 9):
    S(K, "họ tên thành viên %d" % _n, "{kt_tv%d_hoten}" % _n)
    S(K, "cấp bậc thành viên %d" % _n, "{kt_tv%d_capbac}" % _n)
    S(K, "chức vụ thành viên %d" % _n, "{kt_tv%d_chucvu}" % _n)
S(K, "ngành, nghề kinh doanh", "{kt_nganh_nghe}")
S(K, "họ tên đại diện cơ sở", "{kt_daidien}")
S(K, "chức vụ đại diện cơ sở", "{kt_daidien_chucvu}")
S(K, "số GCN đăng ký", "{tc_giayphep}")
S(K, "nơi cấp GCN đăng ký", "{tc_noicap}")
R(K, r"^- Giấy chứng nhận đăng ký doanh nghiệp", r"cấp lần đầu ngày\s*" + DATE_BLANK, "cấp lần đầu ngày {tc_ngaycap}{tc_gcn_thaydoi}")
S(K, "bản GCN đăng ký", "{kt_ban_dkkd}")
S(K, "bản GCN ANTT", "{kt_ban_gcn}")
S(K, "giấy tờ khác", "{kt_giay_to_khac}")
S(K, "loại hình dịch vụ", "{kt_dichvu}")
S(K, "số phòng", "{kt_quymo}")
S(K, "số phòng có khách", "{kt_phong_khach}")
S(K, "số khách", "{kt_so_khach}")
S(K, "ghi chú hồ sơ pháp lý", "{kt_ghi_chu_hoso}")
S(K, "nội dung kiểm tra bổ sung", "{kt_noidung_them}")
S(K, "nội dung kiểm tra khác", "{kt_noidung_khac}")
S(K, "phát hiện vi phạm, tồn tại", "{kt_vipham}")
for _k in range(1, 61):       # dòng thêm (core.layout_dk5a nhân đoạn khi dùng, mẫu gốc không đổi)
    S(K, "dòng hồ sơ pháp lý %d" % _k, "{dk5a_hoso_%d}" % _k)
    S(K, "dòng kết quả kiểm tra %d" % _k, "{dk5a_thucte_%d}" % _k)
    S(K, "dòng phát hiện vi phạm %d" % _k, "{dk5a_vipham_%d}" % _k)
S(K, "ý kiến của cơ sở kinh doanh", "{kt_y_kien_cs}")
S(K, "kết luận, kiến nghị", "{kt_ket_luan}")
S(K, "họ tên người ký", "{kt_ghi_bb}", nth=0, anchor=r"^CÁN BỘ GHI BIÊN BẢN")
