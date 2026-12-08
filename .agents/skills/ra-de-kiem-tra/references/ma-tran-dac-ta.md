# Ma trận và bản đặc tả đề

Mẫu dùng khi lập ma trận và bản đặc tả cho `ra-de-kiem-tra`. Đây là khung chung, không gắn với một môn; thay chủ đề, số câu, thang điểm theo môn và cấp học. Cấu trúc mặc định theo định dạng thi tốt nghiệp THPT từ 2025.

## Cấu trúc đề mặc định (thi tốt nghiệp THPT từ 2025)

| Phần | Dạng | Số đơn vị trả lời | Điểm mỗi đơn vị | Ghi chú |
| --- | --- | --- | --- | --- |
| I | Trắc nghiệm nhiều lựa chọn | 1 câu | 0,25 | chọn 1 trong 4 phương án |
| II | Trắc nghiệm đúng–sai | 1 câu, 4 ý a–d | 0/0,1/0,25/0,5/1 theo số ý đúng | mỗi ý chấm độc lập |
| III | Trả lời ngắn | 1 câu | 0,5 | điền đáp án, chấm theo đáp án |

Tổng điểm và số câu do giáo viên chốt; bảng trên là mặc định khi không có quy định khác. Luật chấm chi tiết ở `quy-tac/cham-diem.md`.

## Ma trận đề

Bảng chủ đề × mức độ × số câu × điểm.

| Chủ đề | Biết | Hiểu | Vận dụng | Tổng số câu | Số điểm | Tỷ lệ % |
| --- | --- | --- | --- | --- | --- | --- |
| Chủ đề 1 | 2 | 1 | 1 | 4 | 1,0 | 10 |
| Chủ đề 2 | 1 | 2 | 1 | 4 | 1,0 | 10 |
| … | … | … | … | … | … | … |
| **Tổng** | … | … | … | … | 10,0 | 100 |

Quy ước:

- Mỗi ô ghi số câu; dòng tổng cộng theo cột và theo hàng.
- Tổng điểm phải bằng thang điểm của bài kiểm tra.
- Tỷ lệ % = điểm chủ đề / tổng điểm × 100, làm tròn 1 chữ số.
- Chủ đề ưu tiên lấy từ điểm yếu trong Sổ theo dõi, không dàn đều máy móc.

## Bản đặc tả đề

Mỗi câu một dòng, mô tả câu sẽ ra.

| Câu | Chủ đề | Mức độ | Yêu cầu cần đạt | Dạng câu | Điểm |
| --- | --- | --- | --- | --- | --- |
| I.1 | Chủ đề 1 | Biết | nhận biết khái niệm … | trắc nghiệm 4 phương án | 0,25 |
| II.1 | Chủ đề 2 | Hiểu | giải thích được … | đúng–sai 4 ý | 1,0 |
| III.1 | Chủ đề 1 | Vận dụng | vận dụng vào tình huống … | trả lời ngắn | 0,5 |

Quy ước:

- `Yêu cầu cần đạt` viết theo chương trình giáo dục phổ thông 2018, bắt đầu bằng động từ đo được: nhận biết, giải thích, vận dụng…
- `Mức độ` chỉ là Biết, Hiểu, Vận dụng.
- `Dạng câu` khớp với phần trong cấu trúc đề.
- Số dòng bằng tổng số câu trong ma trận.

## Đề tương đương

Đề tương đương giữ nguyên ma trận và bản đặc tả, chỉ thay câu hỏi:

- cùng số câu, cùng chủ đề, cùng mức độ, cùng thang điểm;
- độ khó tương đương, không dễ hơn hay khó hơn rõ rệt;
- không trùng câu với đề gốc;
- dùng cho lớp đối chứng hoặc thi lại.

## Rà lỗi đề

Kiểm theo thứ tự:

1. Đáp án: đúng, đủ, không mơ hồ.
2. Dữ kiện: đủ để giải, không thiếu, không thừa gây nhiễu vô ích.
3. Đơn vị, ký hiệu: thống nhất trong cả đề.
4. Trùng ý: hai câu không kiểm cùng một điều theo cùng một cách.
5. Mức độ: đúng như bản đặc tả.
6. Điểm: khớp ma trận và thang điểm.
7. Trình bày: theo `quy-tac/trinh-bay.md`.
