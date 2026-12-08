# Bước 6 — Đánh giá lại

Đo xem can thiệp có tác dụng không, cho từng em và từng chủ đề.

## Mục đích

Biết biện pháp nào hiệu quả, em nào tiến bộ, chủ đề nào còn yếu. Đây là dữ liệu cho bước 7.

## Đầu vào

Bài đánh giá lại: kiểm tra thường xuyên, giữa kỳ, cuối kỳ, hoặc bài `sau-can-thiep`. Cùng đề hoặc đề tương đương bài trước.

## Việc AI làm

1. Nhập và chấm lại bài mới như bước 1–3.
2. So với bài trước theo [tien-bo.md](../quy-tac/tien-bo.md): chênh lệch điểm, nhóm qua các bài, điểm yếu còn hay hết, biện pháp áp dụng giữa hai bài.
3. Ghi `CanThiep.ket_qua_sau` cho các biện pháp đã áp dụng: chạy `ghi_can_thiep` với `cap_nhat` (MCP) hoặc `--cap-nhat` (lệnh), cùng `doi_tuong` với dòng can thiệp cũ.
4. Ghi `NhatKy`.

## Việc giáo viên làm

- Chọn bài đánh giá lại và thời điểm.
- Kiểm chứng kết quả như bước 4.
- Quyết định biện pháp nào hiệu quả, biện pháp nào bỏ.

## Đầu ra và sheet

`BaiKiemTra`, `TraLoi`, `KetQua`, `ChuDe`, `CanThiep.ket_qua_sau`, `NhatKy`, báo cáo `bao-cao/tien-bo-<lop>-<ngay>.xlsx`.

## Skill liên quan

`phan-tich-bai-kiem-tra`, `ho-so-tien-bo`.

## Lỗi hay gặp

- **So hai đề khác độ khó.** Chỉ so tiến bộ từng em, không so điểm tuyệt đối.
- **Bỏ em vắng.** Ghi `chua-du-du-lieu`.
- **Chỉ nhìn điểm tổng.** Kèm điểm yếu còn hay hết.
- **Không ghi `ket_qua_sau`.** Biện pháp không có kết quả thì không đánh giá được.
