---
name: ra-de-kiem-tra
description: Lập ma trận và bản đặc tả đề, soạn câu hỏi, tạo đề tương đương, phân loại câu hỏi và rà lỗi đề. Dùng khi giáo viên nói "ra đề", "ma trận đề", "bản đặc tả", "đề tương đương", "đề kiểm tra giữa kỳ", "rà đề", "đề này có lỗi gì".
---

# Ra đề kiểm tra

Soạn đề mới hoặc rà đề cũ theo ma trận và bản đặc tả, bám yêu cầu cần đạt và điểm yếu thật của lớp. Đây là việc hỗ trợ kiểm tra đánh giá, thường dùng ở bước 6 (Đánh giá lại) và bước 7 (Cải tiến) của quy trình.

## Cần có

- **Sổ theo dõi** có điểm yếu của lớp: `ChuDe`, `KetQua`.
- **Yêu cầu cần đạt** của chương trình 2018 cho phần sẽ kiểm tra.
- **Cấu trúc đề** của trường hoặc của kỳ thi. Mặc định là cấu trúc thi tốt nghiệp THPT từ 2025: phần I trắc nghiệm 0,25 điểm mỗi câu; phần II đúng–sai 4 ý, đúng 0/1/2/3/4 ý được 0/0,1/0,25/0,5/1; phần III trả lời ngắn 0,5 điểm mỗi câu.
- **Mẫu ma trận và đặc tả:** xem `references/ma-tran-dac-ta.md`.

## Các bước

1. **Đọc sổ.** Xác định chủ đề yếu, mức độ còn hổng, thời lượng bài kiểm tra.
2. **Chốt khung.** Số câu, số điểm, thời gian, hình thức, phần nào bắt buộc.
3. **Lập ma trận.** Bảng chủ đề × mức độ × số câu × điểm. Tổng điểm đúng thang điểm.
4. **Viết bản đặc tả.** Mỗi câu một dòng: chủ đề, mức độ, yêu cầu cần đạt, dạng câu, điểm.
5. **Soạn câu hỏi.** Đủ ba mức Biết, Hiểu, Vận dụng; mức Vận dụng gắn tình huống thật; câu hỏi kiểm đúng chỗ lớp yếu. Mỗi câu có đáp án và lời giải ngắn.
6. **Đề tương đương.** Giữ nguyên ma trận và độ khó, thay câu hỏi; dùng khi cần đề cho lớp đối chứng hoặc thi lại.
7. **Rà lỗi đề.** Kiểm đáp án, đơn vị, ký hiệu, dữ kiện thiếu, câu trùng ý, mức độ ghi sai, điểm không khớp ma trận.
8. **Đưa giáo viên kiểm.** Không tự quyết nội dung chuyên môn thay giáo viên.

Chất lượng đề:

- Bám yêu cầu cần đạt của chương trình 2018, không ra ngoài phạm vi.
- Phân hóa đủ ba mức; tỷ lệ mức độ theo ma trận đã chốt.
- Đáp án đúng, lời giải rõ, không có câu mẹo vô nghĩa.
- Dùng điểm yếu thật trong sổ để chọn chủ đề, không dàn trải.
- Trình bày theo `quy-tac/trinh-bay.md` khi xuất bản.
- Nhắc giáo viên kiểm tra trước khi dùng.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `so_doc`, `xuat_bao_cao` |
| Lệnh | `teacher-loop so-doc …`, `teacher-loop xuat-bao-cao …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py so-doc …`; soạn đề bằng văn bản |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; đề, đáp án và ma trận để trong file.

1. Ma trận đề.
2. Bản đặc tả.
3. Đề và đáp án, lời giải.
4. Danh sách lỗi đã sửa hoặc còn nghi ngờ.
5. Nhắc giáo viên kiểm chuyên môn trước khi dùng.

## Kiểm trước khi trả

- Tổng điểm khớp thang điểm và ma trận.
- Đủ ba mức Biết, Hiểu, Vận dụng.
- Mọi câu có đáp án và lời giải.
- Yêu cầu cần đạt được ghi cho từng câu.
- Có câu nhắc giáo viên kiểm tra trước khi dùng.
