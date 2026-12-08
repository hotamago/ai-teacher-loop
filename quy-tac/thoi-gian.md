# Thời gian làm việc của giáo viên

Đo cùng một loại việc trước và sau khi dùng AI, cùng đơn vị phút.

## Ghi nhật ký

Mỗi lần làm một việc, ghi một dòng `ThoiGian`:

| Cột | Ghi gì |
| --- | --- |
| `ngay` | `YYYY-MM-DD` |
| `cong_viec` | cùng một tên cho hai lần đo, ví dụ `phan-tich-bai-kiem-tra` |
| `cach_lam` | `truoc-ai` hoặc `co-ai` |
| `so_phut` | số phút thực tế |
| `ghi_chu` | lớp, bài, công cụ dùng |

## Công thức

Gom theo `cong_viec`, mỗi `cach_lam` một bên:

```
T_truoc = trung bình so_phut của cách làm truoc-ai
T_sau   = trung bình so_phut của cách làm co-ai
ty_le_tiet_kiem = (T_truoc − T_sau) / T_truoc
```

Thiếu một bên thì ghi "chưa đủ dữ liệu", không tính.

Ví dụ việc `phan-tich-bai-kiem-tra`:

| Lần | `cach_lam` | Phút |
| --- | --- | --- |
| 1 | `truoc-ai` | 90 |
| 2 | `truoc-ai` | 75 |
| 3 | `truoc-ai` | 80 |
| 1 | `co-ai` | 20 |
| 2 | `co-ai` | 15 |
| 3 | `co-ai` | 25 |

T_truoc = 81,67 phút; T_sau = 20,0 phút; tỷ lệ tiết kiệm = (81,67 − 20,0) / 81,67 = 0,7551 = 75,51%.

## Cách đo cho đỡ sai

- Bấm giờ thật, không ước.
- Cùng loại việc, cùng lớp, cùng độ dài đề.
- Đo ít nhất 3 lần mỗi bên.
- Tính cả thời gian sửa lại nội dung AI tạo.
- Đo cả việc không dùng AI, để có bên so sánh.

## Ghi sổ và báo cáo

`ThoiGian`, `NhatKy`, `bao-cao/thoi-gian-<ngay>.xlsx`.

## Lỗi hay gặp

- **So hai việc khác nhau.** Soạn đề và chấm bài là hai việc, đo riêng.
- **Chỉ đo lần đầu dùng AI.** Lần đầu thường chậm vì còn học công cụ; đo vài lần rồi lấy trung bình.
- **Quên thời gian sửa.** Thời gian thật là lúc làm đến lúc xong, kể cả sửa.
- **Không có bên `truoc-ai`.** Không có thì không tính được tỷ lệ tiết kiệm.
