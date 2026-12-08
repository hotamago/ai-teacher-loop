# Quy trình AI – Teacher Loop

Bảy bước lặp lại sau mỗi lần đánh giá. Giáo viên kiểm chứng ở bước 4 và quyết định ở mọi bước; AI đề xuất và tính toán.

## Sơ đồ

```mermaid
flowchart LR
    B1[1 Thu thập] --> B2[2 Chuẩn hóa và ẩn danh]
    B2 --> B3[3 Phân tích]
    B3 --> B4[4 Giáo viên kiểm chứng]
    B4 --> B5[5 Can thiệp]
    B5 --> B6[6 Đánh giá lại]
    B6 --> B7[7 Cải tiến]
    B7 -->|vòng sau| B1
```

## Bước, skill và sheet

| Bước | File | Skill | Ghi vào sổ |
| --- | --- | --- | --- |
| 1 Thu thập | [1-thu-thap.md](1-thu-thap.md) | `an-toan-du-lieu`, `lap-bang-cau-hoi`, `phan-tich-bai-kiem-tra` | `ThongTin`, `HocSinh`, `BaiKiemTra`, `CauHoi`, `TraLoi`, `KetQua` |
| 2 Chuẩn hóa và ẩn danh | [2-chuan-hoa.md](2-chuan-hoa.md) | `an-toan-du-lieu` | `HocSinh`, `TraLoi`, `KetQua`, `NhatKy` |
| 3 Phân tích | [3-phan-tich.md](3-phan-tich.md) | `phan-tich-bai-kiem-tra` | `ChuDe`, `KetQua.nhom_de_xuat`, `NhatKy` |
| 4 Kiểm chứng | [4-kiem-chung.md](4-kiem-chung.md) | `phan-tich-bai-kiem-tra` | `KetQua.nhom_gv`, `NhatKy` |
| 5 Can thiệp | [5-can-thiep.md](5-can-thiep.md) | `phan-nhom-can-thiep`, `thiet-ke-bai-day` | `CanThiep`, `NhatKy` |
| 6 Đánh giá lại | [6-danh-gia-lai.md](6-danh-gia-lai.md) | `phan-tich-bai-kiem-tra`, `ho-so-tien-bo` | `BaiKiemTra`, `TraLoi`, `KetQua`, `ChuDe`, `CanThiep.ket_qua_sau` |
| 7 Cải tiến | [7-cai-tien.md](7-cai-tien.md) | `ho-so-tien-bo`, `danh-gia-sang-kien`, `cong-viec-giao-vien` | `NhatKy`, `ThoiGian`, báo cáo |

Công thức tính ở `../quy-tac/`. Định dạng sổ ở `../docs/DAC-TA.md` mục 4.

## Một vòng lặp mẫu

Từ khảo sát đầu vào tới cuối kỳ, một lớp 12 (ví dụ minh họa):

1. **Tuần 1 — Thu thập.** Giáo viên chạy khảo sát đầu vào, xuất file từ OLM. Ẩn danh thành `HS0001`… rồi đưa file đã ẩn danh và Sổ theo dõi cho AI. AI nhập bài, chấm lại, đối chiếu điểm gốc: 42/42 em khớp.
2. **Tuần 1 — Phân tích.** AI báo lớp yếu "Định luật II Newton" (tỷ lệ đúng 0,4) và "Công thức cơ bản" (0,25); 9 em yếu từ 2 chủ đề trở lên; đề xuất nhóm cho từng em.
3. **Tuần 1 — Kiểm chứng.** Giáo viên xem từng nhận định, sửa một chỗ: câu 12 bị gắn sai chủ đề. AI sửa bảng câu hỏi, phân tích lại. Giáo viên chốt nhóm.
4. **Tuần 2–3 — Can thiệp.** AI soạn phiếu ôn theo nhóm; giáo viên duyệt, dạy lại 2 tiết, giao bài phân hóa. Mỗi biện pháp ghi một dòng `CanThiep`.
5. **Tuần 4 — Đánh giá lại.** Kiểm tra thường xuyên 1. AI nhập, phân tích, so với khảo sát đầu vào: 7/9 em yếu đã tăng ít nhất 0,5 điểm.
6. **Tuần 5–8 — Lặp lại.** Vòng mới cho chủ đề còn yếu. Giữa kỳ và cuối kỳ là các mốc đánh giá lại lớn.
7. **Cuối kỳ — Cải tiến.** AI so sánh lớp thực nghiệm và đối chứng, tổng hợp thời gian tiết kiệm, viết báo cáo. Giáo viên quyết định điều chỉnh cho năm sau.

## Cách dùng
- AI trò chuyện trên web: đọc `../llms-full.txt`, làm theo từng bước khi giáo viên nhờ.
- Agent có quyền đọc ghi file: đọc `../AGENTS.md`, tự nạp skill theo bảng trong đó.
- Mỗi bước một file; bước nào chưa rõ thì đọc file của bước đó, không đoán.
