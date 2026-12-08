---
name: phan-tich-bai-kiem-tra
description: Phân tích kết quả một bài kiểm tra theo từng câu và từng học sinh, tìm điểm nghẽn của lớp, điểm yếu của từng em, phương án nhiễu, rồi ghi vào Sổ theo dõi. Dùng khi giáo viên đưa file điểm hoặc kết quả từng câu (OLM, Azota, Google Forms, chấm tay) và muốn biết lớp vướng ở đâu, em nào yếu phần nào, câu nào nhiều em sai.
---

# Phân tích bài kiểm tra

Biến kết quả một bài kiểm tra thành nhận định giáo viên dùng được ngay: lớp vướng chủ đề nào, từng em yếu phần nào, câu nào nhiều em sai và sai vào phương án nào. Đây là bước 3 (Phân tích) của quy trình, ngay sau đó là bước 4: giáo viên kiểm chứng. Chi tiết bước này ở `quy-trinh/3-phan-tich.md`.

## Cần có

- **Kết quả từng câu.** Có tên thật thì tự ẩn danh theo `an-toan-du-lieu` trước khi phân tích; không dừng, không bảo giáo viên chạy lệnh hay làm tay.
- **Bảng câu hỏi** gắn mỗi câu với chủ đề và mức độ. Chưa có thì vẫn phân tích được theo câu, nhưng nói rõ là chưa phân tích theo chủ đề, và đề nghị làm theo `lap-bang-cau-hoi`.
- **Sổ theo dõi.** Chưa có thì tạo mới, xem `bo-nho/README.md`.

## Các bước

1. **Đọc sổ.** Chạy `so_doc` hoặc mở sổ; lấy cấu hình trong `ThongTin` (luật chấm, ngưỡng, tên nhóm) và xem bài này đã có trong sổ chưa.
2. **Nhập bài và chấm lại.** Ghi `BaiKiemTra`, `TraLoi`, `KetQua`, và `CauHoi` nếu có bảng câu hỏi. Chấm theo `quy-tac/cham-diem.md`, đối chiếu với điểm gốc. Lệch thì dừng, báo những em lệch, và hỏi lại luật chấm.
3. **Phân tích** theo `quy-tac/phan-tich.md`: tổng quan, theo phần, theo câu, theo chủ đề, theo mức độ, điểm nghẽn, phương án nhiễu, điểm yếu từng em, học sinh cần chú ý.
4. **Ghi sổ.** Ghi `ChuDe`, thêm một dòng `NhatKy`.
5. **Trả kết quả** theo mục dưới, rồi mời giáo viên kiểm chứng.

Làm các bước bằng công cụ có trong môi trường của bạn:

| Môi trường | Cách làm |
| --- | --- |
| MCP | `nhap_bai`, rồi `phan_tich_bai` |
| Lệnh | `teacher-loop nhap-bai …`, rồi `teacher-loop phan-tich-bai …` (xem `--help`) |
| Chỉ chạy được mã | có `cong-cu/teacher_loop_bundle.py` thì chạy `an_danh_file`, `cham_diem`, `phan_tich_ket_qua`, `chia_nhom_de_xuat`; không có thì tự viết mã theo `quy-tac/` |

## Trả cho giáo viên

Trong khung chat chỉ trả tối đa khoảng 25 dòng, theo thứ tự:

1. Một câu kết luận: lớp làm thế nào, vướng nhất ở đâu.
2. Bảng điểm nghẽn ngắn: chủ đề, tỷ lệ đúng.
3. Câu nhiều em sai và phương án nhiễu, kèm một câu đoán nguyên nhân. Ghi rõ đó là phỏng đoán để giáo viên kiểm.
4. Danh sách em cần chú ý: mã, điểm, điểm yếu.
5. Link báo cáo đầy đủ dạng Word hoặc Excel, bằng `xuat_bao_cao`. Toàn bộ bảng chi tiết để trong file, không dán vào chat.

Danh sách em cần chú ý lấy nguyên từ `hoc_sinh_can_chu_y` trong kết quả `phan_tich_bai`: nhóm 1 có điểm thuộc nhóm thấp nhất của lớp (10% số học sinh, ít nhất 3 em), mỗi em kèm điểm yếu từ `ChuDe` của chính em. Không tự đặt ngưỡng khác, không gán chung một nội dung cho mọi em; em không có điểm yếu đủ căn cứ thì ghi "chưa đủ căn cứ".

Kết thúc bằng việc giáo viên cần làm ở bước kiểm chứng: xem nhận định có đúng với hiểu biết của họ về lớp không, sửa chỗ nào chưa đúng. Có thể làm tiếp `phan-nhom-can-thiep`.

## Kiểm trước khi trả

- Mọi con số lấy từ kết quả chạy mã, không gõ tay.
- Điểm chấm lại khớp điểm gốc với mọi học sinh.
- Không có họ tên hay số báo danh nào trong câu trả lời.
- Sổ đã được ghi, hoặc đã trả file sổ mới cho giáo viên.
- Danh sách em cần chú ý lấy từ `hoc_sinh_can_chu_y`, không tự đặt ngưỡng.
