---
name: cong-viec-giao-vien
description: Thống kê điểm, viết nhận xét học bạ, công tác chủ nhiệm, báo cáo, kế hoạch, biên bản, chuẩn hóa văn bản. Dùng khi giáo viên nói "nhận xét học bạ", "viết nhận xét cho em này", "báo cáo thi đua", "kế hoạch chủ nhiệm", "biên bản họp", "thống kê điểm", "viết báo cáo".
---

# Công việc giáo viên

Làm các việc giấy tờ đi kèm dạy học, dựa trên dữ liệu thật trong Sổ theo dõi. Đây là việc hỗ trợ công việc giáo viên, dùng chung dữ liệu với quy trình chính. Cách trình bày ở `quy-tac/trinh-bay.md`.

## Cần có

- **Sổ theo dõi** có điểm, tiến bộ, can thiệp, thời gian liên quan.
- **Mẫu văn bản** của trường nếu có: học bạ, báo cáo, kế hoạch, biên bản.
- **Yêu cầu cụ thể:** đối tượng, thời gian, độ dài, giọng văn.

## Các bước

1. **Hỏi một lần.** Loại văn bản, đối tượng, thời gian, mẫu, độ dài. Gom câu hỏi.
2. **Đọc sổ.** Lấy số liệu liên quan: điểm, tiến bộ, điểm yếu, can thiệp, thời gian.
3. **Soạn bản nháp** theo mẫu:
   - **Nhận xét học bạ:** mỗi em một đoạn ngắn: điểm mạnh, điểm cần cải thiện, biện pháp; dựa trên dữ liệu thật, không khuôn sáo.
   - **Thống kê điểm:** bảng theo lớp, theo bài, theo nhóm.
   - **Báo cáo, kế hoạch, biên bản:** theo mẫu của trường, số liệu lấy từ sổ.
4. **Chuẩn hóa văn bản.** Câu ngắn, đúng chính tả, thống nhất cách gọi tên, ngày dạng `YYYY-MM-DD` khi ghi sổ.
5. **Xuất bản dùng được.** `xuat_bao_cao` ra Word hoặc Excel nếu giáo viên cần.
6. **Ghi sổ.** Quyết định và việc đã làm ghi `ghi_quyet_dinh`; thời gian làm việc ghi `ghi_thoi_gian` nếu giáo viên muốn đo.

Chất lượng văn bản:

- Nhận xét phải có căn cứ: nêu chủ đề yếu, mức tiến bộ, biện pháp đã làm; khi viết về học tập thì dựa trên mức độ đạt Biết, Hiểu, Vận dụng và yêu cầu cần đạt của chương trình 2018.
- Không bịa thành tích, không chép khuôn chung cho mọi em.
- Bám mẫu của trường; thiếu mẫu thì hỏi.
- Nhắc giáo viên đọc lại và chịu trách nhiệm nội dung trước khi ký.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `so_doc`, `xuat_bao_cao`, `ghi_quyet_dinh`, `ghi_thoi_gian` |
| Lệnh | `teacher-loop so-doc …`, `teacher-loop xuat-bao-cao …`, `teacher-loop ghi-thoi-gian …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py so-doc …`; soạn văn bản bằng tay |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; văn bản dài để trong file Word hoặc Excel.

1. Bản nháp đúng mẫu, đúng độ dài.
2. Bảng số liệu kèm nguồn: bài nào, sheet nào.
3. Danh sách chỗ cần giáo viên quyết: nhận xét chưa chắc, số liệu thiếu.
4. Nhắc giáo viên đọc lại trước khi dùng.

## Kiểm trước khi trả

- Mọi con số lấy từ kết quả chạy mã.
- Không có học sinh, điểm, thành tích bị bịa.
- Đúng mẫu và độ dài giáo viên yêu cầu.
- Có câu nhắc giáo viên kiểm tra trước khi dùng.
