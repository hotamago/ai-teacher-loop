# Trí nhớ: Sổ theo dõi

Sổ theo dõi là trí nhớ duy nhất của quy trình. Một file Excel `so-theo-doi.xlsx`, giáo viên giữ. AI trò chuyện nhận sổ qua tệp tải lên và trả lại sổ đã cập nhật; agent có file thì đọc ghi trực tiếp; MCP đọc ghi qua tool. Không có định dạng thứ hai.

Định dạng sheet, cột, giá trị hợp lệ: xem `docs/DAC-TA.md` mục 4 và `src/teacher_loop/schema.py`.

## Đầu phiên: tìm hoặc tạo sổ

1. Tìm `so-theo-doi.xlsx` trong thư mục dữ liệu của giáo viên. Chưa có thư mục thì hỏi giáo viên muốn để ở đâu, rồi tạo bằng `teacher-loop khoi-tao <thư mục>`. Lệnh này tạo sẵn `goc/` (file gốc có tên thật), `an-danh/` (file đưa cho AI được), `ban-in/` (bản có tên để in) và `bao-cao/`.
2. Có sổ thì mở, đọc `ThongTin` trước.
3. Chưa có sổ thì tạo mới bằng `so_tao` (MCP), `teacher-loop so-tao` (lệnh), hoặc từ mẫu `mau/so-theo-doi.xlsx`. Hỏi giáo viên cấu hình: môn, năm học, lớp thực nghiệm, lớp đối chứng.
4. AI trò chuyện trên web: xin giáo viên tải sổ lên. Chưa có thì hướng dẫn tải mẫu `mau/so-theo-doi.xlsx`, điền `ThongTin`, rồi tải lên.

## Đọc gì trước mỗi loại việc

Luôn đọc `ThongTin` trước. Sau đó đọc đúng sheet của việc đang làm; không đọc cả sổ nếu không cần.

## Ghi gì sau mỗi loại việc

| Việc | Đọc sheet | Ghi sheet | Tool |
| --- | --- | --- | --- |
| Tạo sổ | — | tất cả | `so_tao` |
| Ẩn danh, gắn tên | `ThongTin` | `HocSinh`, `NhatKy` | `an_danh`, `gan_ten` |
| Nhập bài, chấm điểm | `ThongTin`, `BaiKiemTra`, `CauHoi` | `BaiKiemTra`, `TraLoi`, `KetQua`, `HocSinh`, `NhatKy` | `nhap_bai` |
| Lập bảng câu hỏi | `ThongTin`, `CauHoi` | `CauHoi`, `NhatKy` | `kiem_bang_cau_hoi`, `cap_nhat_bang_cau_hoi` |
| Phân tích bài | `ThongTin`, `KetQua`, `CauHoi` | `ChuDe`, `KetQua`, `NhatKy` | `phan_tich_bai` |
| Chia nhóm | `ThongTin`, `KetQua` | `KetQua` | `chia_nhom` |
| Quyết định của giáo viên | `ThongTin` | `KetQua`, `CanThiep`, `NhatKy` | `ghi_quyet_dinh` |
| Can thiệp | `ThongTin`, `ChuDe` | `CanThiep`, `NhatKy` | `ghi_can_thiep`; ghi kết quả sau thì thêm `cap_nhat` |
| Tiến bộ | `ThongTin`, `KetQua`, `CanThiep` | `NhatKy` | `tien_bo` |
| So sánh lớp | `ThongTin`, `KetQua` | `NhatKy` | `so_sanh_lop` |
| Thời gian | `ThongTin` | `ThoiGian`, `NhatKy` | `ghi_thoi_gian`, `tong_hop_thoi_gian` |
| Xuất báo cáo | các sheet liên quan | `NhatKy` | `xuat_bao_cao` |

## Ghi NhatKy

Mọi lần AI ghi sổ, mọi quyết định của giáo viên đều thêm một dòng `NhatKy`:

- `thoi_diem`: ngày `YYYY-MM-DD`.
- `viec`: việc đã làm, ví dụ `phan_tich_bai`.
- `chi_tiet`: bài nào, lớp nào, kết quả chính.
- `nguoi_quyet_dinh`: `AI` hoặc vai trò giáo viên, ví dụ `giao-vien`.

Không xóa dòng cũ. Sửa thì ghi đè đúng dòng và thêm dòng `NhatKy`.

## Trả sổ

- **Agent có file:** lưu sổ trong thư mục dữ liệu của giáo viên, không bao giờ trong repo này. Báo đường dẫn file.
- **MCP:** tool ghi trực tiếp; báo đã ghi gì.
- **AI trò chuyện trên web:** luôn đưa link tải sổ mới và nhắc giáo viên lưu đè bản cũ. Không kết thúc phiên mà không trả sổ.

## Sổ cũ hơn hoặc hai bản sổ

- Giáo viên đưa sổ cũ hơn: so `NhatKy` và danh sách bài với việc đã làm. Không ghi đè lên bản mới hơn. Nói rõ sổ này thiếu gì, hỏi giáo viên muốn dùng bản nào.
- Có hai bản sổ: đọc cả hai, liệt kê khác biệt theo từng sheet, để giáo viên chọn. Chỉ gộp khi giáo viên đồng ý; gộp thì thêm dòng chứ không xóa, và ghi `NhatKy`.
- Không tự đoán bản nào đúng. Mơ hồ thì dừng và hỏi.

## Sao lưu

- Trước khi sửa lớn, chép sổ thành `so-theo-doi-YYYY-MM-DD.xlsx` trong thư mục dữ liệu.
- Giữ Bảng mã hóa và sổ cùng chỗ; sao lưu cả hai.
- Không đưa sổ, Bảng mã hóa hay bản sao lưu vào repo công khai.
