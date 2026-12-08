# Cài skill và MCP cho từng agent

Có hai thứ để cài: **skill** (hướng dẫn agent tự nạp khi cần) và **server MCP `teacher-loop-mcp`** (tool đọc ghi Sổ theo dõi, tính số liệu). Hầu hết giáo viên chỉ cần một trong hai. Cài cả hai thì agent vừa biết quy trình vừa có tool.

## Cài uv (Windows, một lệnh)

Mở PowerShell, dán một dòng:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Đóng cửa sổ PowerShell, mở lại, kiểm bằng `uv --version`. macOS và Linux dùng `curl -LsSf https://astral.sh/uv/install.sh | sh`. Nguồn: tài liệu cài đặt của uv, `docs.astral.sh/uv`.

| Agent | Skill | MCP | Đọc repo trực tiếp |
| --- | --- | --- | --- |
| Codex (CLI, app) | có | có | có |
| Claude Code | có | có | có |
| Claude Desktop | có | có | không |
| Gemini CLI | có | có | có |
| GitHub Copilot trong VS Code | có | có | có |
| GitHub Copilot CLI | có | có | có |
| Cursor | có | có | có |
| ChatGPT trên web | có, theo gói | không | qua link |
| Gemini trên web | có | không | qua link |

Cấu hình dưới đây kiểm theo tài liệu chính thức của từng agent tại thời điểm viết. Chỗ chưa kiểm được ghi rõ "chưa kiểm".

## Cài skill một lần cho mọi agent có trên máy

```bash
uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop cai-skill
```

Lệnh này chép các skill vào thư mục skill cấp người dùng của các agent có trên máy: `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.gemini/skills`, `~/.copilot/skills`, và in ra đã chép vào đâu. Thêm `--dich <thư mục>` để chọn nơi chép, ví dụ `~/.copilot/skills` cho Copilot.

Không dùng được lệnh thì chép tay: mỗi skill là một thư mục trong `.agents/skills/` của repo; chép nguyên thư mục đó vào thư mục skill của agent.

## Server MCP chung

Mọi agent bên dưới chạy server bằng cùng một lệnh:

```bash
uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop-mcp
```

Server chạy bằng stdio: agent tự khởi động, không cần mở cửa sổ riêng. Lần đầu chạy, `uvx` tải mã nguồn từ GitHub nên cần mạng.

## Codex

**Skill.** Codex đọc `.agents/skills/` trong repo và `~/.agents/skills` cấp người dùng. Chạy `teacher-loop cai-skill` là đủ. Mở repo bằng `codex` trong thư mục repo thì Codex tự thấy skill của repo.

**MCP.** Thêm bằng lệnh:

```bash
codex mcp add teacher-loop-mcp -- uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop-mcp
```

Hoặc sửa `~/.codex/config.toml`:

```toml
[mcp_servers.teacher-loop-mcp]
command = "uvx"
args = ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"]
```

**Kiểm.** Chạy `codex mcp list` thấy `teacher-loop-mcp`; trong phiên Codex gõ `/mcp` thấy server và các tool `so_doc`, `nhap_bai`…

**Codex app (app ChatGPT desktop).** Dùng chung cấu hình với Codex CLI. Thêm server trong Settings > MCP servers > Add server, chọn STDIO, command `uvx`, args như trên. Skill đứng riêng có trong app; mở mục Skills ở thanh bên để xem.

## Claude Code

**Skill.** Claude Code đọc `.claude/skills/` của repo (repo này có liên kết `.claude/skills` trỏ tới `.agents/skills`) và `~/.claude/skills` cấp người dùng. Chạy `teacher-loop cai-skill` là đủ.

**MCP.** Thêm bằng lệnh:

```bash
claude mcp add teacher-loop-mcp -- uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop-mcp
```

**Kiểm.** Chạy `claude mcp list` thấy `✔ Connected`; trong phiên gõ `/mcp` thấy server và tool.

## Claude Desktop

**Skill.** Claude Desktop dùng skill của tài khoản Claude: vào claude.ai, mục Customize > Skills, bấm "+" rồi "Upload a skill", tải lên file ZIP của thư mục skill. Skill cần bật "Code execution and file creation" trong Settings > Capabilities.

**MCP.** Sửa file cấu hình, thêm vào `mcpServers`:

```json
{
  "mcpServers": {
    "teacher-loop-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"]
    }
  }
}
```

Đường dẫn file cấu hình:

- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

Mở bằng Settings > Developer > Edit Config.

**Kiểm.** Thoát hẳn Claude Desktop rồi mở lại. Trong ô chat, mở mục connectors/tools và thấy `teacher-loop-mcp` cùng các tool. Hỏi "đọc sổ theo dõi giúp tôi" và xem Claude gọi tool.

## Gemini CLI

**Skill.** Gemini CLI đọc `.agents/skills/` của workspace và `~/.gemini/skills` cấp người dùng. Chạy `teacher-loop cai-skill` là đủ. Cũng có thể cài từ repo bằng `gemini skills install https://github.com/lethiminh-toan/ai-teacher-loop.git --path .agents/skills/<tên>`.

**MCP.** Thêm bằng lệnh:

```bash
gemini mcp add teacher-loop-mcp uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop-mcp
```

Hoặc sửa `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "teacher-loop-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"]
    }
  }
}
```

**Kiểm.** Chạy `gemini mcp list`; trong phiên gõ `/mcp` thấy server và tool. Gõ `/skills list` thấy các skill `an-toan-du-lieu`, `phan-tich-bai-kiem-tra`…

## GitHub Copilot trong VS Code

**Skill.** Copilot đọc skill dự án ở `.github/skills/` và skill cá nhân ở `~/.copilot/skills/`. Chép thư mục skill vào một trong hai nơi, hoặc chạy `teacher-loop cai-skill --dich ~/.copilot/skills`. Mở repo này trong VS Code thì Copilot đọc `.github/copilot-instructions.md` và `AGENTS.md`.

**MCP.** VS Code hiện chạy Copilot harness. File cấu hình hiện hành là `.mcp.json` ở gốc workspace, khóa gốc `mcpServers`; cấu hình cá nhân là `~/.copilot/mcp-config.json`, cũng khóa gốc `mcpServers`. File `.vscode/mcp.json` dùng khóa gốc `servers`, nhưng đó là định dạng Local harness đã ngừng (bỏ tháng 2/2027); tài liệu hiện hành khuyên không dùng cho cấu hình mới.

`.mcp.json` ở gốc workspace:

```json
{
  "mcpServers": {
    "teacher-loop-mcp": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"],
      "tools": ["*"]
    }
  }
}
```

Hoặc thêm bằng giao diện: Chat: Open Customizations > MCP Servers > Add Server > Command (stdio), command `uvx`, args như trên, chọn đích Global > Copilot Global.

**Kiểm.** Mở một phiên chat Copilot, hỏi việc cần tool, ví dụ "dùng teacher-loop-mcp đọc sổ theo dõi". Mở chi tiết lời gọi tool để xác nhận server trả kết quả, không chỉ câu trả lời nghe hợp lý.

## GitHub Copilot CLI

**Skill.** Copilot CLI đọc skill dự án ở `.github/skills/`, `.claude/skills/`, `.agents/skills/`; skill cá nhân ở `~/.copilot/skills/` và `~/.agents/skills/`. Chạy `teacher-loop cai-skill` là đủ vì CLI đọc `~/.agents/skills/`. Trong phiên, gõ `/skills reload` rồi `/skills list` để kiểm.

**MCP.** Thêm bằng lệnh:

```bash
copilot mcp add teacher-loop-mcp -- uvx --from git+https://github.com/lethiminh-toan/ai-teacher-loop teacher-loop-mcp
```

Hoặc sửa `~/.copilot/mcp-config.json`:

```json
{
  "mcpServers": {
    "teacher-loop-mcp": {
      "type": "local",
      "command": "uvx",
      "args": ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"],
      "tools": ["*"]
    }
  }
}
```

**Kiểm.** Chạy `copilot mcp list` thấy `teacher-loop-mcp`; trong phiên gõ `/mcp` thấy server và tool.

## Cursor

**Skill.** Cursor đọc `.agents/skills/` và `.cursor/skills/` của dự án, `~/.agents/skills/` và `~/.cursor/skills/` cấp người dùng. Chạy `teacher-loop cai-skill` là đủ vì Cursor đọc `~/.agents/skills/`.

**MCP.** Sửa `.cursor/mcp.json` trong dự án, hoặc `~/.cursor/mcp.json` cho mọi dự án:

```json
{
  "mcpServers": {
    "teacher-loop-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/lethiminh-toan/ai-teacher-loop", "teacher-loop-mcp"]
    }
  }
}
```

**Kiểm.** Mở Customize > MCP, thấy `teacher-loop-mcp` đã bật. Hỏi agent một việc cần tool và xem nó gọi tool.

## AI trò chuyện trên web (ChatGPT, Gemini)

Không gắn được MCP trên web. Cách chính là dán link repo; tệp tải lên chỉ là dự phòng khi AI không đọc được link.

**Dán link là đủ.** AI đọc `llms-full.txt` qua link, tự ẩn danh file có họ tên trong môi trường chạy mã, tự tạo Sổ theo dõi, tự viết mã theo `quy-tac/` nếu không có bundle. Giáo viên chỉ cần gửi file kết quả.

**Tải lên khi AI không đọc được link.** Hai thứ:

1. `llms-full.txt`: toàn bộ quy trình, quy tắc, skill, lược đồ Sổ theo dõi và công thức trong một file.
2. `cong-cu/teacher_loop_bundle.py`: lõi tính toán, để AI chạy mã có sẵn thay vì tự viết.

**Mỗi phiên.** Gửi kèm Sổ theo dõi và Bảng mã hóa của lần trước nếu đã có; chưa có thì AI tự tạo. Cuối phiên AI trả cả hai file; lưu lại để dùng tiếp.

Link tải trực tiếp:

- [llms-full.txt](https://raw.githubusercontent.com/lethiminh-toan/ai-teacher-loop/main/llms-full.txt)
- [teacher_loop_bundle.py](https://raw.githubusercontent.com/lethiminh-toan/ai-teacher-loop/main/cong-cu/teacher_loop_bundle.py)
- [bang-cau-hoi.xlsx](https://raw.githubusercontent.com/lethiminh-toan/ai-teacher-loop/main/mau/bang-cau-hoi.xlsx)

## ChatGPT trên web

**Cách dùng.** Tạo một Project, dán chỉ dẫn vào Instructions, tải các tệp ở mục trên lên. Chỉ dẫn mẫu:

```
Bạn là trợ lý dạy học của tôi, làm theo quy trình AI – Teacher Loop ở
https://github.com/lethiminh-toan/ai-teacher-loop (đọc llms-full.txt).
File có họ tên: em tự ẩn danh trong môi trường chạy mã, không bắt tôi chạy lệnh hay làm tay.
Tính toán bằng mã; có teacher_loop_bundle.py thì dùng, không có thì tự viết theo quy-tac/.
Tôi dạy môn ..., các lớp ...
```

**Skill.** Gói Business, Enterprise, Healthcare, Edu có mục Plugins > Skills: bấm Add rồi Upload from your computer để tải skill lên. Gói cá nhân dùng Project thay thế. Định dạng tệp tải lên theo hướng dẫn trên màn hình: chưa kiểm.

**Kiểm.** Hỏi "bạn đang dùng quy trình nào" và xem câu trả lời có theo AI – Teacher Loop không. Tải sổ lên, hỏi một câu về sổ, xem nó đọc đúng sheet không. Hỏi một phép tính, xem nó chạy `teacher_loop_bundle.py` hay nhẩm.

## Gemini trên web

**Cách dùng.** Dán link repo vào chat, tải các tệp ở mục AI trò chuyện trên web lên, nói việc cần làm.

**Skill.** Vào Customize > Skills > Create > Upload, chọn file `SKILL.md`, hoặc thư mục, hoặc file `.zip` có `SKILL.md` ở thư mục chính. Tên skill trong `SKILL.md` phải chữ thường, ngăn bằng gạch ngang. Tổng dung lượng tệp tối đa 100 MB. Gems đang chuyển thành skills; Gem cũ tự thành skill.

**Kiểm.** Trong chat gõ `/` hoặc `@` rồi chọn skill; hoặc hỏi một việc khớp mô tả skill và xem Gemini tự dùng. Hỏi "bạn đang dùng quy trình nào" để chắc nó đã đọc repo. Hỏi một phép tính, xem nó chạy `teacher_loop_bundle.py` hay nhẩm.

## Khi không cài được

- **Không có quyền cài phần mềm:** dùng AI trò chuyện trên web, dán link repo. Không cần cài gì; AI không đọc được link thì tải `llms-full.txt` lên.
- **`uvx` báo lỗi mạng:** kiểm kết nối; lần đầu chạy cần tải mã nguồn từ GitHub.
- **Agent không thấy skill:** kiểm đúng thư mục skill của agent, khởi động lại agent. Với Copilot trong VS Code, kiểm `chat.useAgentSkills` đang bật.
- **Agent không thấy MCP:** chạy thử lệnh server trong terminal để xem lỗi; kiểm đường dẫn cấu hình đúng của agent.
