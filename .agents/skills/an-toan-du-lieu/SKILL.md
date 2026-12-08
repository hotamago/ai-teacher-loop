---
name: an-toan-du-lieu
description: Giữ danh tính học sinh ngoài AI: ẩn danh file kết quả có tên thật thành mã HS0001, gắn tên lại vào báo cáo để in. Dùng khi giáo viên đưa file có họ tên, ngày sinh, số báo danh; nói "ẩn danh", "file điểm có tên học sinh", "in bảng điểm có tên", "gắn tên lại", hoặc khi cần đưa dữ liệu học sinh vào AI trò chuyện trên web.
---

# An toàn dữ liệu

Đưa dữ liệu học sinh vào AI mà không lộ danh tính. Tên thật chỉ nằm trong Bảng mã hóa trên máy giáo viên; mọi thứ AI đọc chỉ có mã `HS0001`. Đây là bước 2 (Chuẩn hóa và ẩn danh) của quy trình, và là điều kiện trước mọi việc khác. Quy tắc đầy đủ ở `quy-tac/an-toan.md`.

## Cần có

- **File kết quả gốc** có tên thật, hoặc file đã ẩn danh. File OLM có hai sheet `KếtQuảThi` và `ketquathi_DS`, cả hai đều có họ tên, số báo danh, ngày sinh.
- **Bảng mã hóa** `bang-ma-hoa.xlsx`, sheet `MaHoa`. Chỉ nằm trên máy giáo viên, không bao giờ đưa cho AI trò chuyện.
- **Sổ theo dõi.** Chưa có thì tạo mới, xem `bo-nho/README.md`.

## Hai tình huống

### Tình huống 1: agent chạy trên máy giáo viên

Agent có quyền đọc ghi file, ví dụ Codex, Claude Code, Gemini CLI, hoặc app gắn MCP.

1. Xác nhận thư mục dữ liệu. Chưa có thì `teacher-loop khoi-tao <thư mục>`.
2. Chạy `an_danh`: đọc file có tên thật, cập nhật Bảng mã hóa, chép file gốc vào `goc/`, ghi bản đã ẩn danh ra `an-danh/` cho cả hai sheet. Không tự mở Bảng mã hóa hay thư mục `goc/`; công cụ làm việc đó. Làm tiếp với file trong `an-danh/`.
3. Kiểm bản đã ẩn danh: cột `Họ tên` chỉ còn mã `HS`; `Số báo danh`, `Ngày sinh`, `Ghi chú` đã trống; cả hai sheet đều đã ẩn danh.
4. Làm tiếp với bản đã ẩn danh: `nhap_bai`, `phan_tich_bai`…
5. Khi cần bản để in: chạy `gan_ten` trên file báo cáo, ghi ra `ban-in/`. Bản này ở lại máy giáo viên, không tải lên đâu.

### Tình huống 2: AI trò chuyện trên web

AI web không chạy được trên máy giáo viên, nên giáo viên phải ẩn danh trước khi tải lên.

1. **Từ chối phân tích file còn tên thật.** Nói rõ lý do: tên, ngày sinh, số báo danh là dữ liệu nhạy cảm, không được đưa lên AI.
2. **Ưu tiên công cụ.** Nếu máy giáo viên cài được, hướng dẫn cài `uv` rồi chạy `uvx --from git+https://github.com/hotamago/ai-teacher-loop teacher-loop an-danh <file>`. Công cụ tự làm cả hai sheet, cập nhật Bảng mã hóa, giữ mã ổn định qua các bài.
3. **Chỉ có Excel thì làm tay.** Nói thật với giáo viên: làm tay mất công và dễ sót, chỉ nên làm khi không cài được công cụ. Làm theo mục dưới.

#### Làm tay bằng Excel

Nguyên tắc:

- **Không xóa, không chèn cột trong file cuối.** Công cụ đọc file theo bố cục cột; chỉ thay giá trị ô và xóa nội dung, giữ nguyên cột và tiêu đề. Cột tạm để tính thì xóa trước khi lưu.
- **Cột `Họ tên` giữ nguyên tên cột, chỉ thay giá trị bằng mã `HS0001`…** Công cụ đọc hiểu cột `Họ tên` chứa mã `HS` là file đã ẩn danh.
- **Một em một mã, dùng ở cả hai sheet và mọi bài sau.** Mã lấy từ Bảng mã hóa, không cấp lại.

**Bước 1. Chuẩn bị Bảng mã hóa** (một lần, dùng cho mọi bài sau):

1. Mở `bang-ma-hoa.xlsx`; chưa có thì tạo từ mẫu `mau/bang-ma-hoa.xlsx`. Sheet `MaHoa` có các cột `ma_hs`, `ho_ten`, `lop`, `so_bao_danh`, `ngay_sinh`, `ghi_chu`.
2. Chép họ tên, lớp, số báo danh, ngày sinh từ file kết quả sang các cột tương ứng. Học sinh mới thì thêm dòng ở cuối.
3. Cấp mã: học sinh mới nhận mã tiếp theo `HS0001`, `HS0002`… theo thứ tự, không dùng lại mã đã cấp. Học sinh đã có mã thì giữ nguyên mã cũ.

**Bước 2. Thay họ tên bằng mã trong từng sheet.** Mở cả hai file cùng lúc.

1. Trong file kết quả, bấm chuột phải vào tên sheet ở cuối cửa sổ, chọn Insert > Worksheet, đổi tên sheet mới thành `tam`. Chép cả tiêu đề từ Bảng mã hóa: cột `ho_ten` vào cột A, cột `lop` vào cột B, cột `ma_hs` vào cột D (dán giá trị).
2. Ô C2 gõ `=A2&"|"&B2`, kéo xuống hết dòng. Cột C là khóa họ tên + lớp.
3. Về sheet kết quả, thêm cột tạm ở cuối bảng (ví dụ cột ZZ). Ô đầu dữ liệu (dòng 4 với file OLM) gõ `=B4&"|"&F4`, kéo xuống. Thêm cột tạm ZY: dòng 4 gõ `=VLOOKUP(ZZ4, tam!$C:$D, 2, FALSE)`, kéo xuống.
4. Copy cột ZY, dán vào cột `Họ tên` bằng Paste Special > Values (dán giá trị). Xóa hai cột tạm ZZ, ZY.
5. Làm lại bước 3–4 cho sheet thứ hai.
6. Bấm chuột phải vào tên sheet `tam`, chọn Delete, trước khi lưu.

Ghi chú cho người làm:

- Cột B là `Họ tên`, cột F là `Lớp` trong file OLM. File nguồn khác thì thay bằng đúng cột của file đó.
- Thấy `#N/A`: em đó chưa có trong Bảng mã hóa. Thêm dòng, cấp mã, rồi kéo lại công thức.
- Có Excel 2021 hoặc Microsoft 365 thì thay VLOOKUP bằng `=XLOOKUP(ZZ4, tam!$C:$C, tam!$D:$D, "không tìm thấy")`.
- Lớp có hai em trùng họ tên thì khóa họ tên + lớp bị trùng: kiểm bằng số báo danh và xử lý tay hai em đó.

**Bước 3. Xóa nội dung còn lại.** Ở cả hai sheet, xóa nội dung (giữ cột và tiêu đề) của `Số báo danh`, `Ngày sinh`, và `Ghi chú` nếu có thông tin cá nhân. Các cột còn lại giữ nguyên.

**Bước 4. Lưu và kiểm.** Lưu thành file mới, ví dụ ket-qua-da-an-danh.xlsx. Kiểm: cột `Họ tên` chỉ còn mã `HS`; `Số báo danh`, `Ngày sinh`, `Ghi chú` trống; cùng một em cùng một mã ở cả hai sheet; dùng Find (Ctrl+F) tìm vài họ tên cũ, không còn.

Sau khi có bản ẩn danh, kiểm lần cuối: không còn tên, ngày sinh, số báo danh, email, số điện thoại ở cả hai sheet. Có nghi ngờ thì hỏi giáo viên. Rồi làm tiếp quy trình bình thường.

Làm bằng công cụ có trong môi trường của bạn:

| Môi trường | Cách làm |
| --- | --- |
| MCP | `an_danh`, rồi `gan_ten` khi cần bản để in |
| Lệnh | `teacher-loop an-danh …`, `teacher-loop gan-ten …` (xem `--help`) |
| Chỉ chạy được mã | giáo viên chạy `python teacher_loop_bundle.py an-danh …` trên máy mình; AI web không tự ẩn danh được vì đã thấy tên |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; file để tải về, không dán dữ liệu vào chat.

- Bản đã ẩn danh cả hai sheet trong `an-danh/` để tải lên, kèm số học sinh và số mã đã cấp.
- Hướng dẫn ngắn để giáo viên tự ẩn danh lần sau.
- Khi cần in: bản có tên, nhắc giáo viên giữ file này trên máy.

## Kiểm trước khi trả

- Cả hai sheet đã ẩn danh: cột `Họ tên` chỉ còn mã `HS`, không còn tên.
- `Số báo danh`, `Ngày sinh`, `Ghi chú` trống, cột vẫn giữ.
- Cùng một em cùng một mã ở cả hai sheet; mã đúng 4 chữ số, cấp tăng dần, không trùng.
- Bảng mã hóa không bị tải lên, không bị dán vào chat.
- Đã nói rõ với giáo viên file nào để tải lên, file nào giữ lại.
