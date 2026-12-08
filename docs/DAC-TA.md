# Đặc tả repo AI – Teacher Loop

Đây là hợp đồng chung cho mọi người và mọi agent xây repo này. Tên file, tên skill, tên sheet, tên cột và tên tool ở đây là cố định. Muốn đổi thì sửa đặc tả trước.

## 1. Repo này là gì

Một bộ kiến thức để **agent AI cá nhân của giáo viên** làm đúng quy trình AI – Teacher Loop gồm 7 bước: Thu thập (Collect), Chuẩn hóa và ẩn danh (Clean), Phân tích (Analyze), Giáo viên kiểm chứng (Verify), Can thiệp (Intervene), Đánh giá lại (Reassess), Cải tiến (Improve). Chu trình lặp lại sau mỗi lần đánh giá. Ngoài ra AI dùng chính dữ liệu đó để hỗ trợ thiết kế bài dạy, ra đề, viết nhận xét, báo cáo, kế hoạch. Repo không phải phần mềm có giao diện. Giáo viên nói chuyện với AI của mình như bình thường. AI đọc repo để biết làm gì và làm thế nào.

Ba cách dùng, từ dễ đến đầy đủ:

1. **AI trò chuyện trên web** (ChatGPT, Gemini, Claude). Giáo viên dán link repo, nói nhu cầu, gửi file kết quả (kể cả còn họ tên). AI đọc `README.md` và `AGENTS.md` qua link, tự ẩn danh trong môi trường chạy mã, làm theo quy trình, tính toán bằng mã. Trí nhớ là Sổ theo dõi và Bảng mã hóa giáo viên gửi kèm mỗi phiên và nhận lại sau khi AI cập nhật.
2. **Agent có quyền đọc ghi file** (Codex, Claude Code, Gemini CLI, Copilot, Cursor, OpenCode). Mở repo, hoặc cài skill vào máy rồi làm việc trong thư mục dữ liệu của giáo viên. Agent tự đọc `AGENTS.md`, tự nạp skill phù hợp, chạy công cụ Python có sẵn, đọc ghi Sổ theo dõi.
3. **App hỗ trợ MCP.** Gắn server `teacher-loop-mcp`. Agent gọi tool để đọc ghi Sổ theo dõi và tính số liệu bằng mã cố định.

Cả ba cách dùng chung một quy trình, một bộ quy tắc, và một định dạng Sổ theo dõi. Giáo viên chuyển giữa các cách mà không mất dữ liệu.

## 2. Nguyên tắc

1. **AI đề xuất, giáo viên kiểm chứng, giáo viên quyết định.** Mọi đề xuất (nhóm, điểm yếu, biện pháp) đều có chỗ cho quyết định của giáo viên. Quyết định đó được ghi lại và luôn thắng đề xuất.
2. **Số liệu phải tính bằng mã và tự kiểm.** AI không nhẩm số. Có công cụ thì dùng công cụ. Không có thì AI viết và chạy mã theo đúng công thức trong `quy-tac/`. Luôn chấm lại điểm và đối chiếu với điểm trong file gốc trước khi phân tích.
3. **Danh tính học sinh được mã hóa ngay khi nhận, trước mọi phân tích.** File có họ tên thì AI tự ẩn danh thành mã `HS0001` ngay trong môi trường chạy mã; họ tên, ngày sinh, số báo danh không xuất hiện trong chat, báo cáo hay Sổ theo dõi. Bảng mã hóa chỉ giáo viên giữ; AI web nhận lại khi giáo viên gửi kèm để giữ mã ổn định và để in bảng có tên. Ẩn danh trước khi gửi là cách an toàn hơn, không bắt buộc. Bản có tên để in thì gắn tên ở máy giáo viên hoặc bằng mã trong môi trường chạy mã, không dán tên vào chat.
4. **Tổng quát.** Không gắn với một trường, một môn hay một nền tảng. Luật chấm, chủ đề, mức độ, ngưỡng nhóm là cấu hình. Mặc định đặt sẵn cho đề Toán THPT cấu trúc 2025 và file xuất của OLM, vì đó là trường hợp đầu tiên dùng thật.
5. **Agent tự biết dùng.** Tài liệu viết để agent đọc và tự chọn việc theo yêu cầu của giáo viên. Không bắt giáo viên học lệnh. Mỗi skill có mô tả đủ rõ để agent biết khi nào cần nạp.
6. **Repo trung lập, công khai được.** Không có dữ liệu thật, tên thật, tên trường thật. Ví dụ chỉ dùng dữ liệu đã ẩn danh trong `tests/fixtures/`.
7. **Tiếng Việt** cho mọi nội dung giáo viên và agent đọc. Định danh trong mã nguồn bằng tiếng Anh.

## 3. Cấu trúc repo và người phụ trách

| Đường dẫn | Nội dung | Phụ trách |
| --- | --- | --- |
| `README.md` | giới thiệu cho người và AI, ba cách dùng, câu mở đầu để dán vào AI | khung (đã có), A hoàn thiện |
| `AGENTS.md` | chỉ dẫn chính cho mọi agent: vai trò, bản đồ repo, quy tắc vàng, cách chọn skill | khung (đã có) |
| `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` | trỏ về `AGENTS.md` | khung (đã có) |
| `llms.txt` | mục lục cho AI đọc qua web, theo chuẩn llms.txt | khung (đã có), C hoàn thiện |
| `llms-full.txt` | gộp mọi thứ AI trò chuyện cần vào một trang, vì AI web thường chỉ đọc một trang | sinh bằng `teacher-loop dong-goi` (B), không sửa tay |
| `quy-trinh/` | `README.md` tổng quan và 7 bước, mỗi bước một file: `1-thu-thap.md`, `2-chuan-hoa.md`, `3-phan-tich.md`, `4-kiem-chung.md`, `5-can-thiep.md`, `6-danh-gia-lai.md`, `7-cai-tien.md` | A |
| `quy-tac/` | quy tắc bắt buộc và công thức tính | A |
| `cau-lenh/` | câu lệnh mẫu để giáo viên dán vào AI trò chuyện | A |
| `.agents/skills/` | Agent Skills, mỗi skill một thư mục có `SKILL.md`; `phan-tich-bai-kiem-tra` là skill mẫu (khung) | C |
| `.claude/skills` | liên kết tới `../.agents/skills` cho Claude Code | khung (đã có) |
| `bo-nho/` | giao thức trí nhớ (`README.md`) và `AGENTS-thu-muc-du-lieu.md`, file chỉ dẫn đặt vào thư mục dữ liệu của giáo viên | C |
| `mau/` | mẫu Excel: `so-theo-doi.xlsx`, `bang-cau-hoi.xlsx`, `bang-ma-hoa.xlsx` | B sinh bằng mã |
| `cong-cu/` | `teacher_loop_bundle.py`: toàn bộ lõi tính toán trong một file, để tải lên AI trò chuyện | B sinh bằng mã |
| `src/teacher_loop/` | thư viện Python, lệnh `teacher-loop` cho agent, server `teacher-loop-mcp` | B |
| `tests/` | test pytest; `tests/fixtures/` là dữ liệu mẫu ẩn danh, không sửa | B |
| `vi-du/` | ví dụ chạy trọn một vòng trên dữ liệu mẫu | làm sau cùng, khi A, B, C xong |
| `docs/` | `DAC-TA.md` (đặc tả này); `DOI-CHIEU.md` đối chiếu quy trình với bản đề xuất sáng kiến; `MINH-CHUNG.md` danh mục minh chứng; `CAI-DAT.md` cài skill và MCP cho từng agent | A: `DOI-CHIEU`, `MINH-CHUNG`; C: `CAI-DAT` |

Mỗi người chỉ sửa phần của mình. Cần sửa phần người khác thì ghi vào báo cáo cuối.

## 4. Sổ theo dõi (trí nhớ)

Sổ theo dõi là **một file Excel `so-theo-doi.xlsx`** do giáo viên giữ. Đây là trí nhớ duy nhất của quy trình. AI trò chuyện nhận sổ qua tệp tải lên và trả lại sổ đã cập nhật. Agent có file thì đọc ghi trực tiếp. MCP đọc ghi qua tool. Không có định dạng thứ hai.

Quy ước chung:
- Mỗi sheet có dòng 1 là tên cột đúng như dưới đây, dữ liệu từ dòng 2.
- Ngày dạng `YYYY-MM-DD`. Tỷ lệ là số thập phân từ 0 đến 1. Điểm là số.
- Không xóa dòng cũ. Sửa thì ghi đè đúng dòng, và ghi một dòng vào `NhatKy`.
- Hằng số tên sheet và tên cột nằm ở `src/teacher_loop/schema.py`. Mã nguồn chỉ dùng hằng số đó.

| Sheet | Cột | Ghi chú |
| --- | --- | --- |
| `ThongTin` | `khoa`, `gia_tri` | khóa: `phien_ban_so` (1), `mon`, `nam_hoc`, `lop_thuc_nghiem`, `lop_doi_chung` (ngăn bằng dấu phẩy), `cach_chia_nhom`, `ten_nhom` (ngăn bằng `|`), `nguong_diem` (ví dụ `4.0|5.5`), `nguong_dat_muc`, `nguong_yeu`, `so_cau_toi_thieu`, `so_diem_yeu_toi_da`, `luat_cham` (JSON) |
| `HocSinh` | `ma_hs`, `lop`, `ghi_chu` | không có tên |
| `BaiKiemTra` | `ma_bai`, `ten`, `ngay`, `loai`, `lop`, `thang_diem`, `nguon`, `ghi_chu` | `loai`: `khao-sat-dau-vao`, `kiem-tra-thuong-xuyen`, `giua-ky`, `cuoi-ky`, `sau-can-thiep`, `khac` |
| `CauHoi` | `ma_bai`, `ma_de`, `phan`, `cau`, `dap_an`, `noi_dung`, `chu_de`, `muc_do`, `yeu_cau_can_dat`, `loai_khoi_chan_doan` | mỗi dòng một đơn vị trả lời của một mã đề; `muc_do`: `Biết`, `Hiểu`, `Vận dụng` |
| `TraLoi` | `ma_bai`, `ma_hs`, `ma_de`, `phan`, `cau`, `tra_loi`, `dung` | `dung`: 1, 0, hoặc trống khi bỏ trống |
| `KetQua` | `ma_bai`, `ma_hs`, `lop`, `ma_de`, `diem`, `diem_goc`, `diem_phan`, `so_dung`, `so_sai`, `so_trong`, `nhom_de_xuat`, `ly_do_nhom`, `nhom_gv` | `diem_goc` là điểm trong file nguồn; `diem_phan` là JSON điểm theo phần; `nhom_gv` do giáo viên quyết |
| `ChuDe` | `ma_bai`, `ma_hs`, `chu_de`, `so_don_vi`, `so_dung`, `ty_le`, `la_diem_yeu` | chẩn đoán theo chủ đề |
| `CanThiep` | `ngay`, `ma_bai_can_cu`, `doi_tuong`, `noi_dung`, `hoc_lieu`, `nguoi_thuc_hien`, `ket_qua_sau`, `ghi_chu` | `doi_tuong`: mã học sinh, tên nhóm, hoặc `lop:12B3` |
| `ThoiGian` | `ngay`, `cong_viec`, `cach_lam`, `so_phut`, `ghi_chu` | `cach_lam`: `truoc-ai` hoặc `co-ai` |
| `NhatKy` | `thoi_diem`, `viec`, `chi_tiet`, `nguoi_quyet_dinh` | mọi lần AI ghi sổ, mọi quyết định của giáo viên |

**Bảng mã hóa** là file riêng `bang-ma-hoa.xlsx`, sheet `MaHoa`, các cột `ma_hs`, `ho_ten`, `lop`, `so_bao_danh`, `ngay_sinh`, `ghi_chu`. Giáo viên giữ file này; AI trò chuyện trên web nhận lại khi giáo viên gửi kèm để giữ mã ổn định qua các bài và để in bảng có tên, nhưng không in họ tên ra chat. Mã `HS` + 4 chữ số, cấp tăng dần, không dùng lại.

Ghép học sinh giữa các bài: trùng số báo danh và lớp thì là một người. Không có số báo danh thì so họ tên đã chuẩn hóa (NFC, bỏ khoảng trắng thừa, không phân biệt hoa thường) cộng lớp. Mơ hồ thì không đoán, liệt kê cho giáo viên quyết.

Giao thức một phiên làm việc (chi tiết ở `bo-nho/README.md`):
1. Đầu phiên, AI tìm Sổ theo dõi. Chưa có thì tự tạo đúng lược đồ ở mục 4, không hỏi; chỉ hỏi khi thiếu thứ không suy được.
2. AI đọc `ThongTin` để biết cấu hình, đọc các sheet liên quan tới việc được nhờ.
3. Cuối phiên, AI ghi kết quả vào sổ, thêm dòng `NhatKy`, rồi trả sổ cho giáo viên hoặc lưu lại. AI trò chuyện trên web trả cả Sổ theo dõi và Bảng mã hóa. Không bao giờ kết thúc mà làm mất kết quả đã tính.

## 5. Đầu vào

- **File xuất của OLM.** Mẫu ẩn danh ở `tests/fixtures/olm-ket-qua-mau.xlsx`. Sheet 1 `KếtQuảThi`: dòng 2 là tiêu đề `STT, Họ tên, Số báo danh, Phòng thi, Ghi chú, Lớp, Ngày sinh, Giới tính, Mã đề thi, Đúng, Sai, Điểm`, rồi nhóm cột `Phần Ⅰ`, `Phần Ⅱ`, `Phần Ⅲ`. Chữ số La Mã có thể là ký tự Unicode hoặc chữ thường. Dòng 3 là nhãn câu: `1`…`40` ở phần I, `1a`…`8d` ở phần II, `1`…`6` ở phần III. Từ dòng 4 là học sinh. Sheet 2 `ketquathi_DS` cùng bố cục, ô là `D` (đúng), `S` (sai) hoặc trống. Cột dự phòng không có dữ liệu `D` hay `S` trong một mã đề thì bỏ qua với mã đề đó. Tìm cột theo tiêu đề, không theo vị trí.
- **Bảng tổng quát** cho mọi nguồn khác (Azota, Google Forms, chấm tay): mỗi dòng một học sinh, cột định danh, cột `Lớp`, `Mã đề` nếu có, rồi mỗi câu một cột ghi đúng/sai hoặc điểm. Đầu vào của thư viện phải tách thành lớp đọc riêng, để thêm định dạng mới không phải sửa phần phân tích.
- **Bảng câu hỏi** (mẫu: `tests/fixtures/bang-cau-hoi-mau.xlsx`, sheet `BangCauHoi`): `Mã đề, Phần, Câu, Đáp án, Nội dung, Chủ đề, Mức độ, Yêu cầu cần đạt, Loại khỏi chẩn đoán, Ghi chú`. Khi đưa vào sổ, cột đổi sang tên trong sheet `CauHoi`.

## 6. Cách tính

Đây là nguồn chuẩn cho cả mã nguồn lẫn `quy-tac/`. Hai nơi phải ra cùng một kết quả.

- **Chấm điểm.** Luật theo phần lấy từ `luat_cham`. `moi_cau`: mỗi câu đúng được `diem`. `dung_sai_4y`: đếm số ý đúng a–d của mỗi câu rồi tra `bang_diem`. Mặc định cho Toán 2025: phần I 0,25 điểm mỗi câu; phần II đúng 0/1/2/3/4 ý được 0/0,1/0,25/0,5/1; phần III 0,5 điểm mỗi câu. Ô bỏ trống tính là chưa đạt. Tổng làm tròn 2 chữ số.
- **Độ lệch chuẩn** luôn là độ lệch chuẩn mẫu, chia cho n − 1, như hàm `STDEV.S` của Excel, để giáo viên tự kiểm lại bằng Excel được. Chỉ có 1 giá trị thì để trống.
- **Tự kiểm.** Lệch quá 0,01 so với `diem_goc` thì dừng, báo giáo viên. Có thể luật chấm không khớp đề, hoặc dữ liệu sai. Trên dữ liệu mẫu, 399/399 học sinh phải khớp.
- **Suy đáp án** khi bảng câu hỏi chưa có: lấy câu trả lời phổ biến nhất trong các bài có `D` ở đơn vị đó, xét theo từng mã đề. Không ai đúng thì để trống và cảnh báo.
- **Đơn vị chẩn đoán** là một câu ở phần I và III, một ý ở phần II. Bỏ các đơn vị có `loai_khoi_chan_doan`. Gom theo `chu_de`. Trống thì dùng `noi_dung`, trống nữa thì dùng `phan.cau` và cảnh báo.
- **Phân tích lớp:**
  - tổng quan: số học sinh, trung bình, độ lệch chuẩn, thấp nhất, cao nhất, phân bố nhóm;
  - theo lớp, theo phần, theo câu gốc (gom các mã đề cùng `noi_dung`), theo chủ đề, theo mức độ;
  - điểm nghẽn: chủ đề có tỷ lệ đúng dưới `nguong_yeu`, sắp từ thấp lên;
  - phương án nhiễu ở phần I: phương án sai chọn nhiều nhất, theo từng mã đề.
- **Điểm yếu của học sinh:** chủ đề có tỷ lệ đúng dưới `nguong_yeu` và có ít nhất `so_cau_toi_thieu` đơn vị. Lấy tối đa `so_diem_yeu_toi_da` chủ đề, tỷ lệ thấp trước, đồng hạng thì nhiều đơn vị trước.
- **Học sinh cần chú ý** (`hoc_sinh_can_chu_y` trong kết quả phân tích): học sinh nhóm 1 có điểm thuộc 10% thấp nhất của lớp, ít nhất 3 em mỗi lớp. Mỗi em kèm các điểm yếu của chính em đó; không có điểm yếu đủ căn cứ thì ghi "chưa đủ căn cứ". AI không tự đặt ngưỡng khác.
- **Chia nhóm.** Số nhóm N bằng số tên trong `ten_nhom`, nhóm 1 là nhóm cần hỗ trợ nhiều nhất. Mặc định 3 nhóm: Cần hỗ trợ kiến thức cơ bản; Đáp ứng yêu cầu cơ bản; Có khả năng phát triển nâng cao. Giáo viên có thể dùng 4 nhóm như bản đề xuất: Chưa đạt kiến thức nền; Đạt cơ bản nhưng còn sai kĩ năng; Đạt khá; Học sinh tốt.
  - `diem`: cần N−1 ngưỡng tăng dần. Điểm dưới ngưỡng 1 vào nhóm 1. Điểm từ ngưỡng k đến dưới ngưỡng k+1 vào nhóm k+1. Riêng ngưỡng cuối tính cả đầu trên: điểm bằng ngưỡng cuối vẫn ở nhóm N−1. Mặc định `4.0|5.5`.
  - `muc_do`: xét các mức theo thứ tự Biết, Hiểu, Vận dụng, bỏ mức không có đơn vị nào. Học sinh đạt một mức khi tỷ lệ đúng ở mức đó từ `nguong_dat_muc` (mặc định 0,5). Bậc t là số mức đạt liên tiếp tính từ mức thấp nhất, từ 0 đến L. Nhóm = `floor(t × (N−1) / L + 0,5) + 1`. Với 4 nhóm và 3 mức, kết quả trùng ý bản đề xuất: chưa đạt Biết vào nhóm 1, đạt Biết chưa đạt Hiểu vào nhóm 2, đạt Hiểu chưa đạt Vận dụng vào nhóm 3, đạt cả ba vào nhóm 4.
  - Nhóm đề xuất được tính ngay khi phân tích (bước 3) để giáo viên kiểm chứng ở bước 4. Giáo viên chốt nhóm bằng `nhom_gv`. Can thiệp ở bước 5 dùng nhóm cuối cùng.
  - Mã nguồn trả sẵn `nhan_nhom`: tên nhóm kèm biên điểm viết bằng dấu phẩy thập phân, ví dụ "Dưới 4,0", "Từ 4,0 đến 5,5", "Trên 5,5". Báo cáo và AI dùng nguyên văn, không tự viết lại biên.
  - `ly_do_nhom` là một câu nêu căn cứ. Nhóm cuối cùng là `nhom_gv` nếu có, không thì `nhom_de_xuat`.
- **Tiến bộ:**
  - sắp các bài theo `ngay`;
  - với mỗi học sinh: chênh lệch điểm so với bài trước, nhóm qua các bài, điểm yếu còn hay hết, biện pháp áp dụng giữa hai bài;
  - xu hướng `tang`, `giam`, `on-dinh` (chênh lệch tuyệt đối dưới 0,5) hoặc `chua-du-du-lieu`;
  - bảng chuyển nhóm giữa hai bài.
- **So sánh thực nghiệm và đối chứng.** So trên hai bài `truoc` và `sau`, chỉ tính học sinh có mặt cả hai bài. Mỗi nhóm lớp:
  - trung bình và độ lệch chuẩn từng bài;
  - mức tăng `ΔX = X_sau − X_trước`;
  - tỷ lệ tiến bộ (`ΔX > 0`);
  - tỷ lệ nhóm 1 từng bài và mức giảm;
  - tỷ lệ đạt (điểm từ 5,0);
  - tỷ lệ đúng theo chủ đề.

  Giữa hai nhóm lớp: kiểm định t Welch trên `ΔX`, có p-value, và Cohen's d. Kèm một câu giải thích dễ hiểu, và nói rõ khi số học sinh quá ít để kết luận.
- **Thời gian.** Gom theo `cong_viec`: trung bình phút `truoc-ai` và `co-ai`, tỷ lệ tiết kiệm `(T_trước − T_sau) / T_trước`. Thiếu một bên thì ghi chưa đủ dữ liệu.

## 7. Skills

Theo chuẩn Agent Skills (agentskills.io): mỗi skill là một thư mục trong `.agents/skills/`, có `SKILL.md` với frontmatter `name` (trùng tên thư mục) và `description`. Codex, Gemini CLI, Cursor, OpenCode đọc `.agents/skills/`; Claude Code đọc qua liên kết `.claude/skills`. Agent không hỗ trợ skill thì đọc theo bảng trong `AGENTS.md`. Có thể kèm `references/` và `scripts/`. `description` nói rõ khi nào dùng, để agent tự nạp. Thân skill ngắn gọn, trỏ tới `quy-trinh/` và `quy-tac/` thay vì chép lại. Mỗi skill nói cách làm cho cả ba cách dùng: có MCP, có công cụ Python, hoặc chỉ có môi trường chạy mã.

| Skill | Dùng khi | Giải pháp trong quy trình |
| --- | --- | --- |
| `an-toan-du-lieu` | đưa dữ liệu học sinh vào AI, ẩn danh, gắn tên lại để in | GP1: an toàn, có kiểm soát |
| `thiet-ke-bai-day` | soạn bài, phiếu học tập, câu hỏi phân hóa, hoạt động trước, trong và sau giờ học | GP2: hỗ trợ thiết kế dạy học |
| `lap-bang-cau-hoi` | gắn mỗi câu của đề với nội dung, chủ đề, mức độ, yêu cầu cần đạt, từ file đề và đáp án | chuẩn bị cho GP3 |
| `phan-tich-bai-kiem-tra` | có kết quả một bài kiểm tra cần phân tích lớp và từng học sinh | GP3: phân tích kết quả học tập |
| `phan-nhom-can-thiep` | chia nhóm, đề xuất biện pháp, soạn bài tập và phiếu ôn theo nhóm hoặc theo em | GP4: phân nhóm và can thiệp |
| `ho-so-tien-bo` | xem hoặc cập nhật Sổ theo dõi, tiến bộ của một em, của lớp, chuyển nhóm | GP5: hồ sơ theo dõi tiến bộ |
| `ra-de-kiem-tra` | ma trận, bản đặc tả, soạn câu hỏi, đề tương đương, phân loại câu hỏi, rà lỗi đề | GP6: kiểm tra đánh giá |
| `cong-viec-giao-vien` | thống kê điểm, nhận xét học bạ, công tác chủ nhiệm, báo cáo, kế hoạch, biên bản, chuẩn hóa văn bản | GP6: hỗ trợ công việc giáo viên |
| `danh-gia-sang-kien` | so sánh lớp thực nghiệm và đối chứng, thời gian tiết kiệm, viết phần kết quả và minh chứng cho bản sáng kiến | đo lường hiệu quả |

## 8. Công cụ cho agent

Thư viện `teacher_loop` có hai lối vào dùng chung một lõi:
- **Lệnh `teacher-loop`** cho agent có shell. Chạy bằng `uvx --from git+<repo> teacher-loop <lệnh>` hoặc `uv run teacher-loop` trong repo.
- **Server `teacher-loop-mcp`** (stdio) cho app hỗ trợ MCP.

Mỗi tool MCP tương ứng một lệnh cùng tên, đổi `_` thành `-`. Kết quả trả về dạng JSON gọn. Lỗi trả về câu tiếng Việt kèm cách sửa.

| Tool | Việc làm |
| --- | --- |
| `so_tao` | tạo Sổ theo dõi mới từ mẫu, với cấu hình |
| `so_doc` | tóm tắt sổ: cấu hình, các bài, số học sinh, việc còn dở; hoặc đọc một sheet có lọc |
| `an_danh` | đọc file kết quả có tên thật, chép file gốc vào `goc/`, cập nhật Bảng mã hóa, ghi bản đã ẩn danh vào `an-danh/`; chạy ở máy giáo viên |
| `gan_ten` | thay mã bằng họ tên trong một file báo cáo, ghi bản để in vào `ban-in/`; chạy ở máy giáo viên |
| `nhap_bai` | nhập một bài vào sổ: đọc file kết quả (đã ẩn danh hoặc có tên, kèm Bảng mã hóa), bảng câu hỏi nếu có, chấm và đối chiếu điểm, suy đáp án |
| `kiem_bang_cau_hoi` | liệt kê câu còn thiếu nội dung, chủ đề, mức độ, đáp án |
| `cap_nhat_bang_cau_hoi` | ghi bảng câu hỏi đã điền vào sổ |
| `phan_tich_bai` | phân tích một bài theo mục 6, ghi `ChuDe` và các cột nhóm của `KetQua` |
| `chia_nhom` | chia nhóm một bài; không xóa `nhom_gv` đã có |
| `ghi_quyet_dinh` | ghi quyết định của giáo viên: nhóm, biện pháp, ghi chú; thêm `NhatKy` |
| `ghi_can_thiep` | thêm một dòng `CanThiep` |
| `tien_bo` | tiến bộ của một học sinh, một lớp, hoặc cả sổ |
| `so_sanh_lop` | so sánh thực nghiệm và đối chứng |
| `ghi_thoi_gian`, `tong_hop_thoi_gian` | nhật ký và tổng hợp thời gian |
| `xuat_bao_cao` | xuất báo cáo Word hoặc Excel: một bài, tiến bộ, so sánh, phiếu cá nhân |

Lệnh `teacher-loop dong-goi` sinh lại mọi file sinh tự động trong repo: `llms-full.txt`, `cong-cu/teacher_loop_bundle.py`, các file trong `mau/`. Test kiểm các file đó khớp với mã nguồn hiện tại.

- `cong-cu/teacher_loop_bundle.py` là **toàn bộ lõi tính toán trong một file Python**, chỉ cần thư viện chuẩn và `openpyxl`. Môi trường chạy mã của AI trò chuyện không có internet, nên giáo viên tải file này lên cùng dữ liệu. File có hướng dẫn dùng ở đầu, và chạy được cả bằng `python teacher_loop_bundle.py <lệnh>`.
- `llms-full.txt` gộp theo thứ tự: `AGENTS.md`, `quy-trinh/`, `quy-tac/`, `bo-nho/README.md`, các `SKILL.md`. Mỗi phần có tiêu đề ghi đường dẫn gốc.

Lệnh `teacher-loop khoi-tao <thư mục>` tạo thư mục dữ liệu cho giáo viên: Sổ theo dõi và Bảng mã hóa từ mẫu, thư mục `goc/` (file gốc có tên thật, agent không mở), `an-danh/` (bản đã ẩn danh, agent đọc), `bao-cao/` và `ban-in/` (bản gắn tên để in), và chép `bo-nho/AGENTS-thu-muc-du-lieu.md` thành `AGENTS.md` để agent mở ở đó biết cách làm. Không ghi đè file đã có.

Lệnh `teacher-loop cai-skill` chép các skill vào thư mục skill cấp người dùng của các agent có trên máy (`~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.gemini/skills`), để agent dùng được skill ở mọi thư mục. Có `--dich` để chọn nơi chép, và in ra đã chép vào đâu.

## 9. Chất lượng

- Python 3.11 trở lên. Thư viện ngoài chỉ có `openpyxl`, `python-docx` và `mcp` từ bản 2 (API `MCPServer`). Chạy được trên Windows với tên file tiếng Việt.
- Test bằng pytest, không cần mạng, ghi vào `tmp_path`. Phải có test chấm lại khớp 399/399 trên dữ liệu mẫu.
- Tài liệu viết ngắn, câu đầu nói điều quan trọng nhất, không lặp giữa các file. Trích dẫn chéo bằng đường dẫn tương đối.
- Không file nào trong repo chứa dữ liệu thật hay tên người thật.
