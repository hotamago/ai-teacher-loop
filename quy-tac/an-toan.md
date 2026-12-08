# An toàn dữ liệu

Danh tính học sinh được mã hóa ngay khi nhận, trước mọi phân tích; không xuất hiện trong chat, báo cáo hay Sổ theo dõi. AI chỉ làm việc với mã `HS0001`; Bảng mã hóa chỉ giáo viên giữ.

## Năm nguyên tắc

1. **Danh tính được mã hóa ngay khi nhận, trước mọi phân tích.** File có họ tên, ngày sinh, số báo danh thì ẩn danh ngay thành mã `HS0001`. Không in họ tên, ngày sinh, số báo danh ra chat, báo cáo hay Sổ theo dõi. Ẩn danh trước khi gửi là cách an toàn hơn, không bắt buộc.
2. **Mã hóa danh tính.** Mỗi em một mã `HS` + 4 chữ số, cấp tăng dần, không dùng lại. Họ tên chỉ có trong Bảng mã hóa.
3. **AI không tự quyết định xếp loại hay xử lý học sinh.** AI đề xuất; giáo viên quyết định.
4. **Giáo viên chịu trách nhiệm kiểm chứng mọi nội dung AI tạo.** Không dùng nguyên văn nội dung chưa kiểm.
5. **Công khai việc dùng AI khi AI tham gia đáng kể.** Nói với học sinh, phụ huynh, tổ chuyên môn khi AI góp phần tạo học liệu, nhận xét, báo cáo.

## Thông tin không được xuất hiện trong phân tích, chat, báo cáo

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

## File có tên: ẩn danh ngay, không dừng

### AI trò chuyện trên web

Nhận file còn họ tên, ngày sinh, số báo danh. Không dừng, không bảo giáo viên chạy lệnh hay làm tay trong Excel.

1. **Ẩn danh trong môi trường chạy mã.** Có bundle thì chạy `an_danh` của bundle. Không có thì tự viết mã theo quy tắc dưới đây.
2. **Quy tắc ẩn danh:** cả hai sheet của file OLM; cột `Họ tên` thay bằng mã `HS` + 4 chữ số; xóa nội dung `Số báo danh`, `Ngày sinh`, `Ghi chú`; giữ nguyên cột và tiêu đề. Cùng một em cùng một mã ở cả hai sheet.
3. **Mã ổn định.** Giáo viên gửi kèm Bảng mã hóa thì giữ mã cũ: ghép theo số báo danh và lớp, không có thì theo họ tên đã chuẩn hóa cộng lớp. Em mới nhận mã tiếp theo sau mã lớn nhất.
4. **Chỉ phân tích bản đã ẩn danh.** Không in họ tên, ngày sinh, số báo danh ra chat hay báo cáo.
5. **Trả Bảng mã hóa** cho giáo viên giữ, kèm số học sinh và số mã mới cấp.
6. **Báo một dòng:** "File có tên học sinh; em đã đổi sang mã, tên không xuất hiện trong trả lời."
7. **Lần đầu, nhắc một lần** nên tắt chia sẻ dữ liệu để huấn luyện: ChatGPT vào Cài đặt > Kiểm soát dữ liệu > tắt "Cải thiện mô hình cho mọi người"; Gemini tắt "Hoạt động trong ứng dụng Gemini".

### Agent chạy trên máy giáo viên

Dùng công cụ `an_danh`: đọc file có tên thật, cập nhật Bảng mã hóa, chép file gốc vào `goc/`, ghi bản đã ẩn danh ra `an-danh/`. Không tự mở Bảng mã hóa hay file gốc. Làm tiếp với file trong `an-danh/`.

## Kiểm bản đã ẩn danh

Làm bằng mã, trước khi phân tích:

1. Cột `Họ tên` chỉ còn mã `HS` + 4 chữ số; không trùng, không ô trống.
2. `Số báo danh`, `Ngày sinh`, `Ghi chú` trống ở cả hai sheet.
3. Không còn chuỗi có `@` (email), chuỗi 10–12 số (điện thoại, CCCD), ngày dạng `dd/mm/yyyy`.
4. Cùng một em cùng một mã ở cả hai sheet; số dòng khớp số mã đã cấp.
5. Không còn họ tên trong tiêu đề, tên sheet, ghi chú.

## Phụ lục: ẩn danh trước khi gửi (cách an toàn hơn, không bắt buộc)

Giáo viên muốn an toàn hơn thì ẩn danh trước khi gửi, bằng công cụ trên máy mình hoặc làm tay trong Excel. Đây không phải điều kiện: AI vẫn tự ẩn danh được file còn tên.

- **Công cụ:** `uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop an-danh <file>`, hoặc `python teacher_loop_bundle.py an-danh <file>`. Công cụ làm cả hai sheet, cập nhật Bảng mã hóa, giữ mã ổn định qua các bài.
- **Làm tay bằng Excel:** từng bước ở skill `an-toan-du-lieu`, mục "Phụ lục: làm tay bằng Excel".

## Gắn tên lại để in

- **AI trò chuyện trên web:** giáo viên gửi kèm Bảng mã hóa và nhờ in bảng có tên thì AI làm được bằng mã: thay mã bằng họ tên trong file báo cáo, xuất file để giáo viên tải về. Không dán tên vào chat. Nhắc giáo viên: file có tên chỉ để in, không gửi lại cho AI.
- **Agent trên máy giáo viên:** dùng công cụ `gan_ten`; bản có tên ghi ra `ban-in/`. Bản có tên để in không đưa lại cho AI.

## Kiểm trước khi trả

- Không họ tên, số báo danh, ngày sinh trong câu trả lời.
- Không chép nguyên văn ghi chú có tên.
- Đã trả Bảng mã hóa cho giáo viên khi có ẩn danh.
- Nhắc giáo viên công khai việc dùng AI nếu AI tham gia đáng kể.
