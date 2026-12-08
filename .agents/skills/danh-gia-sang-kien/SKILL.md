---
name: danh-gia-sang-kien
description: So sánh lớp thực nghiệm và đối chứng, tính thời gian tiết kiệm, viết phần kết quả và minh chứng cho bản sáng kiến. Dùng khi giáo viên nói "sáng kiến", "thực nghiệm đối chứng", "so sánh lớp thực nghiệm", "tiết kiệm thời gian", "viết kết quả sáng kiến", "minh chứng".
---

# Đánh giá sáng kiến

Đo hiệu quả của một biện pháp bằng số liệu so sánh, rồi viết thành phần kết quả dùng được trong bản sáng kiến. Đây là việc đo lường hiệu quả, dùng bước 6 (Đánh giá lại) và bước 7 (Cải tiến) của quy trình. Công thức ở `quy-tac/so-sanh.md` và `quy-tac/thoi-gian.md`.

## Cần có

- **Sổ theo dõi** có `lop_thuc_nghiem` và `lop_doi_chung` trong `ThongTin`.
- **Hai bài** cho mỗi lớp: một bài trước can thiệp, một bài sau can thiệp.
- **ThoiGian** ghi thời gian làm việc trước và sau khi có AI.
- **Khung bản sáng kiến** của trường hoặc của hội đồng, nếu có.

## Các bước

1. **Đọc sổ.** Chạy `so_doc`; kiểm lớp thực nghiệm, lớp đối chứng, các bài trước và sau. Thiếu thì hỏi giáo viên, không tự gán.
2. **So sánh lớp.** Chạy `so_sanh_lop`:
   - chỉ tính học sinh có mặt ở cả hai bài;
   - mỗi nhóm lớp: trung bình, độ lệch chuẩn từng bài, mức tăng `ΔX`, tỷ lệ tiến bộ, tỷ lệ nhóm 1, tỷ lệ đạt, tỷ lệ đúng theo chủ đề;
   - giữa hai nhóm lớp: kiểm định t Welch trên `ΔX`, p-value, Cohen's d.
3. **Tổng hợp thời gian.** Chạy `tong_hop_thoi_gian`: trung bình phút `truoc-ai` và `co-ai`, tỷ lệ tiết kiệm. Thiếu một bên thì ghi chưa đủ dữ liệu.
4. **Viết phần kết quả.** Số liệu lấy từ kết quả chạy mã; mỗi thuật ngữ thống kê kèm một câu giải thích dễ hiểu; nói rõ khi số học sinh quá ít để kết luận.
5. **Liệt kê minh chứng.** Danh mục file, bảng, biên bản, phiếu học liệu; xem `docs/MINH-CHUNG.md` để biết cách trình bày.
6. **Xuất báo cáo.** `xuat_bao_cao` ra Word hoặc Excel để đưa vào bản sáng kiến.

Cách viết:

- Câu đầu là kết luận, sau đó là số liệu chứng minh.
- Không nói "chắc chắn hiệu quả" khi p-value lớn hoặc số học sinh ít.
- Tách rõ: kết quả đo được, nhận định, hạn chế.
- Đối chiếu với `docs/DOI-CHIEU.md` nếu bản sáng kiến theo khung đề xuất.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `so_sanh_lop`, `tong_hop_thoi_gian`, `xuat_bao_cao` |
| Lệnh | `teacher-loop so-sanh-lop …`, `teacher-loop tong-hop-thoi-gian …`, `teacher-loop xuat-bao-cao …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py so-sanh-lop …`, `tong-hop-thoi-gian …` |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; bảng chi tiết và bản nháp để trong file báo cáo.

1. Bảng so sánh hai nhóm lớp: trung bình, mức tăng, tỷ lệ tiến bộ, tỷ lệ đạt.
2. p-value và Cohen's d, kèm một câu giải thích.
3. Bảng thời gian tiết kiệm theo công việc.
4. Bản nháp phần kết quả và danh mục minh chứng.
5. Nhắc giáo viên kiểm lại số liệu và cách diễn đạt trước khi nộp.

## Kiểm trước khi trả

- Chỉ tính học sinh có mặt ở cả hai bài.
- Có p-value và Cohen's d, không chỉ nêu trung bình.
- Có cảnh báo khi số học sinh quá ít.
- Mọi con số lấy từ kết quả chạy mã.
- Không khẳng định quan hệ nhân quả khi dữ liệu chưa đủ.
