# Danh mục minh chứng

Mỗi minh chứng trong bản sáng kiến: sinh ra ở bước nào, từ sheet hay báo cáo nào, lưu ở đâu, đặt tên thế nào.

## Thư mục dữ liệu

`teacher-loop khoi-tao <thư mục>` tạo thư mục dữ liệu của giáo viên:

```
<thư mục>/
  AGENTS.md            chỉ dẫn cho agent khi mở thư mục này
  so-theo-doi.xlsx     Sổ theo dõi, trí nhớ duy nhất của quy trình
  bang-ma-hoa.xlsx     Bảng mã hóa, giáo viên giữ; AI web nhận khi giáo viên gửi kèm
  goc/                 file gốc có tên thật, đề, bảng câu hỏi; chỉ trên máy giáo viên
  an-danh/             file kết quả đã ẩn danh, đưa cho AI được
  ban-in/              bản có tên để in; chỉ trên máy giáo viên
  bao-cao/             báo cáo xuất ra
```

## Quy ước đặt tên

- Ngày trong tên file dạng `YYYY-MM-DD`.
- File bảng: `.xlsx`. File văn bản: `.docx`.
- `an-danh/<ma_bai>-<nguon>.xlsx` — file kết quả đã ẩn danh, ví dụ `an-danh/kttx1-olm.xlsx`.
- `goc/bang-cau-hoi-<ma_bai>.xlsx` — bảng câu hỏi của bài, bản gốc; bản đã ẩn danh để ở `an-danh/`.
- `goc/de-<ma_bai>.docx` — đề gốc.
- `bao-cao/<loai>-<pham_vi>-<ngay>.<ext>` — báo cáo, ví dụ `bao-cao/tien-bo-12A1-2025-10-15.xlsx`.

## Danh mục

| Minh chứng | Sinh ra ở bước | Từ sheet hay báo cáo | Lưu ở | Tên file |
| --- | --- | --- | --- | --- |
| Đề khảo sát đầu vào | 1 Thu thập | đề gốc, `BaiKiemTra` | `goc/` | `goc/de-<ma_bai>.docx` |
| Bảng điểm đầu vào | 1 Thu thập | `KetQua` (`diem`, `diem_goc`) | `bao-cao/` | `bao-cao/phan-tich-<ma_bai>-<ngay>.xlsx` |
| Kết quả từng câu | 1 Thu thập | `TraLoi` | `an-danh/` | `an-danh/<ma_bai>-<nguon>.xlsx` |
| File phân tích AI | 3 Phân tích | `ChuDe`, `KetQua.nhom_de_xuat` | `bao-cao/` | `bao-cao/phan-tich-<ma_bai>-<ngay>.xlsx` |
| Prompt sử dụng | 3–7 | `cau-lenh/` | `bao-cao/` | `bao-cao/prompt-<ngay>.docx` |
| Nhận xét của AI | 3 Phân tích | kết quả phân tích | `bao-cao/` | `bao-cao/phan-tich-<ma_bai>-<ngay>.docx` |
| Nhận xét kiểm chứng của giáo viên | 4 Kiểm chứng | `NhatKy` (`viec` = `kiem-chung`), `KetQua.nhom_gv` | `bao-cao/` | `bao-cao/kiem-chung-<ma_bai>-<ngay>.docx` |
| Danh sách phân nhóm | 4–5 | `KetQua.nhom_gv` | `bao-cao/` | `bao-cao/phan-nhom-<ma_bai>-<ngay>.xlsx` |
| Phiếu hoặc bài tập can thiệp | 5 Can thiệp | `CanThiep.hoc_lieu` | `bao-cao/` | `bao-cao/hoc-lieu-<nhom>-<ngay>.docx` |
| Kết quả sau can thiệp | 6 Đánh giá lại | `CanThiep.ket_qua_sau`, `KetQua` bài sau | `bao-cao/` | `bao-cao/tien-bo-<lop>-<ngay>.xlsx` |
| Bảng theo dõi tiến bộ | 6 Đánh giá lại | `KetQua`, `CanThiep` | `bao-cao/` | `bao-cao/tien-bo-<lop>-<ngay>.xlsx` |
| Nhật ký thời gian | 7 Cải tiến | `ThoiGian` | `bao-cao/` | `bao-cao/thoi-gian-<ngay>.xlsx` |
| Phiếu khảo sát học sinh | 6–7 | phiếu giấy hoặc biểu mẫu | `goc/` | `goc/khao-sat-hoc-sinh-<ngay>.docx` |
| Sản phẩm dạy học | 5 Can thiệp | `CanThiep.hoc_lieu` | `bao-cao/` | `bao-cao/hoc-lieu-<nhom>-<ngay>.docx` |
| Đề kiểm tra cuối thực nghiệm | 6 Đánh giá lại | `BaiKiemTra` (`loai` = `cuoi-ky`) | `goc/` | `goc/de-<ma_bai>.docx` |

## Báo cáo tổng hợp

| Báo cáo | Sinh ra ở bước | Từ sheet | Tên file |
| --- | --- | --- | --- |
| So sánh thực nghiệm và đối chứng | 7 Cải tiến | `KetQua` hai lớp, `ThongTin` | `bao-cao/so-sanh-<ngay>.docx` |
| Kết quả sáng kiến | 7 Cải tiến | tổng hợp các báo cáo trên | `bao-cao/ket-qua-sang-kien-<ngay>.docx` |

## Nguyên tắc

- Minh chứng phải tái tạo được: từ Sổ theo dõi và file trong `an-danh/`, chạy lại công cụ là ra đúng số trong báo cáo.
- Không để họ tên trong `an-danh/` và `bao-cao/`. Bản có tên để in làm riêng trong `ban-in/`, trên máy giáo viên; AI web in bảng có tên bằng mã khi giáo viên gửi kèm Bảng mã hóa, không dán tên vào chat.
- Mỗi lần xuất báo cáo, thêm một dòng `NhatKy` ghi tên file và ngày.
- Prompt đã dùng lưu nguyên văn, kèm ngày và việc.
