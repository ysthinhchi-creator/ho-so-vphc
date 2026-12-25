# Nhật ký cập nhật thư viện hành vi vi phạm

## 2026-12-08 — Chạy tự động hằng ngày (không có thay đổi dữ liệu)

### Tình trạng từng nghị định (nguồn tra cứu: Lawgical)
| Nghị định | Tình trạng | Số hành vi |
|---|---|---|
| 282/2025/NĐ-CP | Hết hiệu lực một phần (đã vá NĐ 347/2026) | 529 |
| 87/2026/NĐ-CP | Còn hiệu lực | 528 |
| 283/2026/NĐ-CP | Còn hiệu lực | 80 |
| 106/2025/NĐ-CP | Hết hiệu lực một phần (đã vá NĐ 69/2026, 347/2026) | 162 |
| 90/2026/NĐ-CP | Còn hiệu lực | 352 |
| 330/2026/NĐ-CP | Còn hiệu lực | 561 |
| 174/2026/NĐ-CP | Còn hiệu lực | 941 |
| 341/2025/NĐ-CP | Còn hiệu lực | 193 |

Tra cứu "sửa đổi, bổ sung" cho 282/2025, 330/2026, 174/2026, 87/2026, 90/2026: không thấy nghị định sửa đổi mới ngoài những văn bản đã ghi nhận (347/2026, 69/2026, 17/2026, 348/2025). Chưa tra riêng lại 283/2026 và 341/2025 trong lần này (lần trước không có sửa đổi).

### Thay đổi đã áp dụng
Không có. Không sao lưu, không dựng lại.

### Kiểm tra chất lượng
- `luat.load_all()` nạp đủ 8 văn bản; không entry `hanh_vi` rỗng; số hành vi khớp lần trước.
- Khóa (điều, khoản, điểm) trùng: 174/2026 có 12, 87/2026 có 1 (các ý nhỏ cùng điểm, tồn tại từ trước, không sửa).

### Sắp có hiệu lực
- NĐ 401/2026/NĐ-CP (công nghiệp công nghệ số): 22/12/2026.

### Cần người duyệt
- NĐ 311/2026/NĐ-CP (sửa NĐ 189/2025 về thẩm quyền), NĐ 17/2026, NĐ 348/2025: như các ngày trước, chỉ liên quan thẩm quyền/dẫn chiếu.

### Đề xuất nạp thêm (CHƯA nạp)
Giữ nguyên danh sách ngày 06–07/12 (391/2026 đặt cược; 401/2026; 363/2026; 412/2026; 238/2026 + 168/2024 giao thông đường bộ; 285/2026 thể thao; 76/2026 bình đẳng giới; 146/2026; 246/2026; 204/2026; 98/2026; 336/2025). Phát hiện mới trong lần tra này (chưa xác minh thẩm quyền CAND): 362/2026 (thống kê), 288/2026 (kế hoạch đầu tư), 281/2026 (đất đai), 291/2026 (thuế, hóa đơn), 228/2026 (đo đạc bản đồ), 183/2026 (thiên tai, thủy lợi, đê điều), 78/2026 (bảo hiểm).

## 2026-12-07 — Chạy tự động hằng ngày (không có thay đổi dữ liệu)

### Tình trạng từng nghị định (nguồn tra cứu: Lawgical)
| Nghị định | Tình trạng | Số hành vi | Ghi chú |
|---|---|---|---|
| 282/2025/NĐ-CP | Hết hiệu lực một phần | 529 | Đã vá NĐ 347/2026 từ trước; không thấy nghị định sửa đổi mới |
| 87/2026/NĐ-CP | Còn hiệu lực | 528 | Không thấy nghị định sửa đổi |
| 283/2026/NĐ-CP | Còn hiệu lực | 80 | Không thấy NĐ sửa đổi nội dung. NĐ 311/2026/NĐ-CP (sửa NĐ 189/2025 về thẩm quyền xử phạt) có thể là văn bản kích hoạt Điều 66 k2 về thẩm quyền Cục trưởng Cục Tiền lương và BHXH — không thuộc Công an, không ảnh hưởng dữ liệu |
| 106/2025/NĐ-CP | Hết hiệu lực một phần | 162 | Đã vá NĐ 69/2026 và NĐ 347/2026; không có thay đổi mới |
| 90/2026/NĐ-CP | Còn hiệu lực | 352 | Không thấy nghị định sửa đổi |
| 330/2026/NĐ-CP | Còn hiệu lực | 561 | Không thấy nghị định sửa đổi |
| 174/2026/NĐ-CP | Còn hiệu lực | 941 | Không thấy nghị định sửa đổi |
| 341/2025/NĐ-CP | Còn hiệu lực | 193 | Không thấy nghị định sửa đổi |

### Thay đổi đã áp dụng
Không có. Không sao lưu, không dựng lại.

### Kiểm tra chất lượng
- `luat.load_all()` nạp đủ 8 văn bản, không có dòng "BỎ QUA".
- Không entry có `hanh_vi` rỗng; số hành vi khớp lần chạy trước.

### Sắp có hiệu lực
- NĐ 401/2026/NĐ-CP (công nghiệp công nghệ số): hiệu lực 22/12/2026.

### Cần người duyệt
- NĐ 311/2026/NĐ-CP (sửa NĐ 189/2025 về thẩm quyền xử phạt): chưa đọc kỹ phần liên quan Công an; nếu cần thì kiểm tra thẩm quyền CAND trong các nghị định đã nạp.
- NĐ 17/2026 và NĐ 348/2025: chỉ dẫn chiếu/thẩm quyền, như đã ghi nhận trước đó.

### Đề xuất nạp thêm (CHƯA nạp, chờ người dùng quyết định)
Giữ nguyên danh sách ngày 06/12 (391/2026, 363/2026, 412/2026, 401/2026, 238/2026 + 168/2024, 285/2026, 146/2026, 246/2026, 204/2026, 98/2026, 336/2025). Bổ sung phát hiện mới:
| Số ký hiệu | Lĩnh vực | Thẩm quyền CAND |
|---|---|---|
| 76/2026/NĐ-CP | Sửa NĐ 125/2021 bình đẳng giới | Có (Điều 17) |
| 285/2026/NĐ-CP | Thể thao | Có (Điều 27 k1) |
| 363/2026/NĐ-CP | Dữ liệu | Chưa xác minh |
| 246/2026/NĐ-CP | Thủy sản | Chưa thấy CAND trong đoạn tra cứu |
| 133/2026, 02/2026, 265/2026, 132/2026 | Điện lực; phí - lệ phí; tiết kiệm chống lãng phí; kế toán kiểm toán | Chưa xác minh (thường chỉ lập biên bản) |

Ghi chú: không có thay đổi dữ liệu nên không cần tắt/mở lại công cụ.

## 2026-12-06 — Chạy tự động hằng ngày (không có thay đổi dữ liệu)

### Tình trạng từng nghị định (nguồn tra cứu: Lawgical)
| Nghị định | Tình trạng | Số hành vi | Ghi chú |
|---|---|---|---|
| 282/2025/NĐ-CP | Hết hiệu lực một phần | 529 | Đã vá NĐ 347/2026 (hiệu lực 15/9/2026) từ trước; đối chiếu Điều 3 k6, Điều 8 k2 đ, Điều 10, Điều 15, Điều 16 đúng |
| 87/2026/NĐ-CP | Còn hiệu lực (từ 15/5/2026) | 528 | Không thấy nghị định sửa đổi |
| 283/2026/NĐ-CP | Còn hiệu lực (từ 10/9/2026) | 80 | Không thấy nghị định sửa đổi. Lưu ý Điều 66: thẩm quyền Cục trưởng Cục Tiền lương và BHXH (Điều 61 k2, Điều 63 k11) chỉ hiệu lực khi có NĐ sửa đổi NĐ 189/2025 — không ảnh hưởng thẩm quyền Công an |
| 106/2025/NĐ-CP | Hết hiệu lực một phần | 162 | Đã vá NĐ 69/2026 và NĐ 347/2026 |
| 90/2026/NĐ-CP | Còn hiệu lực | 352 | Không thấy nghị định sửa đổi |
| 330/2026/NĐ-CP | Còn hiệu lực | 561 | Không thấy nghị định sửa đổi |
| 174/2026/NĐ-CP | Còn hiệu lực | 941 | Không thấy nghị định sửa đổi |
| 341/2025/NĐ-CP | Còn hiệu lực | 193 | Không thấy nghị định sửa đổi |

### Thay đổi đã áp dụng
Không có. Không sao lưu, không dựng lại.

### Kiểm tra chất lượng
- `luat.load_all()` nạp đủ 8 văn bản, không có dòng "BỎ QUA".
- Không entry rỗng, `fine` hợp lệ, `hieu_luc` đúng.
- Khóa (điều, khoản, điểm) trùng: 174/2026 có 12, 87/2026 có 1. Đã kiểm tra: nội dung khác nhau (các tiết/ý nhỏ của cùng điểm, ví dụ Điều 46 k1 điểm a, b, c của 174/2026; Điều 67 k2 điểm d của 87/2026), không phải bản trùng. Tồn tại từ trước, không sửa.

### Sắp có hiệu lực
- NĐ 401/2026/NĐ-CP (công nghiệp công nghệ số) có hiệu lực 22/12/2026 (xem mục đề xuất).

### Cần người duyệt
- NĐ 17/2026/NĐ-CP (sửa NĐ 162/2018 về hàng không dân dụng, có nhắc NĐ 282/2025 ở phần thẩm quyền) và NĐ 348/2025/NĐ-CP (du lịch; Điều 7 khoản 13a dẫn chiếu điểm d khoản 9 Điều 21 NĐ 282/2025): chỉ dẫn chiếu/thẩm quyền, chưa thấy sửa nội dung hành vi, mức phạt của NĐ 282/2025. Nên xác nhận thủ công nếu cần.
- Chưa tìm thấy VBHN hợp nhất cho các nghị định đang dùng.

### Đề xuất nạp thêm (CHƯA nạp, chờ người dùng quyết định)
| Số ký hiệu | Lĩnh vực | Hiệu lực | Thẩm quyền CAND |
|---|---|---|---|
| 391/2026/NĐ-CP (ban hành 20/10/2026) | Kinh doanh đặt cược, trò chơi có thưởng | 05/12/2026 (đã hiệu lực) | Có (Điều 59) |
| 363/2026/NĐ-CP (19/09/2026) | Dữ liệu | 11/11/2026 | Chưa xác minh |
| 412/2026/NĐ-CP (14/11/2026) | Bảo vệ môi trường | 14/11/2026 | Chưa xác minh (thường có) |
| 401/2026/NĐ-CP (04/11/2026) | Công nghiệp công nghệ số | 22/12/2026 (sắp hiệu lực) | Có (Điều 20) |
| 238/2026/NĐ-CP | Sửa NĐ 168/2024 giao thông đường bộ | chưa xác minh | Có (Điều 43); nạp cùng 168/2024/NĐ-CP |
| 168/2024/NĐ-CP | Giao thông đường bộ, trừ điểm GPLX | đang hiệu lực | Có |
| 285/2026/NĐ-CP | Sửa NĐ 46/2019 thể thao | chưa xác minh | Có (Điều 24) |
| 146/2026/NĐ-CP | Lâm nghiệp | chưa xác minh | Chưa xác minh |
| 246/2026/NĐ-CP | Thủy sản | chưa xác minh | Chưa xác minh |
| 204/2026/NĐ-CP | Thú y | chưa tìm thấy trong lần tra này | Chưa xác minh |
| 98/2026/NĐ-CP | Bảo trợ xã hội, trẻ em | chưa xác minh | Chưa xác minh |
| 336/2025/NĐ-CP | Hoạt động đường bộ | chưa xác minh | Chưa xác minh |

Ghi chú: dữ liệu chỉ hiện trong công cụ sau khi người dùng tắt và mở lại công cụ (lần này không có thay đổi dữ liệu).

## 09/12/2026 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Kiểm tra chất lượng: luat.load_all() nạp 8 nghị định, không có dòng "BỎ QUA". Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346) theo thứ tự nạp.
- Thay đổi dữ liệu: không có.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục đã ghi trước đó).
## 12/12/2026 15:45 - Ngày chẵn, tra 283/2026 (k=2)
- Mục đã tra: 1 lượt Lawgical search_legal_docs "sửa đổi, bổ sung Nghị định số 283/2026/NĐ-CP".
- Kết quả: NĐ 283/2026/NĐ-CP (lao động, BHXH) có hiệu lực từ 10/09/2026; không thấy nghị định/VBHN nào sửa đổi, bổ sung hay thay thế. Điều 66 có các mốc hiệu lực riêng: khoản 2 (thẩm quyền Cục trưởng Cục Tiền lương và BHXH, k2 Điều 61 và k11 Điều 63) chỉ hiệu lực khi NĐ sửa đổi NĐ 189/2025 có hiệu lực; khoản 3 (điểm e, g, h k2 Điều 7 và Điều 14) có mốc hiệu lực riêng, kết quả tra bị cắt nên chưa đọc được ngày.
- Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346). luat.load_all() nạp đủ 8 văn bản, không có dòng "BỎ QUA".
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Cần người duyệt: kiểm tra ngày hiệu lực khoản 3 Điều 66 NĐ 283/2026 (điểm e, g, h k2 Điều 7 và Điều 14) xem đã đến hạn chưa, và việc thư viện có đang nạp các điều đó sớm hơn hiệu lực không.
- Sắp có hiệu lực / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước).

## 13/12/2026 13:11 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục đã ghi trước đó).

## 14/12/2026 17:05 - Ngày chẵn, k=3 (NĐ 106/2025), Lawgical hết hạn mức
- Mục đã tra: 1 lượt search_legal_docs "sửa đổi, bổ sung Nghị định số 106/2025/NĐ-CP" bị từ chối: đã dùng hết 8/8 lượt miễn phí hôm nay. Không thử lại. Chưa xác minh được tình trạng 106/2025.
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA".
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước). Lưu ý: hạn mức Lawgical đang cạn, cân nhắc gói trả phí hoặc chuyển nguồn khác.

## 15/12/2026 18:15 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước). Mục 106/2025 chưa xác minh được từ 14/12 do hết hạn mức; ngày chẵn kế tiếp (16/12) sẽ có k khác theo vòng xoay.

## 16/12/2026 14:50 - Ngày chẵn, tra 90/2026 (k=4)
- Mục đã tra: 1 lượt Lawgical search_legal_docs "sửa đổi, bổ sung Nghị định số 90/2026/NĐ-CP".
- Kết quả: NĐ 90/2026/NĐ-CP (xử phạt VPHC lĩnh vực y tế) có hiệu lực từ 15/05/2026 (Điều 115), thay thế NĐ 117/2020/NĐ-CP. Không thấy nghị định/VBHN nào sửa đổi, bổ sung hay thay thế. Các kết quả khác là văn bản không liên quan (số trùng 90/2026 của địa phương, thông tư BCA).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA". Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước). Mục 106/2025 vẫn chưa xác minh từ 14/12 (hết hạn mức); k=5 (18/12) sẽ tra 330/2026.

## 17/12/2026 11:30 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA". Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục đã ghi trước đó). Mục 106/2025 vẫn chưa xác minh; k=5 (18/12) sẽ tra 330/2026.

## 18/12/2026 - Ngày chẵn, tra 330/2026 (k=5)
- Mục đã tra: 1 lượt Lawgical search_legal_docs "sửa đổi, bổ sung Nghị định số 330/2026/NĐ-CP".
- Kết quả: NĐ 330/2026/NĐ-CP (an ninh mạng, bảo vệ dữ liệu cá nhân) có hiệu lực từ 19/08/2026 (Điều 80). Không thấy nghị định/VBHN nào sửa đổi, bổ sung hay thay thế (các kết quả khác không liên quan).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA".
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước; 106/2025 vẫn chưa xác minh từ 14/12, 283/2026 khoản 3 Điều 66 vẫn cần người duyệt).

## 21/12/2026 20:03 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA". Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước; 106/2025 vẫn chưa xác minh, 283/2026 khoản 3 Điều 66 vẫn cần người duyệt).

## 23/12/2026 10:06 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical, tiết kiệm hạn mức).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA". Số hành vi: 162 / 941 / 529 / 80 / 561 / 193 / 528 / 352 (tổng 3.346).
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục trước; 106/2025 vẫn chưa xác minh, 283/2026 khoản 3 Điều 66 vẫn cần người duyệt).

## 24/12/2026 09:13 - Ngày chẵn, k=8 (tìm nghị định mới), Lawgical hết hạn mức 30 ngày
- Mục đã tra: 1 lượt search_legal_docs bị từ chối: đã dùng 50/50 lượt/30 ngày, mở lại lúc 09:54 ngày 07/01/2027. Không thử lại. Đến mốc đó các lần chạy ngày chẵn không nên gọi Lawgical. Thay bằng 1 lượt tìm web (không tốn hạn mức; chỉ là báo chí/trang tổng hợp, chưa đối chiếu văn bản gốc).
- Thư mục công cụ nay ở C:\Users\laptop go 3\OneDrive\Desktop\Xử phạt VPHC\Công cụ đồng bộ (đường dẫn Desktop cũ trong lịch chạy không còn).
- Kiểm tra chất lượng: luat.load_all() nạp 8 văn bản, không có dòng "BỎ QUA"; không entry hanh_vi rỗng. Số hành vi: 106/2025: 162; 174/2026: 941; 282/2025: 529; 283/2026: 80; 330/2026: 561; 341/2025: 193; 87/2026: 528; 90/2026: 352 (tổng 3.346).
- Tình trạng hiệu lực: không xác minh lại được từ nguồn chính thống trong lần chạy này. 106/2025 vẫn chưa xác minh từ 14/12.
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Đã rõ (đóng mục Cần người duyệt ngày 12/12): NĐ 283/2026 Điều 66 k3 (điểm e, g, h k2 Điều 7 và Điều 14) hiệu lực theo điều kiện; thư viện không nạp Điều 7 và Điều 14 nên không ảnh hưởng.
- Cần người duyệt: NĐ 311/2026/NĐ-CP (sửa NĐ 189/2025, thẩm quyền xử phạt của CAND, theo nguồn web hiệu lực 26/9/2026): nên đối chiếu chức danh có thẩm quyền đang dùng trong biểu mẫu/công cụ.
- Đề xuất nạp thêm: NĐ 401/2026 (công nghiệp công nghệ số) đã đến ngày hiệu lực 22/12/2026; NĐ 412/2026 (môi trường): theo nguồn web, CAND có thẩm quyền (Điều 77 k1 điểm d), cần đối chiếu bản gốc. Các mục khác giữ nguyên.

## 25/12/2026 17:48 - Ngày lẻ, không tra cứu
- Mục đã tra: ngày lẻ, không tra (không gọi Lawgical). Hạn mức 50 lượt/30 ngày đã hết, theo lần tra 24/12 mở lại lúc 09:54 ngày 07/01/2027.
- Kiểm tra chất lượng: luat.load_all() chạy không in dòng "BỎ QUA"; không entry hanh_vi rỗng, không entry trùng hoàn toàn. Số hành vi: 106/2025: 162; 174/2026: 941; 282/2025: 529; 283/2026: 80; 330/2026: 561; 341/2025: 193; 87/2026: 528; 90/2026: 352 (tổng 3.346).
- Ghi nhận: 282-2025-NĐ-CP.json có thời điểm sửa 24/12/2026 22:24 (sau mục nhật ký trước), số hành vi không đổi; lần chạy này không thực hiện thay đổi đó.
- Tình trạng hiệu lực: không xác minh trong lần chạy này.
- Thay đổi dữ liệu: không có. Không sao lưu, không dựng lại.
- Sắp có hiệu lực / Cần người duyệt / Đề xuất nạp thêm: không thêm mục mới (giữ nguyên các mục ngày 24/12; 106/2025 vẫn chưa xác minh từ 14/12).
