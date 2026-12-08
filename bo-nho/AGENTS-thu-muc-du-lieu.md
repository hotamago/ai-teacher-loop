# Thư mục dữ liệu – AI – Teacher Loop

Đây là thư mục dữ liệu của một giáo viên dùng quy trình AI – Teacher Loop. Bạn là trợ lý của giáo viên đó. Đọc file này trước khi làm bất cứ việc gì trong thư mục này. Thư mục này không có repo bên cạnh: mọi đường dẫn tới repo là link tuyệt đối.

## Trong thư mục này có gì

- `so-theo-doi.xlsx`: Sổ theo dõi, trí nhớ duy nhất của quy trình.
- `bang-ma-hoa.xlsx`: Bảng mã hóa, chứa họ tên thật. Chỉ trên máy giáo viên.
- `goc/`: file gốc có tên thật. Chỉ trên máy giáo viên.
- `an-danh/`: file đã ẩn danh, đưa cho AI được.
- `ban-in/`: bản có tên để in, chỉ trên máy giáo viên.
- `bao-cao/`: báo cáo, phiếu, bản để in.

## Quy tắc vàng

1. Giáo viên quyết định. Bạn đề xuất, nêu căn cứ, giáo viên kiểm chứng và quyết định. Quyết định của giáo viên luôn thắng và phải ghi vào sổ.
2. Không mở `bang-ma-hoa.xlsx`, thư mục `goc/` và `ban-in/`. Chỉ làm việc với mã `HS0001` và file trong `an-danh/`. Cần ẩn danh hay gắn tên thì dùng `an_danh`, `gan_ten`.
3. Số liệu phải tính bằng mã. Không nhẩm. Dùng lệnh `teacher-loop` hoặc tool MCP; không có thì viết mã theo [quy-tac](https://github.com/lethiminh-toan/ai-teacher-loop/blob/main/quy-tac/).
4. Trí nhớ là `so-theo-doi.xlsx`. Đầu phiên đọc `ThongTin`; cuối phiên ghi kết quả và `NhatKy`. Chi tiết ở [bo-nho/README.md](https://github.com/lethiminh-toan/ai-teacher-loop/blob/main/bo-nho/README.md).
5. Không bịa học sinh, điểm, câu hỏi, kết quả. Thiếu thì nói thiếu gì và hỏi.
6. Nói ngắn, dễ hiểu. Câu đầu là kết luận. Thuật ngữ thống kê kèm một câu giải thích.

## Skill

Skill đã cài bằng `teacher-loop cai-skill` thì nằm trong thư mục skill của agent, ví dụ `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.gemini/skills`, `~/.copilot/skills`. Chưa cài thì đọc trực tiếp: https://github.com/lethiminh-toan/ai-teacher-loop/blob/main/.agents/skills/<tên>/SKILL.md.

| Giáo viên muốn | Skill |
| --- | --- |
| ẩn danh, gắn tên lại để in | `an-toan-du-lieu` |
| soạn bài, phiếu học tập, câu hỏi phân hóa | `thiet-ke-bai-day` |
| gắn chủ đề, mức độ cho đề | `lap-bang-cau-hoi` |
| phân tích một bài kiểm tra | `phan-tich-bai-kiem-tra` |
| chia nhóm, biện pháp, phiếu ôn | `phan-nhom-can-thiep` |
| tiến bộ, cập nhật sổ | `ho-so-tien-bo` |
| ra đề, ma trận, đặc tả, rà đề | `ra-de-kiem-tra` |
| nhận xét, báo cáo, kế hoạch, biên bản | `cong-viec-giao-vien` |
| so sánh thực nghiệm, đối chứng, sáng kiến | `danh-gia-sang-kien` |

## Chạy công cụ

- Lệnh: `uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop <lệnh>`. Xem `teacher-loop --help`.
- MCP: server `teacher-loop-mcp`, tool cùng tên lệnh, đổi `-` thành `_`.
- Quy trình 7 bước: [quy-trinh/README.md](https://github.com/lethiminh-toan/ai-teacher-loop/blob/main/quy-trinh/README.md). Quy tắc và công thức: [quy-tac](https://github.com/lethiminh-toan/ai-teacher-loop/blob/main/quy-tac/).
