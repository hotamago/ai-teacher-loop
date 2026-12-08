# Đối chiếu với bản đề xuất sáng kiến

Dùng khi viết bản sáng kiến: mỗi mục của bản đề xuất nằm ở đâu trong repo.

Tên đề tài dạng chung: "Ứng dụng trí tuệ nhân tạo xây dựng quy trình hỗ trợ dạy học, theo dõi tiến bộ học sinh và nâng cao hiệu quả công việc của giáo viên".

## Ý chính và điểm mới

| Ý của bản đề xuất | Nằm ở đâu |
| --- | --- |
| AI chuyển từ công cụ tạo nội dung thành công cụ hỗ trợ ra quyết định dựa trên dữ liệu | [README](../README.md), [quy-trinh/README.md](../quy-trinh/README.md) |
| Quy trình tích hợp AI xuyên suốt, không chỉ dùng ChatGPT hay Gemini | [quy-trinh/README.md](../quy-trinh/README.md), [AGENTS.md](../AGENTS.md) |
| Dữ liệu dùng lại cho nhận xét, báo cáo, kế hoạch, phụ đào, trao đổi chuyên môn | [quy-trinh/7-cai-tien.md](../quy-trinh/7-cai-tien.md), [cau-lenh/10-nhan-xet-bao-cao.md](../cau-lenh/10-nhan-xet-bao-cao.md), [cau-lenh/11-cong-tac-chu-nhiem.md](../cau-lenh/11-cong-tac-chu-nhiem.md) |

## Mục tiêu cụ thể

| Mục tiêu | Nằm ở đâu |
| --- | --- |
| AI hỗ trợ thiết kế học liệu theo năng lực | [cau-lenh/07-soan-hoc-lieu-phan-hoa.md](../cau-lenh/07-soan-hoc-lieu-phan-hoa.md), skill `thiet-ke-bai-day` |
| Phân tích bài kiểm tra, xác định kiến thức yếu, phân nhóm | [quy-trinh/3-phan-tich.md](../quy-trinh/3-phan-tich.md), [quy-tac/phan-tich.md](../quy-tac/phan-tich.md), [quy-tac/chia-nhom.md](../quy-tac/chia-nhom.md) |
| Hồ sơ theo dõi tiến bộ qua các lần đánh giá | [quy-tac/tien-bo.md](../quy-tac/tien-bo.md), [cau-lenh/08-tien-bo.md](../cau-lenh/08-tien-bo.md) |
| Đề xuất ôn tập, bài tập, nhiệm vụ khác nhau cho từng nhóm | [quy-trinh/5-can-thiep.md](../quy-trinh/5-can-thiep.md), [cau-lenh/06-chia-nhom-can-thiep.md](../cau-lenh/06-chia-nhom-can-thiep.md) |
| Hỗ trợ tổng hợp điểm, nhận xét, kế hoạch, báo cáo, chuẩn hóa tài liệu | [cau-lenh/10-nhan-xet-bao-cao.md](../cau-lenh/10-nhan-xet-bao-cao.md), [cau-lenh/11-cong-tac-chu-nhiem.md](../cau-lenh/11-cong-tac-chu-nhiem.md) |
| Đo cải thiện kết quả học sinh và thời gian giáo viên trước và sau | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md), [quy-tac/thoi-gian.md](../quy-tac/thoi-gian.md), [cau-lenh/12-so-sanh-viet-ket-qua.md](../cau-lenh/12-so-sanh-viet-ket-qua.md) |
| Nguyên tắc dùng AI an toàn | [quy-tac/an-toan.md](../quy-tac/an-toan.md) |

## Câu hỏi nghiên cứu

| Câu hỏi | Trả lời bằng |
| --- | --- |
| AI phân tích dữ liệu có giúp phát hiện chính xác hơn kiến thức hạn chế không | [quy-tac/phan-tich.md](../quy-tac/phan-tich.md), bước 4 kiểm chứng ghi lại chỗ AI đúng và sai |
| Phân hóa theo kết quả phân tích có giúp tiến bộ hơn ôn tập chung không | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) so lớp thực nghiệm và đối chứng |
| AI giảm bao nhiêu thời gian | [quy-tac/thoi-gian.md](../quy-tac/thoi-gian.md) |
| Quy trình nào giữ giáo viên là người kiểm tra và quyết định cuối | [quy-trinh/4-kiem-chung.md](../quy-trinh/4-kiem-chung.md) |
| Có nhân rộng được không | [Nhân rộng](#nhân-rộng) bên dưới |

## Sáu giải pháp

| Giải pháp | Nằm ở đâu |
| --- | --- |
| GP1: an toàn, có kiểm soát | [quy-tac/an-toan.md](../quy-tac/an-toan.md), [quy-trinh/2-chuan-hoa.md](../quy-trinh/2-chuan-hoa.md), skill `an-toan-du-lieu` |
| GP2: hỗ trợ thiết kế dạy học | [quy-trinh/5-can-thiep.md](../quy-trinh/5-can-thiep.md), [cau-lenh/07-soan-hoc-lieu-phan-hoa.md](../cau-lenh/07-soan-hoc-lieu-phan-hoa.md), skill `thiet-ke-bai-day` |
| GP3: phân tích kết quả học tập | [quy-trinh/3-phan-tich.md](../quy-trinh/3-phan-tich.md), [quy-tac/phan-tich.md](../quy-tac/phan-tich.md), [quy-tac/cham-diem.md](../quy-tac/cham-diem.md) |
| GP4: phân nhóm và can thiệp | [quy-tac/chia-nhom.md](../quy-tac/chia-nhom.md), [quy-trinh/5-can-thiep.md](../quy-trinh/5-can-thiep.md), skill `phan-nhom-can-thiep` |
| GP5: hồ sơ theo dõi tiến bộ | [quy-tac/tien-bo.md](../quy-tac/tien-bo.md), [quy-trinh/6-danh-gia-lai.md](../quy-trinh/6-danh-gia-lai.md), skill `ho-so-tien-bo` |
| GP6: công việc giáo viên | [cau-lenh/09-ra-de.md](../cau-lenh/09-ra-de.md), [cau-lenh/10-nhan-xet-bao-cao.md](../cau-lenh/10-nhan-xet-bao-cao.md), [cau-lenh/11-cong-tac-chu-nhiem.md](../cau-lenh/11-cong-tac-chu-nhiem.md), skill `ra-de-kiem-tra`, `cong-viec-giao-vien` |

## Bảy bước

| Bước | File |
| --- | --- |
| 1 Thu thập | [quy-trinh/1-thu-thap.md](../quy-trinh/1-thu-thap.md) |
| 2 Chuẩn hóa và ẩn danh | [quy-trinh/2-chuan-hoa.md](../quy-trinh/2-chuan-hoa.md) |
| 3 Phân tích | [quy-trinh/3-phan-tich.md](../quy-trinh/3-phan-tich.md) |
| 4 Giáo viên kiểm chứng | [quy-trinh/4-kiem-chung.md](../quy-trinh/4-kiem-chung.md) |
| 5 Can thiệp | [quy-trinh/5-can-thiep.md](../quy-trinh/5-can-thiep.md) |
| 6 Đánh giá lại | [quy-trinh/6-danh-gia-lai.md](../quy-trinh/6-danh-gia-lai.md) |
| 7 Cải tiến | [quy-trinh/7-cai-tien.md](../quy-trinh/7-cai-tien.md) |

## Chỉ số

| Chỉ số | Công thức ở |
| --- | --- |
| Điểm trung bình X̄ | [quy-tac/phan-tich.md](../quy-tac/phan-tich.md) |
| Mức tăng ΔX = X_sau − X_trước | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |
| Tỷ lệ tiến bộ P = N_tiến bộ / N_tổng × 100% | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |
| Tỷ lệ kiến thức đạt yêu cầu | [quy-tac/phan-tich.md](../quy-tac/phan-tich.md) (tỷ lệ đúng theo chủ đề) |
| Tỷ lệ hoàn thành nhiệm vụ | [quy-tac/phan-tich.md](../quy-tac/phan-tich.md) (số đơn vị đúng trên tổng đơn vị) |
| Tỷ lệ học sinh yếu giảm | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) (tỷ lệ nhóm 1) |
| Thời gian trước và sau AI, tỷ lệ tiết kiệm | [quy-tac/thoi-gian.md](../quy-tac/thoi-gian.md) |

## Thiết kế thực nghiệm

| Phần | Nằm ở đâu |
| --- | --- |
| Khảo sát đầu vào chung cho hai lớp tương đương | [quy-trinh/1-thu-thap.md](../quy-trinh/1-thu-thap.md), [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |
| Lớp thực nghiệm áp dụng quy trình, lớp đối chứng dạy thông thường | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |
| So sánh giữa kỳ và cuối kỳ | [quy-trinh/6-danh-gia-lai.md](../quy-trinh/6-danh-gia-lai.md), [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |
| Kiểm định Welch, Cohen's d, cảnh báo mẫu nhỏ | [quy-tac/so-sanh.md](../quy-tac/so-sanh.md) |

## Minh chứng

Danh mục đầy đủ: [MINH-CHUNG.md](MINH-CHUNG.md).

## Sản phẩm mong muốn

| Sản phẩm | Nằm ở đâu |
| --- | --- |
| Quy trình | [quy-trinh/](../quy-trinh/README.md) |
| Bộ prompt chuẩn | [cau-lenh/](../cau-lenh/README.md) |
| Mẫu dữ liệu ẩn danh | [tests/fixtures/](../tests/fixtures/), [mau/](../mau/) |
| Bảng theo dõi tiến bộ | [quy-tac/tien-bo.md](../quy-tac/tien-bo.md), sheet `CanThiep` |
| Mẫu phân tích bài kiểm tra | [quy-tac/phan-tich.md](../quy-tac/phan-tich.md) |
| Mẫu phân nhóm | [quy-tac/chia-nhom.md](../quy-tac/chia-nhom.md) |
| Bộ bài tập cá thể hóa | [cau-lenh/07-soan-hoc-lieu-phan-hoa.md](../cau-lenh/07-soan-hoc-lieu-phan-hoa.md) |
| Mẫu báo cáo tiến bộ | [quy-trinh/6-danh-gia-lai.md](../quy-trinh/6-danh-gia-lai.md) |
| Mẫu nhật ký thời gian | [quy-tac/thoi-gian.md](../quy-tac/thoi-gian.md) |
| Bộ nguyên tắc an toàn | [quy-tac/an-toan.md](../quy-tac/an-toan.md) |
| Báo cáo kết quả thực nghiệm | [cau-lenh/12-so-sanh-viet-ket-qua.md](../cau-lenh/12-so-sanh-viet-ket-qua.md) |
| Hướng dẫn cho giáo viên khác | [README](../README.md), [cau-lenh/00-thiet-lap.md](../cau-lenh/00-thiet-lap.md) |

## Nhân rộng

Phần cốt lõi không phụ thuộc môn. Tổ chuyên môn chỉ đổi cấu hình trong `ThongTin` của Sổ theo dõi: `mon`, `luat_cham`, `ten_nhom`, `nguong_diem`, `nguong_yeu`, `so_cau_toi_thieu`, `so_diem_yeu_toi_da`. Kiến thức, tiêu chí đánh giá, dạng nhiệm vụ và loại dữ liệu đầu vào nằm ở bảng câu hỏi và học liệu, không nằm trong quy trình.

Định dạng đầu vào mới (Azota, Google Forms, chấm tay) dùng bảng tổng quát ở [DAC-TA.md](DAC-TA.md) mục 5.
