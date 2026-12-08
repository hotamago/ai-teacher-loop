---
name: lap-bang-cau-hoi
description: Gắn mỗi câu của đề với nội dung, chủ đề, mức độ Biết/Hiểu/Vận dụng và yêu cầu cần đạt, từ file đề và đáp án; kiểm bảng câu hỏi còn thiếu gì. Dùng khi giáo viên đưa đề kiểm tra mà chưa có bảng câu hỏi, nói "gắn chủ đề cho đề", "phân loại câu hỏi", "điền bảng câu hỏi", "đề này câu nào mức nào".
---

# Lập bảng câu hỏi

Biến một đề kiểm tra thành bảng câu hỏi có cấu trúc, để phân tích theo chủ đề và mức độ. Đây là việc chuẩn bị cho bước 3 (Phân tích), làm trước khi nhập bài. Cách chẩn đoán theo chủ đề ở `quy-tac/phan-tich.md`.

## Cần có

- **Đề và đáp án.** File Word, PDF, ảnh chụp, hoặc giáo viên đọc trực tiếp.
- **Sổ theo dõi** có bài tương ứng trong `BaiKiemTra`. Chưa có thì tạo mới, xem `bo-nho/README.md`.
- **Mẫu bảng câu hỏi** `mau/bang-cau-hoi.xlsx` nếu giáo viên muốn điền tay.

## Các bước

1. **Đọc sổ.** Xem bài này đã có `CauHoi` chưa, đang thiếu gì.
2. **Tách câu.** Đọc đề và đáp án, liệt kê từng đơn vị trả lời: một câu ở phần I và III, một ý a–d ở phần II. Không gộp, không bỏ sót.
3. **Điền từng cột:**
   - `ma_de`, `phan`, `cau`: định danh đơn vị.
   - `dap_an`: đáp án đúng. Không đoán; thiếu đáp án thì hỏi giáo viên.
   - `noi_dung`: tóm tắt câu hỏi trong một dòng.
   - `chu_de`: chủ đề kiến thức, dùng tên chủ đề thống nhất với các bài trước.
   - `muc_do`: `Biết`, `Hiểu` hoặc `Vận dụng`.
   - `yeu_cau_can_dat`: yêu cầu cần đạt của chương trình 2018 mà câu này kiểm tra.
   - `loai_khoi_chan_doan`: đánh dấu câu không dùng để chẩn đoán, ví dụ câu thử nghiệm.
4. **Kiểm thiếu.** Chạy `kiem_bang_cau_hoi` để liệt kê câu còn thiếu nội dung, chủ đề, mức độ, đáp án.
5. **Ghi sổ.** Chạy `cap_nhat_bang_cau_hoi` để ghi bảng đã điền.
6. **Đưa giáo viên kiểm.** Chủ đề và mức độ là nhận định sư phạm; giáo viên sửa chỗ nào chưa đúng.

Quy ước:

- Mức độ theo ba mức của chương trình 2018: Biết, Hiểu, Vận dụng.
- Một chủ đề dùng một tên duy nhất trong cả sổ. Đổi tên thì đổi ở mọi bài.
- Câu không có đáp án thì để trống và cảnh báo, không tự suy khi chưa đủ dữ liệu.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `kiem_bang_cau_hoi`, `cap_nhat_bang_cau_hoi` |
| Lệnh | `teacher-loop kiem-bang-cau-hoi …`, `teacher-loop cap-nhat-bang-cau-hoi …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py kiem-bang-cau-hoi …`, `cap-nhat-bang-cau-hoi …` |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; bảng câu hỏi đầy đủ để trong file Excel.

1. Bảng câu hỏi: mã đề, câu, chủ đề, mức độ, đáp án.
2. Số câu theo từng mức độ và từng chủ đề.
3. Danh sách chỗ chưa chắc: đáp án thiếu, chủ đề mơ hồ, mức độ đáng ngờ.
4. Nhắc giáo viên kiểm chủ đề và mức độ trước khi phân tích.

## Kiểm trước khi trả

- Mọi đơn vị trả lời của đề đều có trong bảng.
- Mức độ chỉ là `Biết`, `Hiểu`, `Vận dụng`.
- Không có đáp án nào bị bịa; chỗ thiếu đã nêu rõ.
- Bảng đã ghi vào sổ hoặc đã trả file cho giáo viên.
