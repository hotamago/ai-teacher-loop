# Chấm điểm

Chấm lại mọi bài bằng mã trước khi phân tích. Lệch quá 0,01 so với điểm trong file gốc thì dừng và báo giáo viên.

## Luật chấm

Luật nằm trong `ThongTin.luat_cham`, dạng JSON, mỗi phần một luật. Hai kiểu:

- `moi_cau`: mỗi câu đúng được `diem`.
- `dung_sai_4y`: đếm số ý đúng a–d của câu, tra `bang_diem`.

Mặc định cho đề Toán THPT cấu trúc 2025:

| Phần | Kiểu | Điểm |
| --- | --- | --- |
| I | `moi_cau` | 0,25 mỗi câu |
| II | `dung_sai_4y` | đúng 0/1/2/3/4 ý được 0 / 0,1 / 0,25 / 0,5 / 1 |
| III | `moi_cau` | 0,5 mỗi câu |

Ô bỏ trống tính là chưa đạt. Tổng làm tròn 2 chữ số.

## Công thức

Với mỗi học sinh:

```
diem_phan[phan] = tổng điểm các đơn vị đúng ở phần đó
diem = round(tổng diem_phan, 2)
```

- Phần `moi_cau`: `diem_phan = so_cau_dung × diem`.
- Phần `dung_sai_4y`: `diem_phan = tổng bang_diem[so_y_dung]` của từng câu.

Làm tròn một lần, ở tổng cuối. Không làm tròn từng phần rồi cộng.

## Ví dụ

Đề nhỏ: phần I 3 câu × 0,25; phần II 1 câu 4 ý; phần III 1 câu × 0,5.

| Học sinh | I đúng | II đúng ý | III đúng | Tổng trước làm tròn | `diem` |
| --- | --- | --- | --- | --- | --- |
| HS0007 | 2/3 | 3/4 | 1/1 | 0,5 + 0,5 + 0,5 | 1,5 |
| HS0012 | 1/3 | 2/4 | 0/1 | 0,25 + 0,25 + 0 | 0,5 |
| HS0021 | 3/3 | 1/4 | 1/1 | 0,75 + 0,1 + 0,5 | 1,35 |

Dòng HS0021 cho thấy vì sao phải làm tròn ở tổng: 0,75 + 0,1 + 0,5 = 1,35.

## Tự kiểm

So `diem` với `diem_goc` (điểm trong file nguồn):

- Lệch ≤ 0,01: khớp, ghi `KetQua`.
- Lệch > 0,01: dừng. Liệt kê các em lệch, kèm điểm chấm lại và điểm gốc. Hỏi giáo viên luật chấm có đúng đề không, hoặc dữ liệu có sai không. Không tự sửa điểm gốc.

Trên dữ liệu mẫu `../tests/fixtures/olm-ket-qua-mau.xlsx`, 399/399 học sinh phải khớp.

## Suy đáp án khi chưa có bảng câu hỏi

Khi bảng câu hỏi chưa có đáp án cho một đơn vị:

1. Xét riêng từng mã đề.
2. Lấy câu trả lời phổ biến nhất trong các bài có `D` ở đơn vị đó.
3. Không ai đúng: để trống đáp án và cảnh báo.

Đáp án suy ra chỉ để chấm, không thay đáp án chính thức. Ghi vào `CauHoi.dap_an` và ghi chú là suy ra.

## Đơn vị chẩn đoán

- Phần I và III: một câu là một đơn vị.
- Phần II: một ý (a, b, c, d) là một đơn vị.
- Bỏ các đơn vị có `loai_khoi_chan_doan`.
- Gom theo `chu_de`. Trống thì dùng `noi_dung`. Trống nữa thì dùng `phan.cau` và cảnh báo.

## Ghi sổ

`BaiKiemTra` (một dòng), `CauHoi` (nếu có bảng câu hỏi), `TraLoi` (mỗi đơn vị một dòng), `KetQua` (`diem`, `diem_goc`, `diem_phan`, `so_dung`, `so_sai`, `so_trong`), `NhatKy`.

## Lỗi hay gặp

- **Coi phần II là 1 câu.** Phần II có 4 đơn vị; chấm theo số ý đúng.
- **Làm tròn từng phần.** Cộng hết rồi mới làm tròn, nếu không sẽ lệch điểm gốc.
- **Bỏ qua ô trống.** Ô trống là chưa đạt, vẫn nằm trong mẫu số.
- **Dùng điểm gốc để phân tích.** Phải chấm lại; điểm gốc chỉ để đối chiếu.
- **Tự sửa điểm gốc khi lệch.** Dừng và hỏi.
