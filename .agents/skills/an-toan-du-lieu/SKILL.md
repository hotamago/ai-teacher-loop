---
name: an-toan-du-lieu
description: Giữ danh tính học sinh ngoài trả lời của AI: ẩn danh file kết quả có tên thật thành mã HS0001, gắn tên lại vào báo cáo để in. Dùng khi giáo viên đưa file có họ tên, ngày sinh, số báo danh; nói "ẩn danh", "file điểm có tên học sinh", "in bảng điểm có tên", "gắn tên lại", hoặc khi cần đưa dữ liệu học sinh vào AI trò chuyện trên web.
---

# An toàn dữ liệu

Danh tính học sinh được mã hóa ngay khi nhận, trước mọi phân tích; không xuất hiện trong chat, báo cáo hay Sổ theo dõi. AI chỉ làm việc với mã `HS0001`; Bảng mã hóa chỉ giáo viên giữ. Đây là bước 2 (Chuẩn hóa và ẩn danh) của quy trình. Quy tắc đầy đủ ở `quy-tac/an-toan.md`.

## Cần có

- **File kết quả** có tên thật hoặc đã ẩn danh. File OLM có hai sheet `KếtQuảThi` và `ketquathi_DS`, cả hai đều có họ tên, số báo danh, ngày sinh.
- **Bảng mã hóa** `bang-ma-hoa.xlsx`, sheet `MaHoa`, các cột `ma_hs`, `ho_ten`, `lop`, `so_bao_danh`, `ngay_sinh`, `ghi_chu`. Giáo viên giữ; AI web nhận lại khi giáo viên gửi kèm để giữ mã ổn định.
- **Sổ theo dõi.** Chưa có thì tự tạo, xem `bo-nho/README.md`.

## Hai tình huống

### Tình huống 1: AI trò chuyện trên web

Nhận file còn họ tên. Không dừng, không bảo giáo viên chạy lệnh hay làm tay trong Excel.

1. **Ẩn danh trong môi trường chạy mã.** Có bundle thì chạy `an_danh` của bundle. Không có thì tự viết mã theo quy tắc: cả hai sheet OLM; cột `Họ tên` thay bằng mã `HS` + 4 chữ số; xóa `Số báo danh`, `Ngày sinh`, `Ghi chú`; giữ cột và tiêu đề.
2. **Giữ mã cũ.** Giáo viên gửi kèm Bảng mã hóa thì ghép theo số báo danh và lớp, không có thì theo họ tên đã chuẩn hóa cộng lớp; em mới nhận mã tiếp theo sau mã lớn nhất.
3. **Chỉ phân tích bản đã ẩn danh.** Không in họ tên, ngày sinh, số báo danh ra chat hay báo cáo.
4. **Trả Bảng mã hóa** cho giáo viên giữ, kèm số học sinh và số mã mới cấp.
5. **Báo một dòng:** "File có tên học sinh; em đã đổi sang mã, tên không xuất hiện trong trả lời."
6. **Lần đầu, nhắc một lần** nên tắt chia sẻ dữ liệu để huấn luyện: ChatGPT vào Cài đặt > Kiểm soát dữ liệu > tắt "Cải thiện mô hình cho mọi người"; Gemini tắt "Hoạt động trong ứng dụng Gemini".

### Tình huống 2: agent chạy trên máy giáo viên

Agent có quyền đọc ghi file, ví dụ Codex, Claude Code, Gemini CLI, hoặc app gắn MCP.

1. Xác nhận thư mục dữ liệu. Chưa có thì `teacher-loop khoi-tao <thư mục>`.
2. Chạy `an_danh`: đọc file có tên thật, cập nhật Bảng mã hóa, chép file gốc vào `goc/`, ghi bản đã ẩn danh ra `an-danh/` cho cả hai sheet. Không tự mở Bảng mã hóa hay thư mục `goc/`; công cụ làm việc đó. Làm tiếp với file trong `an-danh/`.
3. Kiểm bản đã ẩn danh: cột `Họ tên` chỉ còn mã `HS`; `Số báo danh`, `Ngày sinh`, `Ghi chú` đã trống; cả hai sheet đều đã ẩn danh.
4. Làm tiếp với bản đã ẩn danh: `nhap_bai`, `phan_tich_bai`…
5. Khi cần bản để in: chạy `gan_ten` trên file báo cáo, ghi ra `ban-in/`. Bản này ở lại máy giáo viên, không tải lên đâu.

## Phụ lục: làm tay bằng Excel

Chỉ dùng khi giáo viên muốn ẩn danh trước khi gửi mà không cài được công cụ. Đây là cách an toàn hơn, không bắt buộc: AI web vẫn tự ẩn danh được file còn tên.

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

**Bước 3. Xóa nội dung còn lại.** Ở cả hai sheet, xóa nội dung (giữ cột và tiêu đề) của `Số báo danh`, `Ngày sinh`, và `Ghi chú`. Các cột còn lại giữ nguyên.

**Bước 4. Lưu và kiểm.** Lưu thành file mới, ví dụ ket-qua-da-an-danh.xlsx. Kiểm: cột `Họ tên` chỉ còn mã `HS`; `Số báo danh`, `Ngày sinh`, `Ghi chú` trống; cùng một em cùng một mã ở cả hai sheet; dùng Find (Ctrl+F) tìm vài họ tên cũ, không còn.

Sau khi có bản ẩn danh, kiểm lần cuối: không còn tên, ngày sinh, số báo danh, email, số điện thoại ở cả hai sheet. Có nghi ngờ thì hỏi giáo viên. Rồi làm tiếp quy trình bình thường.

Làm bằng công cụ có trong môi trường của bạn:

| Môi trường | Cách làm |
| --- | --- |
| MCP | `an_danh`, rồi `gan_ten` khi cần bản để in |
| Lệnh | `teacher-loop an-danh …`, `teacher-loop gan-ten …` (xem `--help`) |
| Chỉ chạy được mã | AI web chạy `an_danh` của bundle trong môi trường chạy mã; không có bundle thì tự viết mã theo quy tắc ở trên |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; file để tải về, không dán dữ liệu vào chat.

- Bản đã ẩn danh (AI web: file trong môi trường chạy mã; agent: `an-danh/`), kèm số học sinh và số mã đã cấp.
- Bảng mã hóa để giáo viên giữ.
- Khi cần in: bản có tên, nhắc giáo viên giữ file này trên máy.

## Gắn tên lại để in

- **AI trò chuyện trên web:** giáo viên gửi kèm Bảng mã hóa và nhờ in bảng có tên thì làm bằng mã: thay mã bằng họ tên trong file báo cáo, xuất file để giáo viên tải về. Không dán tên vào chat. Nhắc giáo viên: file có tên chỉ để in, không gửi lại cho AI.
- **Agent trên máy giáo viên:** dùng công cụ `gan_ten`; bản có tên ghi ra `ban-in/`.

## Kiểm trước khi trả

- Cả hai sheet đã ẩn danh: cột `Họ tên` chỉ còn mã `HS`, không còn tên.
- `Số báo danh`, `Ngày sinh`, `Ghi chú` trống, cột vẫn giữ.
- Cùng một em cùng một mã ở cả hai sheet; mã đúng 4 chữ số, cấp tăng dần, không trùng.
- Không họ tên, ngày sinh, số báo danh trong chat hay báo cáo.
- Đã trả Bảng mã hóa cho giáo viên.
