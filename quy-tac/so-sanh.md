# So sánh thực nghiệm và đối chứng

Chỉ so trên học sinh có mặt ở cả hai bài. Thiếu một bài thì không tính.

## Chọn bài và học sinh

- Hai bài: `truoc` (ví dụ `khao-sat-dau-vao`) và `sau` (ví dụ `cuoi-ky`). Cùng đề hoặc đề tương đương.
- Lấy giao theo `ma_hs`: chỉ em có `KetQua` ở cả hai bài.
- Hai nhóm lớp: `lop_thuc_nghiem` và `lop_doi_chung` trong `ThongTin`.

## Chỉ số từng nhóm lớp

Với mỗi nhóm lớp:

| Chỉ số | Công thức |
| --- | --- |
| Trung bình từng bài | `X = (1/n) × tổng diem` |
| Độ lệch chuẩn từng bài | `sqrt((1/(n−1)) × tổng (diem − X)^2)` |
| Mức tăng | `ΔX = X_sau − X_trước`, cũng bằng trung bình của `diem_sau − diem_truoc` từng em |
| Tỷ lệ tiến bộ | `số em có ΔX > 0 / n` |
| Tỷ lệ nhóm 1 | `số em nhóm 1 / n` từng bài; mức giảm = tỷ lệ trước − tỷ lệ sau |
| Tỷ lệ đạt | `số em có diem ≥ 5,0 / n` từng bài |
| Tỷ lệ đúng theo chủ đề | `so_don_vi_dung / so_don_vi` từng bài |

Độ lệch chuẩn và phương sai đều chia cho n−1, như `STDEV.S` của Excel, cho cả mô tả lớp lẫn kiểm định. Chỉ có 1 giá trị thì để trống.

## Kiểm định Welch trên ΔX

Hai nhóm ΔX: thực nghiệm (n₁, phương sai s₁²) và đối chứng (n₂, s₂²).

```
t = (X₁ − X₂) / sqrt(s₁²/n₁ + s₂²/n₂)
df = (s₁²/n₁ + s₂²/n₂)^2 / ((s₁²/n₁)^2/(n₁−1) + (s₂²/n₂)^2/(n₂−1))
p = 2 × (1 − CDF_t(|t|, df))
```

`CDF_t` là hàm phân phối tích lũy của phân phối t Student. Tính p bằng hàm beta không đầy đủ; không tra bảng tay.

Cohen's d:

```
s_gop = sqrt(((n₁−1)×s₁² + (n₂−1)×s₂²) / (n₁+n₂−2))
d = (X₁ − X₂) / s_gop
```

Cỡ của d: 0,2 nhỏ; 0,5 vừa; 0,8 lớn.

## Ví dụ

Hai lớp, mỗi lớp 5 em, ΔX từng em:

- Thực nghiệm: +1,0; +0,5; +1,5; 0,0; +2,0
- Đối chứng: +0,5; −0,5; 0,0; +0,5; +1,0

| Chỉ số | Thực nghiệm | Đối chứng |
| --- | --- | --- |
| n | 5 | 5 |
| ΔX trung bình | 1,0 | 0,3 |
| Phương sai mẫu | 0,625 | 0,325 |
| Độ lệch chuẩn mẫu | 0,7906 | 0,5701 |
| Tỷ lệ tiến bộ | 4/5 = 0,8 | 3/5 = 0,6 |

| Kiểm định | Kết quả |
| --- | --- |
| t Welch | 1,6059 |
| df | 7,2746 |
| p | 0,1507 |
| Cohen's d | 1,0157 |

Giải thích dễ hiểu: p = 0,15 nghĩa là nếu hai lớp thật sự như nhau, khả năng thấy chênh lệch lớn thế này là 15%. Trên 0,05 nên chưa kết luận được. d = 1,02 là mức chênh lệch lớn, nhưng mỗi lớp chỉ 5 em nên chỉ nêu xu hướng.

## Khi nào không kết luận

- Mỗi nhóm dưới 10 học sinh: chỉ nêu xu hướng, không kết luận.
- Một nhóm dưới 2 học sinh: không tính kiểm định.
- Hai bài khác độ khó: không so trực tiếp, chỉ so tiến bộ từng em.

## Ghi sổ và báo cáo

`bao-cao/so-sanh-<ngay>.docx`, `NhatKy`. Số liệu trong báo cáo lấy từ kết quả chạy mã.

## Lỗi hay gặp

- **Tính trên học sinh chỉ có một bài.** Chỉ lấy giao.
- **So hai đề khác nhau.** Phải cùng đề hoặc đề tương đương.
- **Báo p-value mà không nói cỡ mẫu.** Luôn kèm n mỗi nhóm.
- **Nhầm tỷ lệ tiến bộ với tỷ lệ đạt.** Tiến bộ là ΔX > 0; đạt là điểm từ 5,0.
- **Dùng độ lệch chuẩn tổng thể.** Cả mô tả lớp lẫn kiểm định đều chia cho n−1.
