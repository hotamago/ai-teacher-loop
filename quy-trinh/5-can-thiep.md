# Bước 5 — Can thiệp

Từ nhận định đã kiểm chứng, thiết kế việc dạy lại và bài tập phù hợp từng nhóm, từng em.

## Mục đích

Mỗi nhóm nhận đúng việc cần làm, ở đúng mức. Không giao chung một bài cho cả lớp khi lớp đang ở nhiều mức.

## Đầu vào

Nhóm cuối cùng đã chốt ở bước 4 (`nhom_gv` nếu có, không thì `nhom_de_xuat`), điểm yếu từng em, chương trình và thời lượng thực tế.

## Việc AI làm

1. Đề xuất biện pháp theo nhóm: dạy lại, bài tập, phiếu học tập, video, hoạt động nhóm.
2. Soạn học liệu phân hóa theo skill `thiet-ke-bai-day`: bài từng bước cho nhóm yếu, bài phát hiện lỗi cho nhóm trung bình, bài vận dụng cho nhóm khá, nhiệm vụ mở cho nhóm tốt.
3. Ghi mỗi biện pháp một dòng `CanThiep`.

## Việc giáo viên làm

- Duyệt, sửa hoặc bỏ từng học liệu. AI soạn, giáo viên chịu trách nhiệm nội dung.
- Quyết định thời lượng, thời điểm, cách tổ chức.
- Quyết định em nào học riêng, em nào theo nhóm.
- Ghi `nguoi_thuc_hien`.

## Đầu ra và sheet

`CanThiep` (`ngay`, `ma_bai_can_cu`, `doi_tuong`, `noi_dung`, `hoc_lieu`, `nguoi_thuc_hien`, `ket_qua_sau`, `ghi_chu`), `NhatKy`. Học liệu lưu ở `bao-cao/` hoặc thư mục giáo viên chọn.

`doi_tuong` là mã học sinh, tên nhóm, hoặc `lop:12B3`.

## Skill liên quan

`phan-nhom-can-thiep`, `thiet-ke-bai-day`.

## Lỗi hay gặp

- **Giao cùng một bài cho cả lớp.** Phân hóa là điểm chính của quy trình.
- **Gắn nhóm cố định.** Sau mỗi giai đoạn, học sinh có thể chuyển nhóm.
- **Soạn học liệu trước khi chốt nhóm.** Chốt nhóm ở bước 4 trước.
- **Quên ghi `CanThiep`.** Không có dòng này thì bước 6–7 không biết đã làm gì.
- **Đưa học liệu chưa duyệt cho học sinh.** Giáo viên duyệt trước.
