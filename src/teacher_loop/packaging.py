"""Lệnh cài đặt và sinh file tự động: khoi-tao, cai-skill, dong-goi.

`dong-goi` sinh lại mọi file tự động trong repo: mau/*.xlsx, cong-cu/teacher_loop_bundle.py,
llms-full.txt. Đầu ra ổn định: chạy hai lần ra file giống hệt.
"""

from __future__ import annotations

import ast
import os
import shutil

from teacher_loop.errors import TeacherLoopError
from teacher_loop.schema import (
    AGENTS_THU_MUC_DU_LIEU,
    BANG_CAU_HOI_FILE,
    BANG_MA_HOA_FILE,
    SO_THEO_DOI_FILE,
    THU_MUC_AN_DANH,
    THU_MUC_BAO_CAO,
    THU_MUC_BAN_IN,
    THU_MUC_GOC,
)
from teacher_loop.store.templates import tao_bang_cau_hoi, tao_bang_ma_hoa, tao_so_theo_doi

# Thư mục skill cấp người dùng của các agent. Chỉ chép vào agent có trên máy.
DICH_SKILL = (
    ("~/.agents/skills", "~/.agents"),
    ("~/.claude/skills", "~/.claude"),
    ("~/.codex/skills", "~/.codex"),
    ("~/.gemini/skills", "~/.gemini"),
    ("~/.copilot/skills", "~/.copilot"),
)

# Thứ tự module cố định khi gộp thành một file. Không trùng tên cấp module.
MODULE_BUNDLE = (
    "errors.py",
    "schema.py",
    "core/models.py",
    "core/text.py",
    "core/stats.py",
    "core/scoring.py",
    "core/grouping.py",
    "core/analysis.py",
    "core/progress.py",
    "io/xlsx.py",
    "io/olm.py",
    "io/generic.py",
    "io/question_table.py",
    "io/registry.py",
    "store/templates.py",
    "store/workbook.py",
    "privacy.py",
    "reports/excel.py",
    "services.py",
    "cli.py",
)

BUNDLE_DOC = '''"""AI – Teacher Loop: lõi tính toán và đọc ghi Sổ theo dõi trong một file.

File này để tải lên môi trường chạy mã của AI trò chuyện (ChatGPT, Gemini, Claude).
Chỉ cần thư viện chuẩn và openpyxl. Không cần mcp hay python-docx.
Sinh bằng `teacher-loop dong-goi`; không sửa tay.

Các hàm chính:
- doc_olm(path), doc_bang_tong_quat(path), doc_file_ket_qua(path): đọc file kết quả.
- doc_bang_cau_hoi(path): đọc bảng câu hỏi.
- cham_diem(ban_ghi, don_vis, luat_cham, don_vi_hop_le): chấm một học sinh; tu_kiem(kq_list): đối chiếu điểm gốc.
- an_danh_file(file_vao, file_ra, file_bang_ma_hoa, ban_ghi_list): ẩn danh file có họ tên, cấp mã, cập nhật Bảng mã hóa.
- phan_tich_ket_qua(ma_bai, ket_qua_list, don_vis, cau_hinh): phân tích một bài.
- chia_nhom_de_xuat(ket_qua_list, don_vis, cau_hinh): chia nhóm; thong_ke_chu_de_theo_hoc_sinh(...), hoc_sinh_can_chu_y(...): điểm yếu và danh sách cần chú ý.
- tinh_tien_bo(...), so_sanh_hai_nhom(...), tong_hop_thoi_gian_theo_cong_viec(...): tiến bộ, so sánh, thời gian.
- SoTheoDoi(path): đọc ghi Sổ theo dõi; tao_so_theo_doi(path), tao_bang_ma_hoa(path): tạo sổ và Bảng mã hóa đúng lược đồ.
- gan_ten_file(...): gắn tên lại để in (chạy trên máy giáo viên).

Ví dụ 5 dòng:
    import json
    from teacher_loop_bundle import doc_olm, doc_bang_cau_hoi, cham_diem, phan_tich_ket_qua, THONG_TIN_MAC_DINH
    du = doc_olm("ket-qua.xlsx"); don_vis, _ = doc_bang_cau_hoi("bang-cau-hoi.xlsx")
    luat = json.loads(THONG_TIN_MAC_DINH["luat_cham"])
    kq = [cham_diem(bg, [d for d in don_vis if d.ma_de == bg.ma_de], luat, du.don_vi_hop_le.get(bg.ma_de)) for bg in du.hoc_sinh]
    pt = phan_tich_ket_qua("bai-1", kq, don_vis, THONG_TIN_MAC_DINH)

Chạy bằng lệnh: python teacher_loop_bundle.py <lệnh> ... (xem --help).
"""'''


def _thu_muc_repo() -> str:
    """Thư mục repo chứa mã nguồn này."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _thu_muc_du_lieu_goi() -> str:
    """Dữ liệu đóng gói kèm khi cài bằng pip (skill, mẫu, file chỉ dẫn)."""
    return os.path.join(os.path.dirname(__file__), "_data")


def _nguon(ten: str) -> str:
    """Tìm trong repo trước, không có thì trong dữ liệu đóng gói kèm."""
    repo = os.path.join(_thu_muc_repo(), ten)
    if os.path.exists(repo):
        return repo
    goi = os.path.join(_thu_muc_du_lieu_goi(), ten)
    if os.path.exists(goi):
        return goi
    raise TeacherLoopError(
        f"Không thấy '{ten}' trong repo hoặc trong dữ liệu đóng gói kèm.",
        "Chạy lệnh trong repo ai-teacher-loop, hoặc cài lại gói đầy đủ.",
    )


def khoi_tao(
    thu_muc: str,
    mon: str = "",
    nam_hoc: str = "",
    lop_thuc_nghiem: str = "",
    lop_doi_chung: str = "",
) -> dict:
    """Tạo thư mục dữ liệu cho giáo viên: Sổ theo dõi, Bảng mã hóa, goc/, an-danh/, ban-in/, bao-cao/, AGENTS.md.

    Không ghi đè file đã có.
    """
    os.makedirs(thu_muc, exist_ok=True)
    da_co: list[str] = []
    so_path = os.path.join(thu_muc, SO_THEO_DOI_FILE)
    if os.path.exists(so_path):
        da_co.append(SO_THEO_DOI_FILE)
    else:
        tao_so_theo_doi(
            so_path,
            {
                "mon": mon,
                "nam_hoc": nam_hoc,
                "lop_thuc_nghiem": lop_thuc_nghiem,
                "lop_doi_chung": lop_doi_chung,
            },
        )
    bmd_path = os.path.join(thu_muc, BANG_MA_HOA_FILE)
    if os.path.exists(bmd_path):
        da_co.append(BANG_MA_HOA_FILE)
    else:
        tao_bang_ma_hoa(bmd_path)
    for con in (THU_MUC_GOC, THU_MUC_AN_DANH, THU_MUC_BAN_IN, THU_MUC_BAO_CAO):
        os.makedirs(os.path.join(thu_muc, con), exist_ok=True)
    agents = os.path.join(thu_muc, AGENTS_THU_MUC_DU_LIEU)
    if os.path.exists(agents):
        da_co.append(AGENTS_THU_MUC_DU_LIEU)
    else:
        shutil.copyfile(_nguon(os.path.join("bo-nho", "AGENTS-thu-muc-du-lieu.md")), agents)
    return {
        "thu_muc_du_lieu": os.path.abspath(thu_muc),
        "so_theo_doi": so_path,
        "bang_ma_hoa": bmd_path,
        "da_co_khong_ghi_de": da_co,
        "canh_bao": ["Điền môn, năm học, lớp thực nghiệm, lớp đối chứng trong sheet ThongTin."],
    }


def cai_skill(dich: str | None = None) -> dict:
    """Chép skill vào thư mục skill cấp người dùng của các agent có trên máy."""
    nguon = _nguon(".agents/skills")
    if dich:
        dich_list = [os.path.expanduser(dich)]
    else:
        dich_list = [os.path.expanduser(d) for d, cha in DICH_SKILL if os.path.isdir(os.path.expanduser(cha))]
        if not dich_list:
            dich_list = [os.path.expanduser(DICH_SKILL[0][0])]
    da_chep = []
    so_skill = 0
    for d in dich_list:
        os.makedirs(d, exist_ok=True)
        for ten in sorted(os.listdir(nguon)):
            src = os.path.join(nguon, ten)
            if not os.path.isdir(src):
                continue
            shutil.copytree(src, os.path.join(d, ten), dirs_exist_ok=True)
            so_skill += 1
        da_chep.append(d)
    return {
        "da_chep_vao": da_chep,
        "so_skill": so_skill,
        "canh_bao": ["Mở phiên agent mới để skill được nạp."],
    }


# --- Gộp bundle ----------------------------------------------------------------------


def _la_main_guard(node: ast.If) -> bool:
    test = node.test
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
        and len(test.comparators) == 1
        and isinstance(test.comparators[0], ast.Constant)
        and test.comparators[0].value == "__main__"
    )


def _ten_cap_module(tree: ast.Module) -> list[str]:
    ten = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            ten.append(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    ten.append(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            ten.append(node.target.id)
    return ten


def _doc_text(path: str) -> str:
    """Đọc file văn bản nguồn, chuẩn hóa xuống dòng về LF để đầu ra giống nhau trên mọi hệ điều hành."""
    with open(path, encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n").replace("\r", "\n")


def tao_bundle(thu_muc_repo: str) -> str:
    """Gộp các module theo thứ tự cố định thành một file Python. Báo lỗi nếu trùng tên cấp module."""
    goc = os.path.join(thu_muc_repo, "src", "teacher_loop")
    imports: list[str] = []
    future: list[str] = []
    bodies: list[tuple[str, str]] = []
    ten_da_co: dict[str, str] = {}
    for rel in MODULE_BUNDLE:
        path = os.path.join(goc, rel)
        if not os.path.exists(path):
            raise TeacherLoopError(
                f"Không thấy module '{rel}' để gộp bundle.",
                "Chạy dong-goi trong repo ai-teacher-loop đầy đủ.",
            )
        src = _doc_text(path)
        tree = ast.parse(src)
        skip: list[tuple[int, int]] = []
        if (
            tree.body
            and isinstance(tree.body[0], ast.Expr)
            and isinstance(tree.body[0].value, ast.Constant)
            and isinstance(tree.body[0].value.value, str)
        ):
            skip.append((tree.body[0].lineno, tree.body[0].end_lineno))
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module and node.module.split(".")[0] == "teacher_loop":
                skip.append((node.lineno, node.end_lineno))
            elif isinstance(node, ast.ImportFrom) and node.module == "__future__":
                line = ast.get_source_segment(src, node)
                if line not in future:
                    future.append(line)
                skip.append((node.lineno, node.end_lineno))
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                line = ast.get_source_segment(src, node)
                if line not in imports:
                    imports.append(line)
                skip.append((node.lineno, node.end_lineno))
            elif isinstance(node, ast.If) and _la_main_guard(node):
                skip.append((node.lineno, node.end_lineno))
        lines = src.splitlines()
        body = "\n".join(
            line for i, line in enumerate(lines, 1) if not any(a <= i <= b for a, b in skip)
        ).strip()
        # Bundle không có python-docx: thay dòng nạp module Word bằng lỗi rõ ràng.
        body = "\n".join(
            line[: len(line) - len(line.lstrip())] + 'raise ImportError("Bản bundle một file không có python-docx")'
            if "# bundle: thay bằng ImportError" in line
            else line
            for line in body.splitlines()
        )
        for name in _ten_cap_module(ast.parse(body)):
            if name in ten_da_co:
                raise TeacherLoopError(
                    f"Gộp bundle: tên cấp module '{name}' trùng ở {ten_da_co[name]} và {rel}.",
                    "Đổi tên hàm hoặc hằng ở một trong hai module để bundle gộp được.",
                )
            ten_da_co[name] = rel
        bodies.append((rel, body))
    phan = [BUNDLE_DOC, ""]
    phan.extend(future)
    phan.append("")
    phan.extend(imports)
    phan.append("")
    for rel, body in bodies:
        phan.append(f"# ===== {rel} " + "=" * max(0, 70 - len(rel)))
        phan.append(body)
        phan.append("")
    phan.append('if __name__ == "__main__":')
    phan.append("    import sys")
    phan.append("")
    phan.append("    sys.exit(main())")
    phan.append("")
    return "\n".join(phan)


# --- llms-full.txt -------------------------------------------------------------------


def _doc_file(path: str) -> str:
    return _doc_text(path).strip()


def tao_llms_full(thu_muc_repo: str) -> str:
    """Gộp AGENTS.md, quy-trinh/, quy-tac/, bo-nho/README.md và mọi skill thành một trang."""
    phan = [
        "# AI – Teacher Loop: toàn bộ hướng dẫn trong một file",
        "",
        "> Sinh bằng `teacher-loop dong-goi`. Không sửa tay. Mỗi phần có tiêu đề ghi đường dẫn gốc.",
        "",
        "## Dành cho AI trò chuyện trên web (ChatGPT, Gemini, Claude)",
        "",
        "File này là đủ. Bạn không cần file nào khác, không cần mạng, không cần giáo viên chạy lệnh hay làm tay.",
        "",
        "- **File có họ tên:** tự ẩn danh ngay trong môi trường chạy mã theo `quy-tac/an-toan.md`: cả hai sheet OLM, cột `Họ tên` thay bằng mã `HS` + 4 chữ số, xóa `Số báo danh`, `Ngày sinh`, `Ghi chú`. Giáo viên gửi kèm Bảng mã hóa thì giữ mã cũ, em mới nhận mã tiếp theo. Không in họ tên, ngày sinh, số báo danh ra chat hay báo cáo. Trả giáo viên Bảng mã hóa để giữ.",
        "- **Tính toán:** có `cong-cu/teacher_loop_bundle.py` thì dùng; không có thì tự viết mã theo đúng công thức trong `quy-tac/` (chấm điểm, phân tích, chia nhóm, tiến bộ, so sánh, thời gian).",
        "- **Sổ theo dõi:** tạo hoặc cập nhật đúng 10 sheet, đúng tên sheet và tên cột ở phần `bo-nho/README.md` dưới đây; không thêm sheet. Chưa có sổ thì tự tạo với cấu hình mặc định, không hỏi.",
        "- **Cuối phiên:** trả Sổ theo dõi và Bảng mã hóa, dặn ngắn: \"Cô lưu 2 file này, lần sau gửi lại kèm bài mới.\"",
        "",
    ]

    def them(duong_dan: str, noi_dung: str) -> None:
        phan.append(f"## {duong_dan}")
        phan.append("")
        phan.append(noi_dung)
        phan.append("")

    them("AGENTS.md", _doc_file(os.path.join(thu_muc_repo, "AGENTS.md")))
    quy_trinh = os.path.join(thu_muc_repo, "quy-trinh")
    if os.path.isdir(quy_trinh):
        files = sorted(f for f in os.listdir(quy_trinh) if f.endswith(".md"))
        files.sort(key=lambda f: (f != "README.md", f))
        for f in files:
            them(f"quy-trinh/{f}", _doc_file(os.path.join(quy_trinh, f)))
    quy_tac = os.path.join(thu_muc_repo, "quy-tac")
    if os.path.isdir(quy_tac):
        for f in sorted(f for f in os.listdir(quy_tac) if f.endswith(".md")):
            them(f"quy-tac/{f}", _doc_file(os.path.join(quy_tac, f)))
    bo_nho = os.path.join(thu_muc_repo, "bo-nho", "README.md")
    if os.path.exists(bo_nho):
        them("bo-nho/README.md", _doc_file(bo_nho))
    skills = os.path.join(thu_muc_repo, ".agents", "skills")
    if os.path.isdir(skills):
        for ten in sorted(os.listdir(skills)):
            thu_muc = os.path.join(skills, ten)
            if not os.path.isdir(thu_muc):
                continue
            skill = os.path.join(thu_muc, "SKILL.md")
            if os.path.exists(skill):
                them(f".agents/skills/{ten}/SKILL.md", _doc_file(skill))
            refs = os.path.join(thu_muc, "references")
            if os.path.isdir(refs):
                for f in sorted(os.listdir(refs)):
                    if os.path.isfile(os.path.join(refs, f)):
                        them(f".agents/skills/{ten}/references/{f}", _doc_file(os.path.join(refs, f)))
    return "\n".join(phan).rstrip() + "\n"


# --- dong-goi ------------------------------------------------------------------------


def dong_goi(thu_muc_repo: str | None = None) -> dict:
    """Sinh lại mọi file tự động trong repo: mau/, cong-cu/teacher_loop_bundle.py, llms-full.txt."""
    repo = os.path.abspath(thu_muc_repo) if thu_muc_repo else _thu_muc_repo()
    if not os.path.isdir(os.path.join(repo, "src", "teacher_loop")):
        raise TeacherLoopError(
            f"'{repo}' không phải thư mục repo ai-teacher-loop.",
            "Trỏ --thu-muc-repo vào thư mục có src/teacher_loop.",
        )
    mau = os.path.join(repo, "mau")
    os.makedirs(mau, exist_ok=True)
    tao_so_theo_doi(os.path.join(mau, SO_THEO_DOI_FILE))
    tao_bang_cau_hoi(os.path.join(mau, BANG_CAU_HOI_FILE))
    tao_bang_ma_hoa(os.path.join(mau, BANG_MA_HOA_FILE))
    cong_cu = os.path.join(repo, "cong-cu")
    os.makedirs(cong_cu, exist_ok=True)
    bundle_path = os.path.join(cong_cu, "teacher_loop_bundle.py")
    with open(bundle_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(tao_bundle(repo))
    llms_path = os.path.join(repo, "llms-full.txt")
    with open(llms_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(tao_llms_full(repo))
    return {
        "mau": [os.path.join(mau, f) for f in (SO_THEO_DOI_FILE, BANG_CAU_HOI_FILE, BANG_MA_HOA_FILE)],
        "bundle": bundle_path,
        "llms_full": llms_path,
    }
