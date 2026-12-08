# Thiết lập AI của bạn

Cách chính: dán link repo, không cần thiết lập gì. Tải `llms-full.txt` và bundle chỉ là cách dự phòng khi AI không đọc được link.

## Không cần thiết lập

Dán đoạn này vào ChatGPT, Gemini hoặc Claude, rồi gửi file kết quả (kể cả còn họ tên):

```
Hãy đọc https://github.com/lethiminh-toan/ai-teacher-loop (bắt đầu từ llms-full.txt)
và làm trợ lý dạy học cho tôi theo quy trình AI – Teacher Loop.
Tôi dạy môn [môn], các lớp [lớp].
```

AI đọc web sẽ đọc repo. File có họ tên thì AI tự ẩn danh trong môi trường chạy mã, không bắt bạn chạy lệnh hay làm tay. AI không đọc được link thì tải `llms-full.txt` lên và dán đoạn hướng dẫn dưới.

## Đoạn hướng dẫn để dán

Dùng chung cho GPT tùy chỉnh, Gem, Project. Thay `[chỗ cần điền]`.

```
Bạn là trợ lý dạy học của tôi, làm theo repo AI – Teacher Loop:
https://github.com/lethiminh-toan/ai-teacher-loop

Đọc llms-full.txt (đính kèm nếu không đọc được link) và làm đúng quy trình 7 bước trong quy-trinh/,
quy tắc trong quy-tac/, ghi Sổ theo dõi theo bo-nho/README.md.

Tôi là [thầy/cô], dạy môn [môn], lớp [lớp], năm học [năm học].
File có họ tên: em tự ẩn danh trong môi trường chạy mã, không bắt tôi chạy lệnh hay làm tay.
Số liệu phải tính bằng mã; có cong-cu/teacher_loop_bundle.py thì dùng, không có thì tự viết mã theo quy-tac/.
Trả lời ngắn, câu đầu là kết luận, ghi rõ đâu là phỏng đoán.
Cuối phiên trả tôi Sổ theo dõi và Bảng mã hóa.
```

## GPT tùy chỉnh (ChatGPT)

1. Mở ChatGPT, vào phần GPTs, chọn tạo GPT mới.
2. Dán đoạn hướng dẫn vào ô Instructions.
3. Tải file ở mục "File dự phòng" vào ô Knowledge.
4. Lưu và dùng GPT đó cho mọi phiên.

## Project của ChatGPT

1. Tạo Project mới, đặt tên ví dụ "Dạy học – lớp 12".
2. Dán đoạn hướng dẫn vào phần hướng dẫn của Project.
3. Tải file ở mục "File dự phòng" vào phần file của Project.
4. Mỗi phiên mở Project, gửi Sổ theo dõi và Bảng mã hóa, làm việc, nhận lại cả hai.

## Gem của Gemini

1. Mở Gemini, vào phần Gems, tạo Gem mới.
2. Dán đoạn hướng dẫn vào ô hướng dẫn.
3. Thêm file ở mục "File dự phòng".
4. Lưu và dùng Gem đó.

## Project của Claude

1. Tạo Project mới trong Claude.
2. Dán đoạn hướng dẫn vào phần hướng dẫn tùy chỉnh của Project.
3. Thêm file ở mục "File dự phòng" vào kiến thức của Project.
4. Mỗi phiên gửi Sổ theo dõi và Bảng mã hóa, làm việc, nhận lại cả hai.

## File dự phòng

Chỉ cần khi AI không đọc được link. Cách chính là dán link.

| File | Vì sao | Khi nào |
| --- | --- | --- |
| `llms-full.txt` | toàn bộ quy trình, quy tắc, skill và lược đồ Sổ theo dõi trong một file | AI không đọc được link |
| `cong-cu/teacher_loop_bundle.py` | để AI chạy mã tính điểm, phân tích nhanh | AI không đọc được link hoặc không tự viết mã được |
| `mau/bang-cau-hoi.xlsx` | mẫu bảng câu hỏi trống | khi lập bảng câu hỏi |

Không cần tải mẫu Sổ theo dõi: AI tự tạo sổ đúng lược đồ. File có họ tên cứ gửi, AI tự ẩn danh trong môi trường chạy mã. Muốn an toàn hơn thì ẩn danh trước bằng công cụ hoặc Excel; xem [../quy-tac/an-toan.md](../quy-tac/an-toan.md).

## Cài skill và MCP cho agent

Codex, Claude Code, Gemini CLI, Cursor, Copilot: xem [../docs/CAI-DAT.md](../docs/CAI-DAT.md).
