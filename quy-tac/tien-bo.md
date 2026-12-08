# Tiến bộ

Tiến bộ là so một em với chính em ở bài trước, không so với lớp.

## Sắp bài

Sắp các bài theo `ngay` tăng dần. Bài cùng ngày: theo thứ tự nhập, và ghi rõ thứ tự đó trong `NhatKy`.

## Với mỗi học sinh

Giữa hai bài liên tiếp:

- **Chênh lệch điểm:** `Δ = diem_sau − diem_truoc`, làm tròn 2 chữ số.
- **Nhóm:** nhóm cuối cùng ở mỗi bài (`nhom_gv` nếu có, không thì `nhom_de_xuat`).
- **Điểm yếu:** chủ đề là điểm yếu ở bài trước còn hay hết ở bài sau, so `ChuDe.la_diem_yeu`.
- **Biện pháp:** các dòng `CanThiep` có `ngay` nằm giữa hai bài.

## Xu hướng

| Điều kiện | Xu hướng |
| --- | --- |
| Δ ≥ 0,5 | `tang` |
| Δ ≤ −0,5 | `giam` |
| \|Δ\| < 0,5 | `on-dinh` |
| thiếu bài trước | `chua-du-du-lieu` |

`on-dinh` chỉ nói mức thay đổi nhỏ, không có nghĩa là không tiến bộ.

Ví dụ HS0007:

| Bài | Ngày | Điểm | Nhóm | Δ | Xu hướng |
| --- | --- | --- | --- | --- | --- |
| KS đầu vào | 2025-09-05 | 5,0 | 2 | | |
| KTTX1 | 2025-09-20 | 6,0 | 3 | +1,0 | `tang` |
| Giữa kỳ | 2025-10-15 | 6,4 | 3 | +0,4 | `on-dinh` |

## Bảng chuyển nhóm

Giữa hai bài: mỗi cặp (nhóm trước → nhóm sau) một dòng, kèm số em và danh sách mã.

Ví dụ giữa KS đầu vào và KTTX1:

| Từ nhóm | Sang nhóm | Số em |
| --- | --- | --- |
| 1 | 2 | 4 |
| 2 | 3 | 3 |
| 2 | 2 | 5 |
| 3 | 3 | 2 |

## Ghi sổ

`CanThiep.ket_qua_sau` (kết quả của biện pháp sau bài đánh giá lại), `NhatKy`, báo cáo `bao-cao/tien-bo-<lop>-<ngay>.xlsx`.

## Lỗi hay gặp

- **So điểm giữa hai đề khác thang điểm.** Quy về cùng thang hoặc nói rõ là không so được.
- **Bỏ học sinh vắng bài sau.** Ghi `chua-du-du-lieu`, không tính là giảm.
- **Nhầm `on-dinh` với không tiến bộ.** Chỉ là thay đổi dưới 0,5.
- **Chỉ nhìn điểm tổng.** Kèm điểm yếu còn hay hết và biện pháp đã áp dụng.
- **So với điểm trung bình lớp.** Tiến bộ là so với chính em.
