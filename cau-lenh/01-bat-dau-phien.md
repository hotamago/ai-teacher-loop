# Bắt đầu phiên

## Dùng khi nào

Mở phiên mới, hoặc quay lại sau nhiều ngày.

## Đính kèm

- `so-theo-doi.xlsx` và `bang-ma-hoa.xlsx` nếu đã có.
- `llms-full.txt` nếu AI không đọc được link.

## Câu lệnh

```
Đọc repo AI – Teacher Loop và làm theo. Đây là Sổ theo dõi của tôi: [đính kèm so-theo-doi.xlsx].
Tóm tắt ngắn: tôi dạy lớp nào, đã có những bài nào, việc gì còn dở.
Rồi hỏi tôi hôm nay cần làm gì.
```

Chưa có sổ:

```
Đọc repo AI – Teacher Loop và làm theo. Tôi chưa có Sổ theo dõi.
Tự tạo sổ mới cho tôi: môn [môn], lớp [lớp], năm học [năm học].
Rồi hỏi tôi hôm nay cần làm gì.
```

## Kết quả mong đợi

AI tóm tắt sổ trong vài dòng, hỏi việc cần làm. AI không tự phân tích hay tự sửa sổ khi chưa được nhờ.

Chưa có sổ: AI tự tạo đúng lược đồ, không hỏi. Cuối phiên AI trả Sổ theo dõi và Bảng mã hóa; bạn lưu lại, lần sau gửi kèm. Agent có quyền đọc ghi file thì tự tạo bằng `teacher-loop khoi-tao <thư mục>`.
