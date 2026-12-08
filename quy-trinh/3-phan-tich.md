# Bước 3 — Phân tích

Biến kết quả thành nhận định dùng được: lớp vướng đâu, em nào yếu gì, câu nào nhiều em sai.

## Mục đích

Tìm điểm nghẽn của lớp và điểm yếu của từng em, kèm căn cứ để giáo viên kiểm ở bước 4.

## Đầu vào

Bài đã nhập ở bước 1–2, bảng câu hỏi, cấu hình trong `ThongTin`.

## Việc AI làm

1. Tính theo [phan-tich.md](../quy-tac/phan-tich.md): tổng quan, theo phần, theo câu gốc, theo chủ đề, theo mức độ, điểm nghẽn, phương án nhiễu, điểm yếu từng em, học sinh cần chú ý.
2. Ghi `ChuDe`.
3. Đề xuất nhóm ngay ở bước này theo [chia-nhom.md](../quy-tac/chia-nhom.md), ghi `nhom_de_xuat` và `ly_do_nhom`.
4. Ghi `NhatKy`.
5. Trả kết quả theo [trinh-bay.md](../quy-tac/trinh-bay.md), kèm căn cứ cho từng nhận định.

## Việc giáo viên làm

Bước này giáo viên chưa quyết. Giáo viên đọc kết quả, ghi lại chỗ thấy chưa đúng để kiểm ở bước 4.

## Đầu ra và sheet

`ChuDe`, `KetQua.nhom_de_xuat`, `KetQua.ly_do_nhom`, `NhatKy`.

## Skill liên quan

`phan-tich-bai-kiem-tra`.

## Lỗi hay gặp

- **Nhẩm số.** Mọi con số phải từ kết quả chạy mã.
- **Phân tích trước khi chấm lại.** Chấm lại và đối chiếu trước.
- **Bỏ qua cảnh báo chủ đề trống.** Nói rõ chủ đề nào chưa gắn.
- **Đưa nhận định không có căn cứ.** Mỗi nhận định kèm số và câu liên quan.
