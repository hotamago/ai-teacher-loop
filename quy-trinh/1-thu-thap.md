# Bước 1 — Thu thập

Đưa dữ liệu học tập vào Sổ theo dõi, đã ẩn danh, đúng định dạng.

## Mục đích

Có đủ dữ liệu để phân tích: kết quả từng câu của một bài, bảng câu hỏi, danh sách học sinh. Không có bước này thì các bước sau không có gì để làm.

## Đầu vào

- File kết quả: OLM, Azota, Google Forms, chấm tay. Mẫu OLM ở `../tests/fixtures/olm-ket-qua-mau.xlsx`.
- Bảng câu hỏi: mẫu ở `../tests/fixtures/bang-cau-hoi-mau.xlsx`.
- Sổ theo dõi: có rồi thì dùng, chưa có thì tạo từ `../mau/so-theo-doi.xlsx`.
- Bảng mã hóa: chỉ trên máy giáo viên.

## Việc AI làm

1. Kiểm file có tên thật không. Có thì dừng, hướng dẫn ẩn danh theo [an-toan.md](../quy-tac/an-toan.md).
2. Nhận diện định dạng, tìm cột theo tiêu đề chứ không theo vị trí.
3. Nhập bài: ghi `BaiKiemTra`, `CauHoi` nếu có, `TraLoi`, `KetQua`.
4. Chấm lại theo [cham-diem.md](../quy-tac/cham-diem.md), đối chiếu `diem_goc`.
5. Ghép học sinh giữa các bài: trùng số báo danh và lớp; không có thì so họ tên đã chuẩn hóa cộng lớp. Mơ hồ thì liệt kê, không đoán.
6. Ghi `NhatKy`.

## Việc giáo viên làm

- Quyết định bài nào, lớp nào, luật chấm nào.
- Ẩn danh trước khi đưa file, hoặc chạy `an_danh` trên máy mình.
- Xác nhận các trường hợp ghép học sinh mơ hồ.
- Xác nhận luật chấm khi AI báo lệch điểm.

## Đầu ra và sheet

`ThongTin` (cấu hình), `HocSinh`, `BaiKiemTra`, `CauHoi`, `TraLoi`, `KetQua`, `NhatKy`.

## Skill liên quan

`an-toan-du-lieu`, `lap-bang-cau-hoi`, `phan-tich-bai-kiem-tra`.

## Lỗi hay gặp

- **Nhận file có tên.** Không phân tích; ẩn danh trước.
- **Tìm cột theo vị trí.** File xuất hay đổi thứ tự cột; tìm theo tiêu đề.
- **Bỏ cột dự phòng.** Cột không có `D`/`S` trong một mã đề thì bỏ qua với mã đề đó, không bỏ với mã đề khác.
- **Đoán khi ghép học sinh mơ hồ.** Liệt kê cho giáo viên quyết.
- **Nhập xong không chấm lại.** Luôn đối chiếu `diem_goc` trước khi phân tích.
