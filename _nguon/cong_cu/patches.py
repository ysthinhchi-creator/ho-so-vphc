# -*- coding: utf-8 -*-
"""Nội dung các nghị định sửa đổi, bổ sung được áp dụng vào văn bản gốc (chỉ phần liên quan đến hành vi vi phạm, hình thức
xử phạt bổ sung và biện pháp khắc phục hậu quả). Mỗi hàm nhận patchlib.Doc."""

C69 = "Nghị định số 69/2026/NĐ-CP ngày 06 tháng 3 năm 2026 của Chính phủ"
C347 = "Nghị định số 347/2026/NĐ-CP ngày 08 tháng 9 năm 2026 của Chính phủ"
C238 = "Nghị định số 238/2026/NĐ-CP ngày 26 tháng 6 năm 2026 của Chính phủ"


def patch_106(d, c347=True):
    """NĐ 106/2025/NĐ-CP (PCCC & CNCH) ← NĐ 69/2026/NĐ-CP (hiệu lực 20/4/2026) và NĐ 347/2026/NĐ-CP (Điều 32, hiệu lực 15/9/2026)."""
    d.replace_khoan(6, "4", ["4. Phạt tiền từ 6.000.000 đồng đến 8.000.000 đồng đối với hành vi tổ chức, cá nhân sử dụng đối tượng quy định tại các điểm c, d, đ, e và điểm g khoản 1 Điều 45 Luật Phòng cháy, chữa cháy và cứu nạn, cứu hộ thực hiện nhiệm vụ phòng cháy, chữa cháy, cứu nạn, cứu hộ nhưng chưa có văn bản thông báo kết quả huấn luyện nghiệp vụ phòng cháy, chữa cháy, cứu nạn, cứu hộ."], C69)
    d.replace_diem(10, "1", "a", "Không xuất trình hồ sơ về phòng cháy, chữa cháy, cứu nạn, cứu hộ phục vụ kiểm tra, thanh tra về phòng cháy, chữa cháy;", C69)
    d.replace_diem(10, "2", "a", "Không bố trí người có thẩm quyền làm việc với người có thẩm quyền kiểm tra, thanh tra sau khi đã nhận được thông báo kiểm tra, quyết định thanh tra về phòng cháy, chữa cháy;", C69)
    d.replace_diem(17, "1", "a", "Mua bảo hiểm cháy, nổ bắt buộc không đủ đối tượng bảo hiểm cháy, nổ bắt buộc hoặc không đúng mức phí bảo hiểm cháy, nổ bắt buộc theo quy định đối với cơ sở phải mua bảo hiểm cháy, nổ bắt buộc;", C69)
    d.add_khoan(17, "5", ["5. Biện pháp khắc phục hậu quả:", "Buộc mua bảo hiểm cháy, nổ bắt buộc theo quy định đối với hành vi vi phạm tại điểm a khoản 1 Điều này."], after="4")
    if c347:
        d.replace_khoan(18, "3", ["3. Phạt tiền từ 30.000.000 đồng đến 50.000.000 đồng đối với hành vi đưa công trình, hạng mục công trình, phương tiện giao thông đã được thẩm duyệt thiết kế hoặc thẩm định thiết kế về phòng cháy và chữa cháy vào khai thác, sử dụng khi chủ đầu tư, chủ sở hữu công trình, chủ phương tiện giao thông chưa hoàn thành việc tổ chức nghiệm thu về phòng cháy và chữa cháy theo quy định."], C347)
    if c347:
        d.replace_khoan(18, "4", ["4. Phạt tiền từ 40.000.000 đồng đến 50.000.000 đồng đối với hành vi đưa công trình, hạng mục công trình, phương tiện giao thông thuộc diện phải thẩm định thiết kế về phòng cháy và chữa cháy vào khai thác, sử dụng khi chưa có văn bản thẩm định thiết kế về phòng cháy và chữa cháy của cơ quan quản lý chuyên ngành."], C347)
    d.replace_khoan(18, "6", ["6. Hình thức xử phạt bổ sung:",
                              "a) Đình chỉ hoạt động từ 01 tháng đến 06 tháng đối với hành vi vi phạm quy định tại khoản 3 Điều này;",
                              "b) Đình chỉ hoạt động từ 03 tháng đến 12 tháng đối với hành vi vi phạm quy định tại khoản 4 Điều này."])
    d.add_diem(20, "8", "c", "Trang bị phương tiện chữa cháy, cứu nạn, cứu hộ cơ giới không bảo đảm số lượng hoặc không bảo đảm yêu cầu kĩ thuật theo quy định.", cite=C69)
    d.replace_khoan(20, "12", ["12. Biện pháp khắc phục hậu quả:",
        "a) Buộc trang bị phương tiện chữa cháy thông dụng, dụng cụ phá dỡ thô sơ đối với hành vi vi phạm tại khoản 1 và khoản 2 Điều này;",
        "b) Buộc trang bị, lắp đặt đèn, phương tiện chiếu sáng sự cố, chỉ dẫn thoát nạn bảo đảm theo quy định đối với hành vi vi phạm tại khoản 3 và khoản 5 Điều này;",
        "c) Buộc trang bị phương tiện phòng cháy, chữa cháy, cứu nạn, cứu hộ bảo đảm theo quy định cho Đội phòng cháy, chữa cháy và cứu nạn, cứu hộ cơ sở, Đội phòng cháy, chữa cháy và cứu nạn, cứu hộ chuyên ngành đối với hành vi vi phạm tại khoản 4, khoản 6 và khoản 7 Điều này;",
        "d) Buộc trang bị, lắp đặt thiết bị thuộc hệ thống báo cháy, hệ thống báo cháy bảo đảm theo quy định đối với hành vi vi phạm quy định tại điểm a khoản 8 và điểm a khoản 9 Điều này;",
        "đ) Buộc trang bị, lắp đặt thiết bị thuộc hệ thống chữa cháy, hệ thống chữa cháy bảo đảm theo quy định đối với hành vi vi phạm quy định tại điểm b khoản 8 và điểm b khoản 9 Điều này;",
        "e) Buộc trang bị phương tiện chữa cháy, cứu nạn, cứu hộ cơ giới bảo đảm theo quy định đối với hành vi vi phạm quy định tại điểm c khoản 8 và điểm c khoản 9 Điều này."])
    d.replace_khoan(21, "2", ["2. Phạt tiền từ 3.000.000 đồng đến 5.000.000 đồng đối với một trong các hành vi sau đây:",
        "a) Không duy trì đủ số lượng hoặc không bảo đảm yêu cầu kĩ thuật theo quy định của phương tiện chữa cháy thông dụng, dụng cụ phá dỡ thô sơ đã được trang bị, lắp đặt;",
        "b) Không duy trì trữ lượng nước chữa cháy theo quy định."], C69)
    d.remove_khoan(21, "8")
    d.replace_diem(21, "9", "b", "Buộc duy trì đủ số lượng, bảo đảm yêu cầu kĩ thuật phương tiện chữa cháy thông dụng, dụng cụ phá dỡ thô sơ, trữ lượng nước chữa cháy đối với hành vi vi phạm quy định tại khoản 2 Điều này;")
    d.replace_diem(21, "9", "đ", "Buộc duy trì thiết bị thuộc hệ thống báo cháy, hệ thống báo cháy đối với hành vi vi phạm quy định tại điểm a khoản 4 và điểm a khoản 6 Điều này;")
    d.replace_diem(21, "9", "e", "Buộc duy trì thiết bị thuộc hệ thống chữa cháy, hệ thống chữa cháy đối với hành vi vi phạm quy định tại điểm b khoản 4 và điểm b khoản 6 Điều này.")
    d.remove_khoan(23, "6")
    d.remove_khoan(24, "3")
    d.replace_khoan(24, "6", ["6. Hình thức xử phạt bổ sung:", "Đình chỉ hoạt động từ 01 tháng đến 03 tháng đối với hành vi vi phạm quy định tại điểm b khoản 5 Điều này."])
    d.replace_diem(24, "7", "d", "Buộc duy trì lối thoát nạn hoặc đường thoát nạn của gian phòng, khu vực, nhà, công trình đối với hành vi vi phạm quy định tại điểm a khoản 4 và điểm a khoản 5 Điều này;")
    d.add_diem(24, "7", "đ", "Buộc bảo đảm đủ lối thoát nạn hoặc đường thoát nạn của gian phòng, khu vực, nhà, công trình đối với hành vi vi phạm quy định tại điểm b khoản 4 và điểm b khoản 5 Điều này.")
    d.replace_khoan(25, "2", ["2. Phạt tiền từ 5.000.000 đồng đến 7.000.000 đồng đối với hành vi không duy trì vật liệu ngăn cháy hoặc cửa ngăn cháy hoặc vách ngăn cháy hoặc màn ngăn cháy hoặc rèm ngăn cháy hoặc vật liệu chống cháy đã được trang bị, lắp đặt."], C69)
    d.replace_khoan(25, "4", ["4. Phạt tiền từ 20.000.000 đồng đến 25.000.000 đồng đối với hành vi không duy trì khoảng cách phòng cháy, chữa cháy giữa nhà, công trình."], C69)
    d.replace_khoan(25, "5", ["5. Phạt tiền từ 30.000.000 đồng đến 40.000.000 đồng đối với hành vi không trang bị, lắp đặt vật liệu ngăn cháy hoặc cửa ngăn cháy hoặc vách ngăn cháy hoặc màn ngăn cháy hoặc rèm ngăn cháy hoặc vật liệu chống cháy."], C69)
    d.replace_khoan(25, "8", ["8. Hình thức xử phạt bổ sung:", "Đình chỉ hoạt động từ 01 tháng đến 03 tháng đối với hành vi vi phạm quy định tại khoản 6 Điều này."])
    d.replace_diem(25, "9", "b", "Buộc duy trì, lắp đặt vật liệu ngăn cháy hoặc cửa ngăn cháy hoặc vách ngăn cháy hoặc màn ngăn cháy hoặc rèm ngăn cháy hoặc vật liệu chống cháy đối với hành vi vi phạm quy định tại khoản 2 và khoản 5 Điều này;")
    d.replace_diem(25, "9", "c", "Buộc duy trì khoảng cách phòng cháy, chữa cháy đối với hành vi vi phạm quy định tại khoản 4 Điều này;")
    d.remove_diem(25, "9", "d")


LINH_VUC = {
    "282/2025/NĐ-CP": "An ninh, trật tự, tệ nạn xã hội, bạo lực gia đình",
    "87/2026/NĐ-CP": "Văn hóa, quảng cáo",
    "283/2026/NĐ-CP": "Lao động, bảo hiểm xã hội, người lao động đi làm việc ở nước ngoài",
    "106/2025/NĐ-CP": "Phòng cháy, chữa cháy và cứu nạn, cứu hộ",
    "90/2026/NĐ-CP": "Y tế",
    "330/2026/NĐ-CP": "An ninh mạng, bảo vệ dữ liệu cá nhân",
    "341/2025/NĐ-CP": "Quyền tác giả, quyền liên quan",
    "174/2026/NĐ-CP": "Bưu chính, viễn thông, tần số, giao dịch điện tử, công nghệ thông tin",
}
PATCHES = {"106/2025/NĐ-CP": patch_106}
SUA_DOI = {"106/2025/NĐ-CP": ["69/2026/NĐ-CP ngày 06/3/2026 (hiệu lực 20/4/2026)", "347/2026/NĐ-CP ngày 08/9/2026 (hiệu lực 15/9/2026)"]}
