# Chạy trọn một vòng AI – Teacher Loop trên dữ liệu mẫu, vào thư mục tạm (Windows).
# Dùng: powershell -ExecutionPolicy Bypass -File vi-du\chay-vi-du.ps1
# Cần: uv (https://docs.astral.sh/uv). Chạy từ đâu cũng được; script tự về thư mục repo.
$ErrorActionPreference = "Stop"
# Console Windows mặc định cp1252: đặt UTF-8 để đọc đúng tiếng Việt từ lệnh con.
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch {
    # Không có console (CI): bỏ qua.
}

Set-Location (Join-Path $PSScriptRoot "..")
$Repo = (Get-Location).Path
$Tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("vi-du-teacher-loop-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$D = Join-Path $Tmp "du-lieu"
New-Item -ItemType Directory -Force -Path $Tmp | Out-Null

function TL { uv run teacher-loop @args }
function Buoc($ten) { Write-Host ""; Write-Host "=== $ten ===" }

Buoc "1. Tạo thư mục dữ liệu"
TL khoi-tao $D --mon "Toán" --nam-hoc "2025-2026" --lop-thuc-nghiem "12B3" --lop-doi-chung "12B4"

Buoc "2. Ẩn danh file khảo sát đầu vào"
TL -d $D an-danh (Join-Path $Repo "tests/fixtures/olm-ket-qua-mau.xlsx")

Buoc "3. Nhập bài khảo sát đầu vào"
TL -d $D nhap-bai (Join-Path $D "an-danh/olm-ket-qua-mau-an-danh.xlsx") `
  --ma-bai khao-sat-dau-vao --ten "Khảo sát đầu vào" --ngay 2025-09-05 `
  --loai khao-sat-dau-vao --bang-cau-hoi (Join-Path $Repo "tests/fixtures/bang-cau-hoi-mau.xlsx")

Buoc "4. Phân tích bài khảo sát"
TL -d $D phan-tich-bai khao-sat-dau-vao

Buoc "5. Giáo viên kiểm chứng, chuyển 2 em sang nhóm khác"
TL -d $D ghi-quyet-dinh --ma-bai khao-sat-dau-vao --ma-hs HS0041 --nhom-gv 1 `
  --nguoi-quyet-dinh "GV Toán" `
  --ghi-chu "Điểm 4,6 nhưng đúng 0/2 câu Thể tích chóp và lăng trụ; cần hỗ trợ nền trước khi luyện đề."
TL -d $D ghi-quyet-dinh --ma-bai khao-sat-dau-vao --ma-hs HS0149 --nhom-gv 2 `
  --nguoi-quyet-dinh "GV Toán" `
  --ghi-chu "Điểm 3,85 sát ngưỡng 4,0, không có chủ đề nào dưới ngưỡng yếu; em nghỉ ốm hai tuần trước bài, sẽ kiểm lại sau bài bù."

Buoc "6. Ghi biện pháp can thiệp"
TL -d $D ghi-can-thiep `
  --noi-dung "Dạy lại chủ đề Thể tích chóp và lăng trụ cho nhóm 1, 2 tiết; phiếu ôn 3 mức" `
  --doi-tuong "lop:12B3" --ngay 2025-09-15 --ma-bai-can-cu khao-sat-dau-vao `
  --hoc-lieu "bao-cao/hoc-lieu-nhom1-2025-09-15.docx" --nguoi-thuc-hien "GV Toán"

Buoc "7. Tạo bài kiểm tra sau can thiệp (dữ liệu giả lập)"
uv run python (Join-Path $Repo "vi-du/tao-bai-sau.py") `
  (Join-Path $D "an-danh/olm-ket-qua-mau-an-danh.xlsx") (Join-Path $Tmp "bai-sau-can-thiep.xlsx")

Buoc "8. Nhập và phân tích bài sau can thiệp"
TL -d $D nhap-bai (Join-Path $Tmp "bai-sau-can-thiep.xlsx") `
  --ma-bai sau-can-thiep --ten "Kiểm tra sau can thiệp" --ngay 2025-10-10 `
  --loai sau-can-thiep --bang-cau-hoi (Join-Path $Repo "tests/fixtures/bang-cau-hoi-mau.xlsx")
TL -d $D phan-tich-bai sau-can-thiep

Buoc "9. Ghi kết quả sau của biện pháp"
TL -d $D ghi-can-thiep --cap-nhat --doi-tuong "lop:12B3" --ma-bai-can-cu khao-sat-dau-vao `
  --ket-qua-sau "Nhóm 1 của 12B3 giảm từ 88,1% xuống 73,8%; điểm trung bình 12B3 tăng 0,68."

Buoc "10. Xem tiến bộ lớp 12B3"
TL -d $D tien-bo --lop 12B3

Buoc "11. So sánh 12B3 (thực nghiệm) với 12B4 (đối chứng)"
TL -d $D so-sanh-lop khao-sat-dau-vao sau-can-thiep

Buoc "12. Ghi và tổng hợp thời gian"
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam truoc-ai --so-phut 90 --ngay 2025-09-04
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam truoc-ai --so-phut 75 --ngay 2025-09-18
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam truoc-ai --so-phut 80 --ngay 2025-10-02
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam co-ai --so-phut 20 --ngay 2025-09-05
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam co-ai --so-phut 15 --ngay 2025-09-19
TL -d $D ghi-thoi-gian --cong-viec phan-tich-bai-kiem-tra --cach-lam co-ai --so-phut 25 --ngay 2025-10-10
TL -d $D tong-hop-thoi-gian

Buoc "13. Xuất báo cáo Word"
TL -d $D xuat-bao-cao --loai bai --ma-bai khao-sat-dau-vao --dinh-dang word `
  --ket-luan "Lớp yếu nhất ở phần III và chủ đề Thể tích chóp và lăng trụ; 12B3 cần hỗ trợ nền trước khi luyện đề." `
  --de-xuat "Dạy lại Thể tích chóp và lăng trụ cho nhóm 1; giao phiếu ôn 3 mức cho nhóm 2; nhóm 3 làm đề vận dụng."
TL -d $D xuat-bao-cao --loai so_sanh --ma-bai-truoc khao-sat-dau-vao --ma-bai-sau sau-can-thiep --dinh-dang word

Write-Host ""
Write-Host "Xong. Thư mục dữ liệu: $D"
Write-Host "Sổ theo dõi: $(Join-Path $D 'so-theo-doi.xlsx')"
Write-Host "Báo cáo: $(Join-Path $D 'bao-cao')"
