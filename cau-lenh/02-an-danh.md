# Ẩn danh

## Dùng khi nào

Có file kết quả chứa họ tên, ngày sinh, số báo danh, hoặc thông tin nhạy cảm.

## Đính kèm

Không đính kèm file có tên. Chỉ đính kèm Bảng mã hóa khi chạy agent trên máy giáo viên.

## Câu lệnh — AI trò chuyện

```
Tôi có file kết quả có họ tên. Hướng dẫn tôi ẩn danh theo quy-tac/an-toan.md,
từng bước, để tôi làm trên máy mình. Đừng yêu cầu tôi gửi file có tên.
```

## Câu lệnh — agent trên máy giáo viên

```
Chạy teacher-loop -d [thư mục dữ liệu] an-danh [đường dẫn file gốc]
--bang-ma-hoa [đường dẫn bang-ma-hoa.xlsx] --ra [đường dẫn file đã ẩn danh].
Rồi nhập bản đã ẩn danh vào sổ.
```

## Kết quả mong đợi

- Bản đã ẩn danh ghi ra `an-danh/`, giữ nguyên bố cục cột: cột họ tên chỉ còn mã `HS0001`…, cột ngày sinh và số báo danh để trống, ở cả hai sheet của file OLM.
- File gốc có tên thật được chép vào `goc/`, chỉ nằm trên máy giáo viên.
- Bảng mã hóa được cập nhật, chỉ nằm trên máy giáo viên.
- Danh sách mã mới cấp, để giáo viên đối chiếu.
