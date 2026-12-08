---
name: ho-so-tien-bo
description: Xem hoặc cập nhật Sổ theo dõi, tiến bộ của một em, của lớp, chuyển nhóm qua các bài, điểm yếu còn hay hết. Dùng khi giáo viên hỏi "em này tiến bộ không", "lớp tiến bộ thế nào", "so sánh bài trước với bài sau", "cập nhật sổ", "hồ sơ theo dõi", "em này còn yếu gì".
---

# Hồ sơ tiến bộ

Trả lời câu hỏi tiến bộ bằng số liệu từ Sổ theo dõi, không bằng cảm nhận. Đây là bước 4 (Kiểm chứng), bước 6 (Đánh giá lại) và bước 7 (Cải tiến) của quy trình. Cách tính ở `quy-tac/tien-bo.md`.

## Cần có

- **Sổ theo dõi** có ít nhất hai bài đã phân tích cho cùng lớp.
- **CanThiep** ghi những biện pháp đã làm giữa hai bài.
- **ThoiGian** nếu giáo viên muốn xem thời gian tiết kiệm.

## Các bước

1. **Đọc sổ.** Chạy `so_doc` để xem cấu hình, các bài, số học sinh, việc còn dở.
2. **Xác định phạm vi.** Một em, một lớp, hay cả sổ; hai bài nào; khoảng thời gian nào.
3. **Tính tiến bộ.** Chạy `tien_bo`:
   - chênh lệch điểm so với bài trước;
   - nhóm qua các bài;
   - điểm yếu còn hay hết;
   - biện pháp đã áp dụng giữa hai bài;
   - xu hướng `tang`, `giam`, `on-dinh` (chênh lệch tuyệt đối dưới 0,5) hoặc `chua-du-du-lieu`.
4. **Bảng chuyển nhóm.** Hiển thị nhóm từng bài và chiều chuyển, ví dụ nhóm 1 lên nhóm 2.
5. **Cập nhật sổ.** Quyết định của giáo viên ghi `ghi_quyet_dinh`; can thiệp mới ghi `ghi_can_thiep`; kết quả sau của can thiệp ghi `ghi_can_thiep` với `cap_nhat`; thời gian ghi `ghi_thoi_gian`. Mọi lần ghi thêm một dòng `NhatKy`.
6. **Xuất hồ sơ.** `xuat_bao_cao` ra phiếu cá nhân hoặc báo cáo tiến bộ của lớp.

Cách đọc kết quả:

- Chỉ so học sinh có mặt ở cả hai bài; em vắng một bài thì ghi `chua-du-du-lieu`.
- Chênh lệch dưới 0,5 điểm coi là ổn định, không gọi là tiến bộ.
- Nêu cả điểm yếu còn lại, không chỉ điểm tăng.
- Số học sinh quá ít thì nói rõ là chưa đủ để kết luận.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `so_doc`, `tien_bo`, `ghi_quyet_dinh`, `xuat_bao_cao` |
| Lệnh | `teacher-loop so-doc …`, `teacher-loop tien-bo …`, `teacher-loop xuat-bao-cao …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py so-doc …`, `tien-bo …` |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; bảng từng em để trong file báo cáo.

1. Một câu kết luận: lớp tiến bộ, đứng yên hay đi xuống.
2. Bảng từng em: điểm các bài, chênh lệch, nhóm, xu hướng.
3. Bảng chuyển nhóm giữa hai bài.
4. Điểm yếu còn lại và gợi ý việc tiếp theo.
5. Phiếu cá nhân nếu giáo viên cần.

## Kiểm trước khi trả

- Chỉ tính học sinh có mặt ở cả hai bài.
- Ngưỡng ổn định 0,5 điểm được áp đúng.
- Mọi con số lấy từ kết quả chạy mã.
- Sổ đã được ghi, hoặc đã trả file sổ mới cho giáo viên.
