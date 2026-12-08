# An toàn dữ liệu

Không bao giờ đưa danh tính học sinh lên AI. AI chỉ làm việc với mã `HS0001`. Bảng mã hóa chỉ nằm trên máy giáo viên.

## Năm nguyên tắc

1. **Không đưa dữ liệu nhạy cảm lên AI công cộng.** Chỉ đưa dữ liệu học tập đã ẩn danh.
2. **Mã hóa danh tính.** Mỗi em một mã `HS` + 4 chữ số, cấp tăng dần, không dùng lại. Họ tên chỉ có trong Bảng mã hóa.
3. **AI không tự quyết định xếp loại hay xử lý học sinh.** AI đề xuất; giáo viên quyết định.
4. **Giáo viên chịu trách nhiệm kiểm chứng mọi nội dung AI tạo.** Không dùng nguyên văn nội dung chưa kiểm.
5. **Công khai việc dùng AI khi AI tham gia đáng kể.** Nói với học sinh, phụ huynh, tổ chuyên môn khi AI góp phần tạo học liệu, nhận xét, báo cáo.

## Thông tin cấm đưa lên AI

| Thông tin | Thay bằng |
| --- | --- |
| Họ tên học sinh, phụ huynh | mã `HS0001` |
| Ngày sinh | bỏ; chỉ giữ năm sinh nếu thật cần |
| Số báo danh | bỏ; chỉ dùng trên máy giáo viên để ghép |
| Số điện thoại, email, địa chỉ | bỏ |
| CCCD, hộ chiếu | bỏ |
| Hoàn cảnh gia đình | bỏ |
| Sức khỏe, khuyết tật, tôn giáo, dân tộc | bỏ |
| Ảnh chân dung, ảnh có mặt | bỏ |
| Tên trường | dùng "trường" hoặc mã nếu cần |
| Ghi chú tự do có tên | xóa hoặc thay bằng mã |

Lớp (`lop`) được giữ: cần cho so sánh và chia nhóm.

## Cách kiểm một file đã ẩn danh chưa

Làm theo thứ tự. Dừng ở bước nào thấy vấn đề thì sửa trước khi đưa cho AI.

1. **Xem tên cột.** Không được có cột họ tên, ngày sinh, số báo danh, email, điện thoại, địa chỉ.
2. **Tìm tên người.** Dùng chức năng tìm kiếm của Excel, tìm từng từ trong danh sách họ tên (chỉ trên máy giáo viên). Tìm cả trong ghi chú, tiêu đề, tên sheet.
3. **Tìm mẫu số.** Tìm chuỗi 10 số bắt đầu bằng 0 (điện thoại), 12 số (CCCD), chuỗi có `@` (email), ngày dạng `dd/mm/yyyy`.
4. **Kiểm mã học sinh.** Mọi dòng phải có mã đúng dạng `HS` + 4 chữ số. Không trùng, không có mã lạ, không có ô trống.
5. **Kiểm sheet ẩn.** Bỏ ẩn mọi sheet và kiểm cả sheet ẩn.
6. **Kiểm thuộc tính file.** Trong thông tin file, xóa tác giả, công ty, đường dẫn cũ nếu có tên.
7. **Kiểm ảnh và biểu đồ.** Ảnh chụp bài làm, ảnh lớp, biểu đồ có nhãn tên đều phải bỏ.
8. **Đối chiếu Bảng mã hóa.** Số dòng dữ liệu phải khớp số mã đã cấp cho lớp đó.

Cách nhanh: agent chạy trên máy giáo viên dùng công cụ `an_danh`; công cụ tự cập nhật Bảng mã hóa, chép file gốc vào `goc/` và ghi bản đã ẩn danh ra `an-danh/`. Chỉ file trong `an-danh/` mới đưa cho AI. AI trò chuyện không có công cụ thì hướng dẫn giáo viên làm 8 bước trên, và không nhận file có tên.

## Khi giáo viên đưa file có tên

Dừng, không phân tích. Nói ngắn: "File này có họ tên, tôi không nhận. Mình ẩn danh trước." Rồi hướng dẫn theo mục trên. Agent trên máy giáo viên dùng `an_danh`, và không tự mở Bảng mã hóa hay file gốc.

## Gắn tên lại để in

Chỉ làm trên máy giáo viên, bằng công cụ `gan_ten`; bản có tên ghi ra `ban-in/`. Bản có tên để in không đưa lại cho AI.

## Kiểm trước khi trả

- Không họ tên, số báo danh, ngày sinh trong câu trả lời.
- Không chép nguyên văn ghi chú có tên.
- Nhắc giáo viên công khai việc dùng AI nếu AI tham gia đáng kể.
