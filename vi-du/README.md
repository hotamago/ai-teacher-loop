# Ví dụ chạy trọn một vòng

Một vòng AI – Teacher Loop trên dữ liệu mẫu: khảo sát đầu vào, phân tích, giáo viên kiểm chứng và chốt nhóm, can thiệp, bài sau can thiệp, tiến bộ, so sánh lớp thực nghiệm với lớp đối chứng, thời gian. Mọi số dưới đây lấy từ lần chạy `vi-du/chay-vi-du.sh`; chạy lại ra đúng các số đó.

- Dữ liệu: `tests/fixtures/olm-ket-qua-mau.xlsx` (399 học sinh, 10 lớp, 8 mã đề) và `tests/fixtures/bang-cau-hoi-mau.xlsx` (272 đơn vị trả lời). Đã ẩn danh, tên là tên giả.
- Bối cảnh giả định: cô giáo dạy Toán; 12B3 là lớp thực nghiệm, 12B4 là lớp đối chứng.
- **Bài sau can thiệp là dữ liệu giả lập** do `vi-du/tao-bai-sau.py` tạo ra từ chính file khảo sát: thêm một số câu đúng cho 12B3, thêm ít hơn cho 12B4, rồi tính lại cột Điểm. Đây không phải kết quả thật của học sinh nào, và không phải bằng chứng biện pháp có hiệu quả. Nó chỉ để chạy trọn cơ chế của vòng lặp.

## Chạy lại

```bash
bash vi-du/chay-vi-du.sh
```

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File vi-du\chay-vi-du.ps1
```

Script tạo thư mục tạm, chạy 13 bước dưới đây, in kết quả từng bước, và để lại Sổ theo dõi cùng báo cáo trong thư mục tạm. Cần `uv`; xem `../docs/CAI-DAT.md`.

## Một vòng làm việc

### Bước 1 — Tạo thư mục dữ liệu

**Giáo viên nói:** "Tôi dạy Toán, lớp thực nghiệm 12B3, lớp đối chứng 12B4, năm học 2025-2026. Tạo sổ cho tôi."

**AI làm:**

```bash
teacher-loop khoi-tao du-lieu --mon "Toán" --nam-hoc "2025-2026" --lop-thuc-nghiem "12B3" --lop-doi-chung "12B4"
```

**Kết quả:** có `so-theo-doi.xlsx`, `bang-ma-hoa.xlsx`, `AGENTS.md`, và bốn thư mục `goc/`, `an-danh/`, `ban-in/`, `bao-cao/`.

**AI trả lời:** "Đã tạo sổ. Cô kiểm lại môn, năm học, hai lớp trong sheet `ThongTin` giúp em."

### Bước 2 — Ẩn danh file khảo sát

**Giáo viên nói:** "File điểm khảo sát có họ tên, ẩn danh giúp tôi."

**AI làm:**

```bash
teacher-loop -d du-lieu an-danh tests/fixtures/olm-ket-qua-mau.xlsx
```

**Kết quả:** 399 học sinh, 399 mã mới `HS0001`…`HS0399`. File gốc có tên được chép vào `goc/`; bản đã ẩn danh ghi ra `an-danh/olm-ket-qua-mau-an-danh.xlsx`. Bảng mã hóa chỉ nằm trên máy giáo viên.

**AI trả lời:** "Đã ẩn danh 399 em. Từ giờ em chỉ làm việc với mã `HSxxxx`. Bảng mã hóa cô giữ lại; chỉ gửi kèm khi muốn giữ mã cũ hoặc in bảng có tên."

### Bước 3 — Nhập bài và chấm lại

**Giáo viên nói:** "Nhập bài khảo sát đầu vào, ngày 5/9, kèm bảng câu hỏi."

**AI làm:**

```bash
teacher-loop -d du-lieu nhap-bai du-lieu/an-danh/olm-ket-qua-mau-an-danh.xlsx \
  --ma-bai khao-sat-dau-vao --ten "Khảo sát đầu vào" --ngay 2025-09-05 \
  --loai khao-sat-dau-vao --bang-cau-hoi tests/fixtures/bang-cau-hoi-mau.xlsx
```

**Kết quả:** 399 học sinh, 272 đơn vị trả lời, chấm lại khớp điểm gốc **399/399**, điểm trung bình 2,66 trên thang 10. Cảnh báo: bỏ tối đa 44 cột dự phòng không có dữ liệu D/S; 17 đơn vị phần III chưa có đáp án trong bảng câu hỏi và không suy được vì không em nào đúng. Điểm không bị ảnh hưởng (chấm theo cột D/S của file), nhưng phiếu cá nhân sẽ trống đáp án ở các câu đó.

**AI trả lời:** "Đã nhập 399 em, chấm lại khớp điểm gốc 399/399. Có 17 câu phần III thiếu đáp án trong bảng câu hỏi; cô điền giúp em để phiếu cá nhân đủ đáp án."

### Bước 4 — Phân tích

**Giáo viên nói:** "Phân tích bài khảo sát: lớp vướng đâu, em nào yếu gì."

**AI làm:**

```bash
teacher-loop -d du-lieu phan-tich-bai khao-sat-dau-vao
```

**Kết quả chính:**

| Chỉ số | Giá trị |
| --- | --- |
| Số học sinh | 399 |
| Điểm trung bình | 2,66 |
| Độ lệch chuẩn | 1,08 |
| Thấp nhất – cao nhất | 0,95 – 8,0 |
| Phân bố nhóm | 351 / 37 / 11 |
| Tỷ lệ đúng phần I | 37,59% |
| Tỷ lệ đúng phần II | 55,64% |
| Tỷ lệ đúng phần III | 2,67% |
| Chủ đề điểm nghẽn | 34 |
| Học sinh có điểm yếu | 246/399 |
| Học sinh cần chú ý | 49 |

Điểm nghẽn nặng nhất: "Khoảng cách điểm tới mặt phẳng xiên" 0/1, "III.6" 2/6, "Xác suất thí nghiệm lặp" 1/2, "Thể tích chóp và lăng trụ" 16 đơn vị với 168 lượt đúng, 21,05%. Nhãn nhóm công cụ trả sẵn: "Dưới 4,0", "Từ 4,0 đến 5,5", "Trên 5,5".

Hai lớp so sánh: 12B3 có 42 em, trung bình 2,78, độ lệch chuẩn 1,07, 37/42 em nhóm 1 (88,1%). 12B4 có 40 em, trung bình 2,27, độ lệch chuẩn 0,74, 38/40 em nhóm 1 (95%).

Danh sách học sinh cần chú ý của 12B3 (nhóm 1, điểm thuộc nhóm thấp nhất của lớp): HS0207 (0,95), HS0203 (1,0), HS0154 (1,25), HS0166 (1,55), HS0195 (1,55). Mỗi em kèm điểm yếu lấy từ `ChuDe` của chính em; em không có điểm yếu đủ căn cứ thì ghi "chưa đủ căn cứ".

**AI trả lời:** tối đa khoảng 25 dòng: một câu kết luận, bảng điểm nghẽn ngắn, danh sách em cần chú ý, link báo cáo Word đầy đủ. Không dán cả báo cáo vào chat.

### Bước 5 — Giáo viên kiểm chứng và chốt nhóm

**Giáo viên nói:** "HS0041 đề xuất nhóm 2 nhưng em đúng 0/2 câu Thể tích chóp và lăng trụ, tôi chuyển sang nhóm 1. HS0149 điểm 3,85 sát ngưỡng, không có chủ đề nào dưới ngưỡng yếu, em nghỉ ốm hai tuần trước bài, tôi để nhóm 2."

**AI làm:**

```bash
teacher-loop -d du-lieu ghi-quyet-dinh --ma-bai khao-sat-dau-vao --ma-hs HS0041 --nhom-gv 1 \
  --nguoi-quyet-dinh "GV Toán" --ghi-chu "Điểm 4,6 nhưng đúng 0/2 câu Thể tích chóp và lăng trụ; cần hỗ trợ nền trước khi luyện đề."
teacher-loop -d du-lieu ghi-quyet-dinh --ma-bai khao-sat-dau-vao --ma-hs HS0149 --nhom-gv 2 \
  --nguoi-quyet-dinh "GV Toán" --ghi-chu "Điểm 3,85 sát ngưỡng 4,0, không có chủ đề nào dưới ngưỡng yếu; em nghỉ ốm hai tuần trước bài, sẽ kiểm lại sau bài bù."
```

**Kết quả:** `nhom_gv` của hai em được ghi, `nhom_de_xuat` giữ nguyên để đối chiếu, `NhatKy` có dòng quyết định kèm lý do. HS0041: đề xuất nhóm 2, chốt nhóm 1. HS0149: đề xuất nhóm 1, chốt nhóm 2.

**AI trả lời:** "Đã ghi. Hai em này lệch đề xuất, lý do của cô nằm trong nhật ký để dùng cho bản sáng kiến."

### Bước 6 — Ghi biện pháp can thiệp

**Giáo viên nói:** "Tôi dạy lại Thể tích chóp và lăng trụ cho nhóm 1 của 12B3, 2 tiết, có phiếu ôn 3 mức."

**AI làm:**

```bash
teacher-loop -d du-lieu ghi-can-thiep \
  --noi-dung "Dạy lại chủ đề Thể tích chóp và lăng trụ cho nhóm 1, 2 tiết; phiếu ôn 3 mức" \
  --doi-tuong "lop:12B3" --ngay 2025-09-15 --ma-bai-can-cu khao-sat-dau-vao \
  --hoc-lieu "bao-cao/hoc-lieu-nhom1-2025-09-15.docx" --nguoi-thuc-hien "GV Toán"
```

**Kết quả:** một dòng `CanThiep`, `doi_tuong` là `lop:12B3`.

**AI trả lời:** "Đã ghi biện pháp. Khi có bài sau, em sẽ ghi kết quả vào đúng dòng này."

### Bước 7 — Tạo bài sau can thiệp (giả lập)

**Giáo viên nói:** "Cho tôi xem vòng lặp chạy tiếp thế nào; dùng dữ liệu giả lập cũng được."

**AI làm:**

```bash
python vi-du/tao-bai-sau.py du-lieu/an-danh/olm-ket-qua-mau-an-danh.xlsx bai-sau-can-thiep.xlsx
```

**Kết quả:** 42 học sinh 12B3 và 40 học sinh 12B4 được đổi một số ô S thành D theo mẫu cố định (12B3 nhiều hơn 12B4), cột Điểm tính lại theo luật chấm mặc định. Script in rõ "Dữ liệu giả lập để chạy ví dụ, không phải kết quả thật."

**AI trả lời:** "Bài sau là dữ liệu giả lập, em sẽ ghi rõ như vậy trong mọi kết luận."

### Bước 8 — Nhập và phân tích bài sau

**AI làm:**

```bash
teacher-loop -d du-lieu nhap-bai bai-sau-can-thiep.xlsx \
  --ma-bai sau-can-thiep --ten "Kiểm tra sau can thiệp" --ngay 2025-10-10 \
  --loai sau-can-thiep --bang-cau-hoi tests/fixtures/bang-cau-hoi-mau.xlsx
teacher-loop -d du-lieu phan-tich-bai sau-can-thiep
```

**Kết quả:** 399/399 khớp điểm gốc, điểm trung bình toàn khối 2,75, phân bố nhóm 345 / 41 / 13. 12B3 lên 3,47 (độ lệch chuẩn 1,19); 12B4 lên 2,46 (0,76).

### Bước 9 — Ghi kết quả sau của biện pháp

**AI làm:**

```bash
teacher-loop -d du-lieu ghi-can-thiep --cap-nhat --doi-tuong "lop:12B3" --ma-bai-can-cu khao-sat-dau-vao \
  --ket-qua-sau "Nhóm 1 của 12B3 giảm từ 88,1% xuống 73,8%; điểm trung bình 12B3 tăng 0,68."
```

**Kết quả:** dòng `CanThiep` cũ được cập nhật `ket_qua_sau`, không thêm dòng mới.

### Bước 10 — Xem tiến bộ lớp 12B3

**AI làm:**

```bash
teacher-loop -d du-lieu tien-bo --lop 12B3
```

**Kết quả:** 42 em, 28 em `tang`, 14 em `on-dinh`, không em nào `giam`. Chuyển nhóm giữa hai bài: 31 em giữ nhóm 1, 6 em từ nhóm 1 lên nhóm 2, 2 em giữ nhóm 2, 2 em từ nhóm 2 lên nhóm 3, 1 em giữ nhóm 3.

Điểm yếu: 28 em 12B3 có ít nhất một chủ đề dưới ngưỡng yếu ở khảo sát; sau bài giả lập còn 27 em. Riêng chủ đề Thể tích chóp và lăng trụ của 12B3 gần như không đổi: 15/84 đơn vị đúng ở khảo sát, 16/84 ở bài sau.

**AI trả lời:** "Điểm tổng của 12B3 tăng, nhưng chủ đề cô dạy lại chưa cải thiện. Đây là dữ liệu giả lập nên không kết luận được biện pháp hiệu quả hay không; nếu là dữ liệu thật, em sẽ đề nghị dạy tiếp chủ đề này và kiểm lại bằng bài bám sát chủ đề."

### Bước 11 — So sánh 12B3 (thực nghiệm) với 12B4 (đối chứng)

**AI làm:**

```bash
teacher-loop -d du-lieu so-sanh-lop khao-sat-dau-vao sau-can-thiep
```

**Kết quả:**

| Chỉ số | 12B3 thực nghiệm | 12B4 đối chứng |
| --- | --- | --- |
| Số học sinh | 42 | 40 |
| Trung bình trước | 2,78 | 2,27 |
| Trung bình sau | 3,47 | 2,46 |
| Mức tăng ΔX | 0,68 | 0,19 |
| Tỷ lệ tiến bộ | 83,33% | 50% |
| Tỷ lệ nhóm 1 trước | 88,1% | 95% |
| Tỷ lệ nhóm 1 sau | 73,81% | 95% |
| Tỷ lệ đạt (từ 5,0) trước | 2,38% | 0% |
| Tỷ lệ đạt sau | 14,29% | 0% |

Kiểm định Welch trên ΔX: t = 5,556; df = 53,7; p ≈ 0; Cohen's d = 1,205. Công cụ kèm câu giải thích dễ hiểu.

**AI trả lời:** "12B3 tăng 0,68 điểm, 12B4 tăng 0,19. Chênh lệch này là do em tự tạo ra trong dữ liệu giả lập, nên p và d ở đây chỉ để minh họa cách đọc, không phải bằng chứng. Với dữ liệu thật, mỗi lớp trên 10 em thì mới nêu xu hướng; dưới 10 em chỉ nói chưa đủ dữ liệu."

### Bước 12 — Ghi và tổng hợp thời gian

**Giáo viên nói:** "Trước đây tôi mất khoảng 80–90 phút phân tích một bài; giờ khoảng 15–25 phút."

**AI làm:** sáu lần `ghi-thoi-gian` (ba lần `truoc-ai`: 90, 75, 80 phút; ba lần `co-ai`: 20, 15, 25 phút), rồi `tong-hop-thoi-gian`.

**Kết quả:** trung bình trước 81,7 phút, sau 20,0 phút, tỷ lệ tiết kiệm 75,51%.

**AI trả lời:** "Tiết kiệm 75,51% thời gian phân tích bài. Con số này là ví dụ; muốn dùng trong bản sáng kiến thì cô bấm giờ thật ít nhất 3 lần mỗi bên, tính cả thời gian sửa nội dung AI tạo."

### Bước 13 — Xuất báo cáo

**AI làm:**

```bash
teacher-loop -d du-lieu xuat-bao-cao --loai bai --ma-bai khao-sat-dau-vao --dinh-dang word \
  --ket-luan "..." --de-xuat "..."
teacher-loop -d du-lieu xuat-bao-cao --loai so_sanh --ma-bai-truoc khao-sat-dau-vao --ma-bai-sau sau-can-thiep --dinh-dang word
```

**Kết quả:** hai file Word trong `bao-cao/`. Bản báo cáo bài khảo sát có 9 mục: kết luận, nguồn dữ liệu và nguyên tắc, tổng hợp theo lớp và phần, theo chủ đề và mức độ, bảng tổng hợp theo mẫu của trường kèm nhãn nhóm, phương án sai nhiều nhất, học sinh cần chú ý, đề xuất hỗ trợ, phiếu cá nhân từng em.

**AI trả lời:** "Báo cáo đây ạ. Cô đọc mục 1, 4 và 7 trước; mục 9 là phiếu từng em để in."

## Báo cáo mẫu

`vi-du/bao-cao-mau-khao-sat.docx` là báo cáo Word của bài khảo sát ở bước 13, đã ẩn danh, để xem đầu ra trông thế nào. File do script sinh ra; tên file thật có thêm ngày chạy.

## File trong thư mục này

| File | Việc |
| --- | --- |
| `README.md` | vòng làm việc này |
| `chay-vi-du.sh` | chạy lại toàn bộ vòng trên Linux/macOS, vào thư mục tạm |
| `chay-vi-du.ps1` | như trên cho Windows |
| `tao-bai-sau.py` | tạo bài sau can thiệp giả lập từ file khảo sát |
| `bao-cao-mau-khao-sat.docx` | báo cáo Word mẫu của bài khảo sát |

## Bài học từ vòng này

- Số liệu luôn tính bằng mã; AI không nhẩm.
- Giáo viên kiểm chứng từng nhận định; quyết định của giáo viên thắng đề xuất và được ghi kèm lý do.
- Danh sách em cần chú ý và nhãn nhóm lấy nguyên từ công cụ, không tự đặt ngưỡng hay tự viết lại biên.
- Dữ liệu giả lập phải được ghi rõ; không dùng nó làm bằng chứng.
- Trả lời trong chat ngắn; chi tiết để trong file báo cáo.
