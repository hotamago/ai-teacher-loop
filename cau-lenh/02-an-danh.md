# Ẩn danh

## Dùng khi nào

Có file kết quả chứa họ tên, ngày sinh, số báo danh. AI tự ẩn danh, bạn không phải làm gì.

## Câu lệnh — AI trò chuyện

```
Đây là file kết quả có họ tên. Em tự ẩn danh trong môi trường chạy mã rồi phân tích;
trả tôi Bảng mã hóa để giữ. Đừng bắt tôi chạy lệnh hay làm tay trong Excel.
```

Lần sau, gửi kèm Bảng mã hóa để giữ mã cũ:

```
Đây là file kết quả có họ tên và Bảng mã hóa của lần trước.
Giữ mã cũ, em mới nhận mã tiếp theo. Rồi phân tích như thường.
```

## Câu lệnh — agent trên máy giáo viên

```
Chạy teacher-loop -d [thư mục dữ liệu] an-danh [đường dẫn file gốc]
--bang-ma-hoa [đường dẫn bang-ma-hoa.xlsx] --ra [đường dẫn file đã ẩn danh].
Rồi nhập bản đã ẩn danh vào sổ.
```

## Kết quả mong đợi

- AI web báo một dòng: "File có tên học sinh; em đã đổi sang mã, tên không xuất hiện trong trả lời." Rồi phân tích trên bản đã ẩn danh và trả Bảng mã hóa.
- Agent: bản đã ẩn danh ghi ra `an-danh/`, giữ nguyên bố cục cột: cột họ tên chỉ còn mã `HS0001`…, cột ngày sinh, số báo danh và ghi chú để trống, ở cả hai sheet của file OLM. File gốc có tên thật được chép vào `goc/`, chỉ nằm trên máy giáo viên.
- Lần sau gửi kèm Bảng mã hóa: giữ mã cũ, em mới nhận mã tiếp theo.
