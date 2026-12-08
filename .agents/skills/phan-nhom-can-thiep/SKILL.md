---
name: phan-nhom-can-thiep
description: Chia nhóm học sinh theo điểm hoặc theo mức độ, đề xuất biện pháp can thiệp, soạn bài tập và phiếu ôn theo nhóm hoặc theo từng em. Dùng khi giáo viên nói "chia nhóm", "nhóm yếu", "nhóm cần hỗ trợ", "soạn phiếu ôn cho nhóm 1", "biện pháp can thiệp", "phân hóa học sinh".
---

# Phân nhóm và can thiệp

Từ kết quả phân tích, chia lớp thành các nhóm dùng được và soạn việc học cho từng nhóm, từng em. Đây là bước 5 (Can thiệp) của quy trình. Công thức chia nhóm ở `quy-tac/chia-nhom.md`.

## Cần có

- **Sổ theo dõi** có bài đã phân tích: `ChuDe`, `KetQua`. Chưa phân tích thì làm `phan-tich-bai-kiem-tra` trước.
- **Cấu hình nhóm** trong `ThongTin`: `cach_chia_nhom`, `ten_nhom`, `nguong_diem` hoặc `nguong_dat_muc`.
- **Quyết định của giáo viên** về số nhóm và tên nhóm, nếu khác mặc định.

## Các bước

1. **Đọc sổ.** Lấy cấu hình nhóm và kết quả bài cần chia.
2. **Chia nhóm.** Chạy `chia_nhom`: số nhóm bằng số tên trong `ten_nhom`, nhóm 1 là nhóm cần hỗ trợ nhiều nhất. Không xóa `nhom_gv` giáo viên đã đặt. Trình bày nhóm bằng nguyên văn `nhan_nhom` công cụ trả về (ví dụ "Dưới 4,0", "Từ 4,0 đến 5,5", "Trên 5,5"), không tự viết lại biên.
3. **Giải thích căn cứ.** Mỗi em có `ly_do_nhom`: điểm, mức độ đạt, chủ đề yếu. Giáo viên đổi nhóm thì ghi `ghi_quyet_dinh`.
4. **Đề xuất biện pháp** cho từng nhóm và từng em yếu:
   - nội dung ôn tập đúng chủ đề yếu;
   - hình thức: dạy lại, luyện tập, kèm cặp, tự học có hướng dẫn;
   - thời lượng và thời điểm;
   - cách đo kết quả sau can thiệp.
5. **Soạn học liệu:** bài tập, phiếu ôn phân hóa theo ba mức Biết, Hiểu, Vận dụng, kèm đáp án và lời giải. Bám yêu cầu cần đạt của chương trình 2018, dùng đúng điểm yếu trong sổ.
6. **Ghi sổ.** Mỗi can thiệp ghi một dòng `CanThiep` bằng `ghi_can_thiep`: đối tượng, nội dung, học liệu, người thực hiện.
7. **Xuất phiếu.** `xuat_bao_cao` ra phiếu cá nhân hoặc phiếu nhóm nếu giáo viên cần in.

Chất lượng học liệu:

- Mỗi phiếu ghi rõ mục tiêu, thời lượng, đáp án.
- Câu hỏi phân hóa đủ ba mức Biết, Hiểu, Vận dụng; mức Vận dụng gắn tình huống thật.
- Nội dung bám yêu cầu cần đạt, không lạc chủ đề.
- Dùng đúng điểm yếu của nhóm, không soạn chung chung.
- Trình bày theo `quy-tac/trinh-bay.md` khi xuất bản.

| Môi trường | Cách làm |
| --- | --- |
| MCP | `chia_nhom`, `ghi_quyet_dinh`, `ghi_can_thiep`, `xuat_bao_cao` |
| Lệnh | `teacher-loop chia-nhom …`, `teacher-loop ghi-quyet-dinh …`, `teacher-loop ghi-can-thiep …` (xem `--help`) |
| Chỉ chạy được mã | `python teacher_loop_bundle.py chia-nhom …`; soạn học liệu bằng văn bản |

## Trả cho giáo viên

Trong khung chat tối đa khoảng 25 dòng; học liệu và bảng dài để trong file.

1. Bảng nhóm: nhóm, số em, mã các em, căn cứ, dùng nguyên văn `nhan_nhom`.
2. Bảng chuyển nhóm so với bài trước, nếu có.
3. Biện pháp cho từng nhóm, kèm thời lượng.
4. Học liệu: bài tập, phiếu ôn, đáp án.
5. Nhắc giáo viên kiểm chuyên môn và điều chỉnh nhóm nếu cần.

## Kiểm trước khi trả

- Số nhóm và tên nhóm đúng cấu hình trong `ThongTin`.
- `nhom_gv` đã có không bị ghi đè.
- Mọi học liệu có đáp án và lời giải.
- Điểm yếu dùng để soạn lấy từ sổ, không bịa.
- Có câu nhắc giáo viên kiểm tra trước khi dùng.
