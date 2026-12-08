---
name: thiet-ke-bai-day
description: Soạn bài dạy, phiếu học tập, câu hỏi phân hóa và hoạt động trước, trong, sau giờ học, dựa trên điểm yếu thật của lớp trong Sổ theo dõi. Dùng khi giáo viên nói "soạn bài", "thiết kế bài dạy", "phiếu học tập", "hoạt động nhóm", "câu hỏi phân hóa", "dạy lại phần này", "soạn giáo án".
---

# Thiết kế bài dạy

Biến điểm yếu trong Sổ theo dõi thành một bài dạy dùng được ngay: mục tiêu, hoạt động trước – trong – sau giờ, câu hỏi phân hóa ba mức, học liệu kèm đáp án. Đây là việc hỗ trợ thiết kế dạy học, thường nối tiếp bước 3 (Phân tích) và bước 5 (Can thiệp) của quy trình.

## Cần có

- **Sổ theo dõi** có bài đã phân tích: `ThongTin`, `ChuDe`, `KetQua`, `CanThiep`. Chưa có thì xem `bo-nho/README.md`.
- **Yêu cầu cần đạt** của bài trong chương trình giáo dục phổ thông 2018, hoặc sách giáo khoa, hoặc mô tả của giáo viên.
- **Thông tin lớp:** tên lớp, thời lượng, hình thức dạy.

## Các bước

1. **Đọc sổ.** Lấy cấu hình trong `ThongTin`, điểm nghẽn và điểm yếu từ `ChuDe`, `KetQua`. Nếu bài chưa phân tích, làm `phan-tich-bai-kiem-tra` trước.
2. **Hỏi một lần.** Lớp nào, bài nào, thời lượng bao nhiêu, dạy lại hay dạy mới, có mẫu giáo án của trường không. Gom các câu hỏi, không hỏi lắt nhắt.
3. **Chốt mục tiêu.** Mỗi mục tiêu viết thành một yêu cầu cần đạt đo được: học sinh làm được gì sau bài.
4. **Thiết kế hoạt động** theo ba chặng:
   - **Trước giờ:** hoạt động khởi động, kiểm tra kiến thức nền đúng chỗ lớp yếu.
   - **Trong giờ:** hoạt động chính, câu hỏi phân hóa theo ba mức Biết, Hiểu, Vận dụng; dự kiến chỗ học sinh hay sai.
   - **Sau giờ:** bài tập về nhà phân hóa, phiếu tự học cho em còn yếu.
5. **Soạn học liệu:** phiếu học tập, câu hỏi, bài tập. Mỗi câu có đáp án và lời giải ngắn; mỗi hoạt động có thời lượng và cách tổ chức.
6. **Cá nhân hóa.** Dùng đúng điểm yếu trong sổ: chủ đề nào, em nào, nhóm nào. Không dùng điểm yếu chung chung.
7. **Ghi sổ.** Học liệu đã dùng thì ghi `CanThiep` bằng `ghi_can_thiep`; quyết định của giáo viên ghi bằng `ghi_quyet_dinh`.
8. **Xuất bản dùng được:** `xuat_bao_cao` ra Word nếu giáo viên cần in.

Chất lượng bài dạy:

- Bám yêu cầu cần đạt của chương trình 2018, không dạy ngoài chương trình.
- Đủ ba mức Biết, Hiểu, Vận dụng; mức Vận dụng gắn với tình huống thật.
- Câu hỏi kiểm tra đúng chủ đề lớp yếu, không dàn trải.
- Kèm đáp án, lời giải, tiêu chí chấm cho mọi câu hỏi mở.
- Thời lượng hợp lý: không nhồi quá nhiều hoạt động vào một tiết.
- Trình bày theo `quy-tac/trinh-bay.md` khi xuất bản.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `so_doc`, `ghi_can_thiep`, `ghi_quyet_dinh`, `xuat_bao_cao` |
| Lệnh | `teacher-loop so-doc …`, `teacher-loop ghi-can-thiep …`, `teacher-loop xuat-bao-cao …` (xem `--help`) |
| Chỉ chạy được mã | đọc sổ bằng `python teacher_loop_bundle.py so-doc …`; soạn học liệu bằng văn bản, không cần mã |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; giáo án và phiếu học tập để trong file.

1. Một câu: bài này nhắm vào điểm yếu nào, của nhóm nào.
2. Mục tiêu bài dạy, viết theo yêu cầu cần đạt.
3. Tiến trình: trước – trong – sau giờ, kèm thời lượng.
4. Phiếu học tập và câu hỏi phân hóa, kèm đáp án.
5. Nhắc giáo viên kiểm tra lại nội dung chuyên môn trước khi dùng.

## Kiểm trước khi trả

- Mỗi hoạt động gắn với một yêu cầu cần đạt cụ thể.
- Đủ ba mức Biết, Hiểu, Vận dụng.
- Mọi câu hỏi có đáp án và lời giải.
- Điểm yếu dùng để cá nhân hóa lấy từ sổ, không bịa.
- Có câu nhắc giáo viên kiểm tra trước khi dùng.
