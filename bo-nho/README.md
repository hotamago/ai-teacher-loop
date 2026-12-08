# Trí nhớ: Sổ theo dõi

Sổ theo dõi là trí nhớ duy nhất của quy trình. Một file Excel `so-theo-doi.xlsx`, giáo viên giữ. AI trò chuyện nhận sổ qua tệp tải lên và trả lại sổ đã cập nhật; agent có file thì đọc ghi trực tiếp; MCP đọc ghi qua tool. Không có định dạng thứ hai.

Định dạng sheet, cột, giá trị hợp lệ: lược đồ dưới đây; nguồn chuẩn ở `docs/DAC-TA.md` mục 4 và `src/teacher_loop/schema.py`.

## Lược đồ Sổ theo dõi

Sổ có đúng 10 sheet, không thêm sheet. Dòng 1 là tên cột, dữ liệu từ dòng 2. Bảng này để AI trò chuyện trên web đọc một file là đủ; nguồn chuẩn ở `docs/DAC-TA.md` mục 4 và `src/teacher_loop/schema.py`.

| Sheet | Cột |
| --- | --- |
| `ThongTin` | `khoa`, `gia_tri` |
| `HocSinh` | `ma_hs`, `lop`, `ghi_chu` |
| `BaiKiemTra` | `ma_bai`, `ten`, `ngay`, `loai`, `lop`, `thang_diem`, `nguon`, `ghi_chu` |
| `CauHoi` | `ma_bai`, `ma_de`, `phan`, `cau`, `dap_an`, `noi_dung`, `chu_de`, `muc_do`, `yeu_cau_can_dat`, `loai_khoi_chan_doan` |
| `TraLoi` | `ma_bai`, `ma_hs`, `ma_de`, `phan`, `cau`, `tra_loi`, `dung` |
| `KetQua` | `ma_bai`, `ma_hs`, `lop`, `ma_de`, `diem`, `diem_goc`, `diem_phan`, `so_dung`, `so_sai`, `so_trong`, `nhom_de_xuat`, `ly_do_nhom`, `nhom_gv` |
| `ChuDe` | `ma_bai`, `ma_hs`, `chu_de`, `so_don_vi`, `so_dung`, `ty_le`, `la_diem_yeu` |
| `CanThiep` | `ngay`, `ma_bai_can_cu`, `doi_tuong`, `noi_dung`, `hoc_lieu`, `nguoi_thuc_hien`, `ket_qua_sau`, `ghi_chu` |
| `ThoiGian` | `ngay`, `cong_viec`, `cach_lam`, `so_phut`, `ghi_chu` |
| `NhatKy` | `thoi_diem`, `viec`, `chi_tiet`, `nguoi_quyet_dinh` |

`ThongTin` giữ cấu hình, mỗi dòng một khóa: `phien_ban_so` (1), `mon`, `nam_hoc`, `lop_thuc_nghiem`, `lop_doi_chung` (ngăn bằng dấu phẩy), `cach_chia_nhom` (`diem` hoặc `muc_do`), `ten_nhom` (ngăn bằng `|`), `nguong_diem` (ví dụ `4.0|5.5`), `nguong_dat_muc`, `nguong_yeu`, `so_cau_toi_thieu`, `so_diem_yeu_toi_da`, `luat_cham` (JSON). Giá trị mặc định ở `src/teacher_loop/schema.py`.

**Bảng mã hóa** là file riêng `bang-ma-hoa.xlsx`, sheet `MaHoa`, các cột `ma_hs`, `ho_ten`, `lop`, `so_bao_danh`, `ngay_sinh`, `ghi_chu`. Mã `HS` + 4 chữ số, cấp tăng dần, không dùng lại.

## Đầu phiên: tìm hoặc tạo sổ

1. Agent có quyền đọc ghi file: tìm `so-theo-doi.xlsx` trong thư mục dữ liệu của giáo viên. Chưa có thư mục thì hỏi giáo viên muốn để ở đâu, rồi tạo bằng `teacher-loop khoi-tao <thư mục>`. Lệnh này tạo sẵn `goc/` (file gốc có tên thật), `an-danh/` (file đưa cho AI được), `ban-in/` (bản có tên để in) và `bao-cao/`.
2. Có sổ thì mở, đọc `ThongTin` trước.
3. Chưa có sổ thì tạo mới bằng `so_tao` (MCP), `teacher-loop so-tao` (lệnh), hoặc từ mẫu `mau/so-theo-doi.xlsx`. Hỏi giáo viên cấu hình: môn, năm học, lớp thực nghiệm, lớp đối chứng.
4. AI trò chuyện trên web: giáo viên gửi sổ qua chat. Chưa có thì tự tạo đúng lược đồ trên với cấu hình mặc định, không hỏi; chỉ hỏi khi thiếu thứ không suy được, ví dụ lớp thực nghiệm và lớp đối chứng khi cần so sánh.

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
- **AI trò chuyện trên web:** trả cả Sổ theo dõi và Bảng mã hóa, dặn ngắn: "Cô lưu 2 file này, lần sau gửi lại kèm bài mới." Không kết thúc phiên mà không trả sổ.

## Sổ cũ hơn hoặc hai bản sổ

- Giáo viên đưa sổ cũ hơn: so `NhatKy` và danh sách bài với việc đã làm. Không ghi đè lên bản mới hơn. Nói rõ sổ này thiếu gì, hỏi giáo viên muốn dùng bản nào.
- Có hai bản sổ: đọc cả hai, liệt kê khác biệt theo từng sheet, để giáo viên chọn. Chỉ gộp khi giáo viên đồng ý; gộp thì thêm dòng chứ không xóa, và ghi `NhatKy`.
- Không tự đoán bản nào đúng. Mơ hồ thì dừng và hỏi.

## Sao lưu

- Trước khi sửa lớn, chép sổ thành `so-theo-doi-YYYY-MM-DD.xlsx` trong thư mục dữ liệu.
- Giữ Bảng mã hóa và sổ cùng chỗ; sao lưu cả hai.
- Không đưa sổ, Bảng mã hóa hay bản sao lưu vào repo công khai.
