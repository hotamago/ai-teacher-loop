# Chia nhóm

Nhóm 1 là nhóm cần hỗ trợ nhiều nhất. Số nhóm bằng số tên trong `ten_nhom`.

## Số nhóm và tên nhóm

`ten_nhom` ngăn bằng `|`. Mặc định 3 nhóm:

1. Cần hỗ trợ kiến thức cơ bản
2. Đáp ứng yêu cầu cơ bản
3. Có khả năng phát triển nâng cao

Giáo viên có thể dùng 4 nhóm như bản đề xuất sáng kiến: Chưa đạt kiến thức nền; Đạt cơ bản nhưng còn sai kĩ năng; Đạt khá; Học sinh tốt.

Đổi số nhóm thì đổi `ten_nhom` và `nguong_diem` trong `ThongTin`, và giữ nguyên cách chia cho cả giai đoạn. Đổi giữa các bài thì không so sánh nhóm được.

## Cách `diem`

`cach_chia_nhom` = `diem`. Cần N−1 ngưỡng tăng dần trong `nguong_diem`, mặc định `4.0|5.5`.

```
N = số tên trong ten_nhom
for k in 1..N-1:
    if diem < nguong[k-1]: return k
if diem == nguong[N-2]: return N-1
return N
```

Nghĩa là: dưới ngưỡng 1 vào nhóm 1; từ ngưỡng k đến dưới ngưỡng k+1 vào nhóm k+1; điểm bằng ngưỡng cuối ở nhóm N−1; trên ngưỡng cuối vào nhóm N.

Ví dụ với ngưỡng `4.0|5.5`:

| Điểm | Nhóm |
| --- | --- |
| 3,5 | 1 |
| 4,0 | 2 |
| 5,5 | 2 |
| 5,6 | 3 |
| 7,0 | 3 |

## Nhãn nhóm để trình bày

Công cụ trả sẵn nhãn nhóm kèm ngưỡng trong `nhan_nhom` (kết quả `phan_tich_bai`, `chia_nhom`, báo cáo Word và Excel). AI dùng nguyên văn nhãn đó, không tự viết lại biên.

Với 3 nhóm, ngưỡng `4.0|5.5`:

| Nhóm | Nhãn |
| --- | --- |
| 1 | Dưới 4,0 |
| 2 | Từ 4,0 đến 5,5 |
| 3 | Trên 5,5 |

Nghĩa là nhóm 2 gồm cả hai đầu 4,0 và 5,5; nhóm 3 chỉ khi điểm trên 5,5. Với 4 nhóm, ngưỡng `3.5|5.0|6.5`: Dưới 3,5; Từ 3,5 đến dưới 5,0; Từ 5,0 đến 6,5; Trên 6,5. Chia theo `muc_do` thì nhãn là tên nhóm.

## Cách `muc_do`

`cach_chia_nhom` = `muc_do`. Cần bảng câu hỏi có `muc_do`.

1. Xét các mức theo thứ tự Biết, Hiểu, Vận dụng. Bỏ mức không có đơn vị nào. Gọi L là số mức còn lại.
2. Học sinh đạt một mức khi tỷ lệ đúng ở mức đó từ `nguong_dat_muc` (mặc định 0,5).
3. Bậc t là số mức đạt liên tiếp tính từ mức thấp nhất, từ 0 đến L.
4. Nhóm = `floor(t × (N−1) / L + 0,5) + 1`.

Với 4 nhóm và 3 mức, kết quả trùng ý bản đề xuất:

| t | Đạt các mức | Nhóm |
| --- | --- | --- |
| 0 | chưa đạt Biết | 1 |
| 1 | đạt Biết, chưa đạt Hiểu | 2 |
| 2 | đạt Hiểu, chưa đạt Vận dụng | 3 |
| 3 | đạt cả ba | 4 |

Với 3 nhóm và 3 mức: t = 0 → nhóm 1; t = 1 và 2 → nhóm 2; t = 3 → nhóm 3.

Ví dụ tỷ lệ đúng theo mức, `nguong_dat_muc` = 0,5, 4 nhóm:

| Học sinh | Biết | Hiểu | Vận dụng | t | Nhóm |
| --- | --- | --- | --- | --- | --- |
| HS0004 | 0,25 | 0,0 | 0,0 | 0 | 1 |
| HS0009 | 0,75 | 0,3333 | 0,0 | 1 | 2 |
| HS0015 | 0,5 | 0,5 | 0,4 | 2 | 3 |
| HS0022 | 1,0 | 1,0 | 1,0 | 3 | 4 |

## `ly_do_nhom`

Một câu nêu căn cứ, ví dụ: "Điểm 3,5 dưới ngưỡng 4,0" hoặc "Đạt Biết, chưa đạt Hiểu".

## Thứ tự và nhóm cuối cùng

1. Bước 3 (phân tích): AI tính `nhom_de_xuat` và `ly_do_nhom` ngay khi phân tích.
2. Bước 4 (kiểm chứng): giáo viên kiểm, giữ hoặc sửa, chốt bằng `nhom_gv` qua `ghi_quyet_dinh`.
3. Bước 5 (can thiệp): dùng nhóm cuối cùng, tức `nhom_gv` nếu có, không thì `nhom_de_xuat`.

Quyết định của giáo viên luôn thắng. Không gắn nhóm cố định; sau mỗi giai đoạn, học sinh có thể chuyển nhóm.

## Ghi sổ

`KetQua.nhom_de_xuat`, `KetQua.ly_do_nhom` (bước 3), `KetQua.nhom_gv` (bước 4), `NhatKy`.

## Lỗi hay gặp

- **Đổi số nhóm giữa các bài.** Không so sánh được nhóm giữa hai bài.
- **Để AI tự gán nhóm cuối.** Nhóm cuối là `nhom_gv` do giáo viên quyết.
- **Nhầm ngưỡng cuối.** Điểm bằng ngưỡng cuối ở nhóm N−1, không phải nhóm N.
- **Dùng `muc_do` khi thiếu bảng câu hỏi.** Không có `muc_do` thì dùng cách `diem`.
- **Để nhóm đề xuất thành nhóm cuối.** Nhóm đề xuất tính ở bước 3; giáo viên chốt ở bước 4 bằng `nhom_gv`; bước 5 dùng nhóm cuối cùng.
- **Tự viết lại nhãn nhóm.** Dùng nguyên văn `nhan_nhom`; tự viết dễ sai biên (4,0 và 5,5 thuộc nhóm 2).
