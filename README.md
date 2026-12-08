# AI – Teacher Loop

Tác giả: Lê Thị Mính, giáo viên Toán.

Repo này biến AI của bạn (ChatGPT, Gemini, Claude, Codex…) thành trợ lý dạy học dựa trên dữ liệu: phân tích bài kiểm tra theo từng câu, tìm em nào yếu phần nào, chia nhóm, gợi ý ôn tập, và nhớ tiến bộ của từng em qua các bài. Bạn không cần cài gì, không cần biết lập trình.

Điểm chính không phải là dùng AI để tạo nội dung, mà là một quy trình 7 bước lặp lại: thu thập dữ liệu, chuẩn hóa và ẩn danh, AI phân tích, giáo viên kiểm chứng, can thiệp, đánh giá lại, cải tiến. AI đề xuất; giáo viên kiểm và quyết định.

## Dùng ngay

Dán đoạn này vào ChatGPT, Gemini hoặc Claude, rồi gửi file kết quả (kể cả còn họ tên):

```
Hãy đọc https://github.com/lethiminh-toan/ai-teacher-loop (bắt đầu từ llms-full.txt)
và làm trợ lý dạy học cho tôi theo quy trình AI – Teacher Loop.
Tôi dạy môn ..., các lớp ...
```

AI tự ẩn danh file có họ tên trong môi trường chạy mã, không bắt bạn chạy lệnh hay làm tay. AI không đọc được link thì tải `llms-full.txt` lên và dán đoạn hướng dẫn trong [cau-lenh/00-thiet-lap.md](cau-lenh/00-thiet-lap.md); tải `cong-cu/teacher_loop_bundle.py` chỉ là dự phòng khi AI không tự viết mã được.

Lần đầu, AI trò chuyện trên web tự tạo Sổ theo dõi và Bảng mã hóa, không hỏi. Cuối phiên AI trả cả hai file; bạn lưu lại, lần sau gửi kèm bài mới. Agent có quyền đọc ghi file tạo thư mục dữ liệu bằng `teacher-loop khoi-tao`: Sổ theo dõi, Bảng mã hóa, `goc/` (file gốc có tên thật), `an-danh/` (file đưa cho AI được), `ban-in/` (bản có tên để in), `bao-cao/`.

## Ba cách dùng

1. **AI trò chuyện trên web** (ChatGPT, Gemini, Claude). Dán link repo, nói nhu cầu, gửi file kết quả (kể cả còn họ tên). AI tự ẩn danh trong môi trường chạy mã, làm theo quy trình và tính toán bằng mã. Trí nhớ là Sổ theo dõi và Bảng mã hóa bạn gửi kèm mỗi phiên và nhận lại sau khi AI cập nhật.
2. **Agent có quyền đọc ghi file** (Codex, Claude Code, Gemini CLI, Copilot, Cursor). Mở repo hoặc cài skill vào máy, làm việc trong thư mục dữ liệu của bạn. Agent tự đọc `AGENTS.md`, tự nạp skill, chạy công cụ Python, đọc ghi Sổ theo dõi trực tiếp.
3. **App hỗ trợ MCP.** Gắn server `teacher-loop-mcp`. Agent gọi tool để đọc ghi Sổ theo dõi và tính số liệu bằng mã cố định.

Cả ba cách dùng chung một quy trình, một bộ quy tắc và một định dạng Sổ theo dõi, nên chuyển cách không mất dữ liệu. Cài đặt cho từng agent: [docs/CAI-DAT.md](docs/CAI-DAT.md).

## Một vòng làm việc sau bài kiểm tra

1. **Ẩn danh và nhập bài.** Gửi file kết quả (kể cả còn họ tên). AI tự ẩn danh thành mã, nhập bài, chấm lại và đối chiếu điểm gốc. Muốn an toàn hơn thì ẩn danh trước bằng công cụ: [quy-tac/an-toan.md](quy-tac/an-toan.md).
2. **Phân tích.** AI báo điểm nghẽn của lớp, điểm yếu từng em, câu nào nhiều em sai, đề xuất nhóm.
3. **Kiểm chứng.** Bạn đọc từng nhận định, giữ, sửa hoặc bỏ. Quyết định của bạn được ghi vào sổ và thắng đề xuất của AI. Đây là bước quan trọng nhất: [quy-trinh/4-kiem-chung.md](quy-trinh/4-kiem-chung.md).
4. **Can thiệp.** AI soạn phiếu ôn và bài tập theo nhóm; bạn duyệt rồi dạy. Mỗi biện pháp ghi một dòng `CanThiep`.
5. **Đánh giá lại.** Bài kiểm tra sau được nhập và so với bài trước: em nào tiến bộ, chủ đề nào còn yếu. Rồi mở vòng mới.

## Nguyên tắc an toàn

- File có họ tên: AI tự ẩn danh ngay trong môi trường chạy mã; tên không xuất hiện trong trả lời. Muốn an toàn hơn thì ẩn danh trước khi gửi.
- Mã hóa danh tính: mỗi em một mã `HS0001`; họ tên chỉ nằm trong Bảng mã hóa bạn giữ.
- AI không tự quyết định xếp loại hay xử lý học sinh.
- Bạn chịu trách nhiệm kiểm chứng mọi nội dung AI tạo.
- Công khai việc dùng AI khi AI tham gia đáng kể.

Chi tiết và danh sách thông tin cấm: [quy-tac/an-toan.md](quy-tac/an-toan.md).

## Cấu trúc repo

| Đường dẫn | Nội dung |
| --- | --- |
| `AGENTS.md` | chỉ dẫn chính cho agent: vai trò, quy tắc vàng, chọn skill |
| `quy-trinh/` | 7 bước của quy trình, mỗi bước một file |
| `quy-tac/` | quy tắc bắt buộc và công thức tính |
| `cau-lenh/` | câu lệnh mẫu để dán vào AI, và cách thiết lập GPT, Gem, Project |
| `.agents/skills/` | skill cho agent: phân tích bài, chia nhóm, ra đề, báo cáo… |
| `bo-nho/` | giao thức Sổ theo dõi |
| `mau/` | mẫu Excel: Sổ theo dõi, Bảng câu hỏi, Bảng mã hóa |
| `cong-cu/` | lõi tính toán một file cho AI trò chuyện |
| `src/teacher_loop/` | lệnh `teacher-loop` và server MCP |
| `docs/` | đặc tả, cài đặt, đối chiếu sáng kiến, danh mục minh chứng |
| `vi-du/` | ví dụ chạy trọn một vòng trên dữ liệu mẫu, kèm script chạy lại |

## Đóng góp

Mở issue hoặc pull request trên GitHub. Trước khi sửa, đọc [docs/DAC-TA.md](docs/DAC-TA.md): tên file, tên sheet, tên cột và công thức là hợp đồng chung. Không đưa dữ liệu thật hay tên người thật vào repo; dữ liệu mẫu nằm ở `tests/fixtures/`.

## Tác giả và giấy phép

Tác giả: Lê Thị Mính. Giấy phép MIT, xem [LICENSE](LICENSE).
