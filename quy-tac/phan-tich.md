# Phân tích bài kiểm tra

Phân tích theo từng câu và từng chủ đề, không chỉ điểm tổng. Mọi con số tính bằng mã.

## Đơn vị phân tích

- **Đơn vị chẩn đoán:** một câu ở phần I và III, một ý ở phần II. Xem [cham-diem.md](cham-diem.md).
- **Câu gốc:** gom các câu ở các mã đề khác nhau có cùng `noi_dung`.
- **Chủ đề:** `chu_de`; trống thì `noi_dung`; trống nữa thì `phan.cau` và cảnh báo.

Tỷ lệ đúng của một nhóm đơn vị:

```
ty_le = so_don_vi_dung / so_don_vi
```

Mẫu số là tổng số đơn vị chẩn đoán, kể cả ô bỏ trống.

## Tổng quan lớp

Với n học sinh, điểm `x_i`:

```
trung_binh = (1/n) × tổng x_i
do_lech_chuan = sqrt((1/(n−1)) × tổng (x_i − trung_binh)^2)
```

Độ lệch chuẩn luôn chia cho n−1, như hàm `STDEV.S` của Excel, cho cả mô tả lớp lẫn kiểm định ở [so-sanh.md](so-sanh.md), để giáo viên tự kiểm lại bằng Excel được. Chỉ có 1 giá trị thì để trống.

Kèm: thấp nhất, cao nhất, phân bố nhóm (số em mỗi nhóm).

Ví dụ: điểm 4,0; 5,0; 6,0; 7,0; 8,0.

| Chỉ số | Kết quả |
| --- | --- |
| n | 5 |
| trung bình | 6,0 |
| độ lệch chuẩn | 1,5811 |
| thấp nhất | 4,0 |
| cao nhất | 8,0 |

## Các bảng phân tích

- **Theo lớp:** mỗi lớp một dòng: n, trung bình, độ lệch chuẩn, thấp nhất, cao nhất.
- **Theo phần:** tỷ lệ đúng từng phần.
- **Theo câu gốc:** tỷ lệ đúng từng câu gốc, gom mọi mã đề.
- **Theo chủ đề:** tỷ lệ đúng từng chủ đề.
- **Theo mức độ:** tỷ lệ đúng từng mức Biết, Hiểu, Vận dụng.

## Điểm nghẽn của lớp

Chủ đề có tỷ lệ đúng dưới `nguong_yeu` (mặc định 0,5). Sắp từ thấp lên. Kèm các câu liên quan.

Ví dụ:

| Chủ đề | Đúng / đơn vị | Tỷ lệ | Điểm nghẽn |
| --- | --- | --- | --- |
| Công thức cơ bản | 1/4 | 0,25 | có |
| Định luật II Newton | 2/5 | 0,4 | có |
| Đồ thị | 4/5 | 0,8 | không |

## Phương án nhiễu ở phần I

Với mỗi câu phần I, theo từng mã đề: phương án sai được chọn nhiều nhất và số em chọn.

Chỉ làm được khi dữ liệu có phương án học sinh đã chọn. File OLM chỉ có `D`/`S` nên không có thông tin này; khi đó nói rõ là không phân tích được phương án nhiễu.

## Điểm yếu của từng học sinh

Một chủ đề là điểm yếu của em khi:

- tỷ lệ đúng của em ở chủ đề đó dưới `nguong_yeu`, và
- chủ đề có ít nhất `so_cau_toi_thieu` đơn vị.

Lấy tối đa `so_diem_yeu_toi_da` chủ đề: tỷ lệ thấp trước; đồng hạng thì nhiều đơn vị trước.

Ví dụ với HS0003, `so_cau_toi_thieu` = 2, `so_diem_yeu_toi_da` = 3:

| Chủ đề | Đúng / đơn vị | Tỷ lệ | Là điểm yếu |
| --- | --- | --- | --- |
| B | 0/2 | 0,0 | có, xếp 1 |
| A | 1/3 | 0,3333 | có, xếp 2 |
| C | 1/2 | 0,5 | không, không dưới ngưỡng |
| D | 0/1 | 0,0 | không, chỉ 1 đơn vị |

## Ghi sổ

`ChuDe` (mỗi em mỗi chủ đề một dòng: `so_don_vi`, `so_dung`, `ty_le`, `la_diem_yeu`), `KetQua.nhom_de_xuat` và `ly_do_nhom` (xem [chia-nhom.md](chia-nhom.md)), `NhatKy`.

## Học sinh cần chú ý

Danh sách này tính bằng mã, không tự đặt ngưỡng khác. Công cụ trả sẵn trong kết quả `phan_tich_bai` ở khóa `hoc_sinh_can_chu_y`; AI dùng nguyên danh sách đó.

1. Xét riêng từng lớp.
2. Nhóm thấp nhất của lớp là `max(3, làm tròn lên 10% số học sinh của lớp)` em có điểm thấp nhất.
3. Lấy các em thuộc nhóm 1 và có điểm nằm trong nhóm thấp nhất đó; em đồng điểm ở ngưỡng thì lấy hết. Nếu chưa đủ 3 em thì lấy 3 em nhóm 1 điểm thấp nhất.
4. Mỗi em kèm tối đa `so_diem_yeu_toi_da` điểm yếu lấy từ `ChuDe` của chính em đó. Không có điểm yếu đủ căn cứ thì ghi "chưa đủ căn cứ", không gán chung một nội dung cho mọi em.

Ví dụ lớp 40 em, 10% là 4 em: lấy các em nhóm 1 nằm trong 4 điểm thấp nhất của lớp.

## Lỗi hay gặp

- **Chia cho số câu của đề thay vì số đơn vị.** Phần II có 4 đơn vị mỗi câu.
- **Bỏ ô trống khỏi mẫu số.** Ô trống là chưa đạt.
- **Gộp chủ đề trống thành "khác" mà không cảnh báo.** Phải nói rõ chủ đề nào chưa gắn.
- **So tỷ lệ giữa các mã đề khác nhau.** Gom theo câu gốc trước.
- **Tự đặt ngưỡng cho danh sách em cần chú ý.** Dùng đúng luật ở mục trên; công cụ đã tính sẵn.
- **Dùng độ lệch chuẩn tổng thể.** Luôn chia cho n−1 như `STDEV.S`; chỉ có 1 giá trị thì để trống.
- **Nhẩm số.** Không có công cụ thì viết mã theo file này.
