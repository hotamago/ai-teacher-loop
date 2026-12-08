# Bước 4 — Giáo viên kiểm chứng

Đây là bước quyết định của sáng kiến: AI đề xuất, giáo viên kiểm, giáo viên quyết định. Không có bước này thì quy trình chỉ là một công cụ tạo nội dung.

## Mục đích

Xác nhận hoặc sửa từng nhận định của AI và chốt nhóm trước khi can thiệp. Mọi quyết định được ghi lại và thắng đề xuất.

## Đầu vào

Kết quả bước 3, hiểu biết của giáo viên về lớp, bài kiểm tra gốc, đáp án.

## Việc AI làm

1. Trình bày từng nhận định thành một dòng, kèm căn cứ: số liệu, câu liên quan, mã học sinh.
2. Tách rõ đâu là số liệu, đâu là phỏng đoán.
3. Nêu chỗ AI chưa chắc: chủ đề trống, đáp án suy ra, mẫu nhỏ.
4. Chờ giáo viên trả lời. Không tự ghi quyết định thay giáo viên.
5. Ghi quyết định vào sổ theo mục dưới.

## Việc giáo viên làm

Kiểm theo năm nhóm việc, theo thứ tự:

| Kiểm gì | Câu hỏi | Ghi vào đâu |
| --- | --- | --- |
| Số liệu | Điểm chấm lại có khớp điểm gốc? Tỷ lệ đúng có đúng? | `NhatKy` nếu có sửa |
| Nhận định | Điểm nghẽn có đúng với cảm nhận về lớp? Câu sai nhiều có đúng? | `NhatKy` |
| Nguyên nhân | Phỏng đoán của AI có hợp lý? Sai vì đọc đồ thị, vì tính toán, hay vì chưa học? | `NhatKy` |
| Học sinh | Danh sách em yếu có đúng em? Có em nào bị bỏ sót? | `KetQua.nhom_gv` |
| Quyết định | Giữ, sửa, hay bỏ từng đề xuất? | `KetQua.nhom_gv`, `NhatKy` |

Giáo viên phải quyết ít nhất: nhóm của từng em, chủ đề nào dạy lại, em nào cần hỗ trợ riêng.

## Cách ghi quyết định

Mỗi quyết định một dòng `NhatKy`:

| Cột | Ghi gì |
| --- | --- |
| `thoi_diem` | ngày giờ |
| `viec` | `kiem-chung` |
| `chi_tiet` | nhận định, quyết định, lý do sửa |
| `nguoi_quyet_dinh` | tên giáo viên |

Nhóm cuối của từng em ghi vào `KetQua.nhom_gv` bằng `ghi_quyet_dinh`. Không xóa `nhom_de_xuat`; giữ cả hai để đối chiếu.

Ví dụ một dòng: "AI đề xuất HS0012 nhóm 1 vì điểm 3,5. Giáo viên đổi sang nhóm 2: em nghỉ ốm hai tuần trước bài, sẽ kiểm lại sau bài bù."

## Đầu ra và sheet

`KetQua.nhom_gv`, `NhatKy`, báo cáo `bao-cao/kiem-chung-<ma_bai>-<ngay>.docx` nếu giáo viên cần lưu.

## Skill liên quan

`phan-tich-bai-kiem-tra`.

## Lỗi hay gặp

- **Đồng ý cho xong.** Kiểm chứng là đọc từng nhận định, không phải bấm đồng ý.
- **AI tự ghi quyết định.** Chỉ ghi khi giáo viên nói rõ.
- **Sửa mà không ghi lý do.** Lý do là minh chứng cho bản sáng kiến.
- **Chỉ kiểm điểm tổng.** Phải kiểm cả điểm nghẽn, điểm yếu, danh sách em.
- **Xóa nhóm đề xuất.** Giữ cả đề xuất và quyết định để so.
