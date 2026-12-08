# Bước 2 — Chuẩn hóa và ẩn danh

Một định dạng duy nhất, một mã duy nhất cho mỗi em, không còn danh tính trong phân tích.

## Mục đích

Dữ liệu từ nhiều nguồn về cùng một chuẩn để so sánh được. Danh tính tách khỏi dữ liệu học tập.

## Đầu vào

File gốc (kể cả còn họ tên), Bảng mã hóa, Sổ theo dõi.

## Việc AI làm

1. Ẩn danh ngay trong môi trường chạy mã theo [an-toan.md](../quy-tac/an-toan.md): cả hai sheet OLM, cột `Họ tên` thay bằng mã `HS` + 4 chữ số, xóa `Số báo danh`, `Ngày sinh`, `Ghi chú`. Có bundle thì chạy `an_danh`; không có thì tự viết mã. Giáo viên gửi kèm Bảng mã hóa thì giữ mã cũ, em mới nhận mã tiếp theo.
2. Chuẩn hóa ngày `YYYY-MM-DD`, tỷ lệ 0–1, điểm là số.
3. Kiểm mã học sinh: đúng dạng `HS` + 4 chữ số, không trùng, không dùng lại.
4. Kiểm cột theo `../src/teacher_loop/schema.py`.
5. Kiểm ô trống, giá trị lạ, dòng trùng.
6. Ghi `NhatKy`.

## Việc giáo viên làm

- Quyết định trường hợp mơ hồ: trùng tên, thiếu số báo danh, học sinh chuyển lớp.
- Giữ Bảng mã hóa; gửi kèm khi muốn giữ mã cũ hoặc in bảng có tên.
- Xác nhận mã mới khi có học sinh mới.

## Đầu ra và sheet

`HocSinh`, `TraLoi`, `KetQua`, `NhatKy`. Agent có file: bản đã ẩn danh để ở `an-danh/`; `goc/` chỉ chứa file gốc có tên thật. AI trò chuyện trên web: trả giáo viên Bảng mã hóa để giữ.

## Skill liên quan

`an-toan-du-lieu`.

## Lỗi hay gặp

- **Dùng lại mã cũ.** Mã cấp tăng dần, không dùng lại kể cả khi em đã chuyển trường.
- **Để tên trong ghi chú.** Ghi chú tự do là chỗ hay lọt tên nhất.
- **Trộn ngày và chuỗi.** Ngày phải là ngày, không phải chuỗi.
- **Sửa dữ liệu gốc.** Không sửa file gốc; chỉ sửa bản trong sổ.
