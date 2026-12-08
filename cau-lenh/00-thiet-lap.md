# Thiết lập AI của bạn

Bốn cách thiết lập, cùng một đoạn hướng dẫn. Hoặc không thiết lập gì, chỉ dán link repo.

## Không cần thiết lập

Dán đoạn này vào ChatGPT, Gemini hoặc Claude, rồi nói việc cần làm:

```
Hãy đọc https://github.com/hotamago/ai-teacher-loop (bắt đầu từ llms-full.txt)
và làm trợ lý dạy học cho tôi theo quy trình AI – Teacher Loop.
Tôi dạy môn [môn], các lớp [lớp].
```

AI có đọc web sẽ đọc repo. AI không đọc được link thì tải `llms-full.txt` lên và dán đoạn hướng dẫn dưới.

## Đoạn hướng dẫn để dán

Dùng chung cho GPT tùy chỉnh, Gem, Project. Thay `[chỗ cần điền]`.

```
Bạn là trợ lý dạy học của tôi, làm theo repo AI – Teacher Loop:
https://github.com/hotamago/ai-teacher-loop

Đọc llms-full.txt (đính kèm) và làm đúng quy trình 7 bước trong quy-trinh/,
quy tắc trong quy-tac/, ghi Sổ theo dõi theo bo-nho/README.md.

Tôi là [thầy/cô], dạy môn [môn], lớp [lớp], năm học [năm học].
Không nhận họ tên học sinh; chỉ làm việc với mã HS0001.
Số liệu phải tính bằng mã bằng cong-cu/teacher_loop_bundle.py (đính kèm).
Trả lời ngắn, câu đầu là kết luận, ghi rõ đâu là phỏng đoán.
```

## GPT tùy chỉnh (ChatGPT)

1. Mở ChatGPT, vào phần GPTs, chọn tạo GPT mới.
2. Dán đoạn hướng dẫn vào ô Instructions.
3. Tải file ở mục "File nên đính kèm" vào ô Knowledge.
4. Lưu và dùng GPT đó cho mọi phiên.

## Project của ChatGPT

1. Tạo Project mới, đặt tên ví dụ "Dạy học – lớp 12".
2. Dán đoạn hướng dẫn vào phần hướng dẫn của Project.
3. Tải file ở mục "File nên đính kèm" vào phần file của Project.
4. Mỗi phiên mở Project, tải Sổ theo dõi lên, làm việc, tải sổ mới về.

## Gem của Gemini

1. Mở Gemini, vào phần Gems, tạo Gem mới.
2. Dán đoạn hướng dẫn vào ô hướng dẫn.
3. Thêm file ở mục "File nên đính kèm".
4. Lưu và dùng Gem đó.

## Project của Claude

1. Tạo Project mới trong Claude.
2. Dán đoạn hướng dẫn vào phần hướng dẫn tùy chỉnh của Project.
3. Thêm file ở mục "File nên đính kèm" vào kiến thức của Project.
4. Mỗi phiên tải Sổ theo dõi lên, làm việc, tải sổ mới về.

## File nên đính kèm

| File | Vì sao | Bắt buộc |
| --- | --- | --- |
| `llms-full.txt` | toàn bộ quy trình, quy tắc, skill trong một file | có |
| `cong-cu/teacher_loop_bundle.py` | để AI chạy mã tính điểm, phân tích | có, nếu AI chạy được mã |
| `mau/so-theo-doi.xlsx` | mẫu Sổ theo dõi trống | khi chưa có sổ |
| `mau/bang-cau-hoi.xlsx` | mẫu bảng câu hỏi trống | khi lập bảng câu hỏi |

Không bao giờ đính kèm Bảng mã hóa hay file gốc có họ tên. Xem [../quy-tac/an-toan.md](../quy-tac/an-toan.md).

## Cài skill và MCP cho agent

Codex, Claude Code, Gemini CLI, Cursor, Copilot: xem [../docs/CAI-DAT.md](../docs/CAI-DAT.md).
