# Bước 2 — Chuẩn hóa và ẩn danh

Một định dạng duy nhất, một mã duy nhất cho mỗi em, không còn danh tính.

## Mục đích

Dữ liệu từ nhiều nguồn về cùng một chuẩn để so sánh được. Danh tính tách khỏi dữ liệu học tập.

## Đầu vào

File gốc, Bảng mã hóa (trên máy giáo viên), Sổ theo dõi.

## Việc AI làm

1. Chuẩn hóa ngày `YYYY-MM-DD`, tỷ lệ 0–1, điểm là số.
2. Kiểm mã học sinh: đúng dạng `HS` + 4 chữ số, không trùng, không dùng lại.
3. Kiểm cột theo `../src/teacher_loop/schema.py`.
4. Kiểm ô trống, giá trị lạ, dòng trùng.
5. Ghi `NhatKy`.

## Việc giáo viên làm

- Quyết định trường hợp mơ hồ: trùng tên, thiếu số báo danh, học sinh chuyển lớp.
- Giữ Bảng mã hóa; không đưa nó cho AI.
- Xác nhận mã mới khi có học sinh mới.

## Đầu ra và sheet

`HocSinh`, `TraLoi`, `KetQua`, `NhatKy`. Bản đã ẩn danh để lưu ở thư mục `an-danh/`; `goc/` chỉ chứa file gốc có tên thật.

## Skill liên quan

`an-toan-du-lieu`.

## Lỗi hay gặp

- **Dùng lại mã cũ.** Mã cấp tăng dần, không dùng lại kể cả khi em đã chuyển trường.
- **Để tên trong ghi chú.** Ghi chú tự do là chỗ hay lọt tên nhất.
- **Trộn ngày và chuỗi.** Ngày phải là ngày, không phải chuỗi.
- **Sửa dữ liệu gốc.** Không sửa file gốc; chỉ sửa bản trong sổ.
