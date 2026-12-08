# Bắt đầu phiên

## Dùng khi nào

Mở phiên mới, hoặc quay lại sau nhiều ngày.

## Đính kèm

- `so-theo-doi.xlsx` nếu đã có.
- `llms-full.txt` nếu AI chưa có kiến thức repo.

## Câu lệnh

```
Đọc repo AI – Teacher Loop và làm theo. Đây là Sổ theo dõi của tôi: [đính kèm so-theo-doi.xlsx].
Tóm tắt ngắn: tôi dạy lớp nào, đã có những bài nào, việc gì còn dở.
Rồi hỏi tôi hôm nay cần làm gì.
```

Chưa có sổ:

```
Đọc repo AI – Teacher Loop và làm theo. Tôi chưa có Sổ theo dõi.
Tạo sổ mới cho tôi: môn [môn], lớp [lớp], năm học [năm học].
Rồi hỏi tôi hôm nay cần làm gì.
```

## Kết quả mong đợi

AI tóm tắt sổ trong vài dòng, hỏi việc cần làm. AI không tự phân tích hay tự sửa sổ khi chưa được nhờ.

Chưa có sổ và bạn dùng AI trò chuyện trên web: AI hướng dẫn bạn tải mẫu `mau/so-theo-doi.xlsx`, điền sheet `ThongTin`, rồi tải lên. Agent có quyền đọc ghi file thì tự tạo bằng `teacher-loop khoi-tao <thư mục>`.
