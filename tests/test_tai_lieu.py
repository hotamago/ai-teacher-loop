"""Rà khớp toàn repo: tool và lệnh có thật, tham số đúng tên, đường dẫn tương đối, skill, dữ liệu nhạy cảm.

Chạy cùng pytest để tài liệu không lệch khỏi mã nguồn sau này.
"""

from __future__ import annotations

import inspect
import os
import pathlib
import re

import openpyxl

from conftest import FIXTURES, REPO
from teacher_loop import mcp_server, schema
from teacher_loop.cli import _tao_parser

SKIP_DIRS = {".venv", ".git", ".pytest_cache", "__pycache__", "dist", "build"}
BINARY_SUFFIX = {".xlsx", ".docx", ".pyc", ".so", ".png", ".jpg", ".zip", ".whl"}

# Khóa kết quả và định danh mã nguồn được nhắc trong tài liệu, ngoài tool, tham số, sheet, cột.
DINH_DANH_THEM = {
    "hoc_sinh_can_chu_y",
    "nhan_nhom",
    "teacher_loop",
    "tmp_path",
    "x_i",
}

# Cờ của công cụ khác xuất hiện cùng dòng với lệnh teacher-loop.
CO_NGOAI = {"--from"}

# Thư mục gốc của repo, dùng để nhận ra đường dẫn tương đối.
THU_MUC_GOC = {
    "quy-trinh",
    "quy-tac",
    "cau-lenh",
    "bo-nho",
    "mau",
    "cong-cu",
    "src",
    "tests",
    "docs",
    "vi-du",
    ".agents",
    "..",
}


def _bo_qua(path) -> bool:
    return any(d in pathlib.Path(path).parts for d in SKIP_DIRS)


def _file_tai_lieu() -> list:
    files = [p for p in _duyet("*.md")]
    files.append(os.path.join(REPO, "llms.txt"))
    return files


def _duyet(mau: str) -> list:
    ket_qua = []
    for goc, thu_muc, ten in os.walk(REPO):
        thu_muc[:] = [d for d in thu_muc if d not in SKIP_DIRS]
        for f in ten:
            if f.endswith(mau.lstrip("*")):
                ket_qua.append(os.path.join(goc, f))
    return sorted(ket_qua)


def _doc(path: str) -> str:
    return open(path, encoding="utf-8").read()


def _mcp_tools() -> dict:
    return {
        ten: fn
        for ten, fn in vars(mcp_server).items()
        if inspect.isfunction(fn) and fn.__module__ == "teacher_loop.mcp_server" and not ten.startswith("_") and ten != "main"
    }


def _cli() -> tuple[set[str], set[str]]:
    """Trả (tên lệnh con, mọi chuỗi cờ như --ma-bai)."""
    parser = _tao_parser()
    lenh: set[str] = set()
    co: set[str] = set()
    for action in parser._actions:
        co.update(action.option_strings)
        if action.dest != "lenh":
            continue
        for ten, sp in action.choices.items():
            lenh.add(ten)
            for a in sp._actions:
                co.update(a.option_strings)
    return lenh, co


def _ham_bundle() -> set[str]:
    """Tên hàm cấp module của bundle: tài liệu được nhắc tới các hàm này."""
    path = os.path.join(REPO, "cong-cu", "teacher_loop_bundle.py")
    if not os.path.exists(path):
        return set()
    import ast

    tree = ast.parse(_doc(path))
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }


def _dinh_danh_hop_le() -> set[str]:
    hop_le = set(DINH_DANH_THEM)
    hop_le.update(_ham_bundle())
    for ten, fn in _mcp_tools().items():
        hop_le.add(ten)
        hop_le.update(inspect.signature(fn).parameters)
    lenh, co = _cli()
    hop_le.update(lenh)
    hop_le.update(c.lstrip("-").replace("-", "_") for c in co)
    hop_le.update(schema.COT)
    for cot in schema.COT.values():
        hop_le.update(cot)
    hop_le.update(schema.THONG_TIN_MAC_DINH)
    hop_le.update(schema.COT_MA_HOA)
    hop_le.update(schema.COT_BANG_CAU_HOI.values())
    for nhom in (schema.LOAI_BAI, schema.MUC_DO, schema.CACH_CHIA_NHOM, schema.KIEU_LUAT_CHAM, schema.CACH_LAM, schema.XU_HUONG):
        hop_le.update(nhom)
    hop_le.update({"kieu", "diem", "bang_diem", "khoa", "gia_tri", "ten", "dung", "tra_loi"})
    return hop_le


def test_moi_tool_va_lenh_nhac_trong_tai_lieu_deu_co_that():
    hop_le = _dinh_danh_hop_le()
    lenh, co = _cli()
    sai = []
    for path in _file_tai_lieu():
        s = _doc(path)
        for token in re.findall(r"`([^`\n]+)`", s):
            if re.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)+", token) and token not in hop_le:
                sai.append(f"{os.path.relpath(path, REPO)}: `{token}`")
        for m in re.finditer(r"(?<![/\w-])teacher-loop\s+([a-z][a-z0-9-]*)", s):
            if m.group(1) not in lenh:
                sai.append(f"{os.path.relpath(path, REPO)}: lệnh teacher-loop {m.group(1)}")
        for m in re.finditer(r"teacher_loop_bundle\.py\s+([a-z][a-z0-9-]*)", s):
            # Chỉ kiểm token trông như tên lệnh (có gạch ngang); từ tiếng Việt không có gạch ngang.
            if "-" in m.group(1) and m.group(1) not in lenh:
                sai.append(f"{os.path.relpath(path, REPO)}: bundle {m.group(1)}")
        # Khối mã có lệnh teacher-loop: kiểm mọi cờ trong khối, kể cả dòng nối bằng \.
        for khoi in re.findall(r"```[^\n]*\n(.*?)```", s, re.S):
            if not re.search(r"(?<![/\w-])teacher-loop\s", khoi):
                continue
            for flag in re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)", khoi):
                if flag not in co and flag not in CO_NGOAI:
                    sai.append(f"{os.path.relpath(path, REPO)}: cờ {flag} trong khối mã")
    assert not sai, "Tài liệu nhắc tool, lệnh hoặc cờ không có thật:\n" + "\n".join(sorted(set(sai)))


def test_moi_tool_mcp_co_lenh_cung_ten():
    lenh, _ = _cli()
    thieu = [ten for ten in _mcp_tools() if ten.replace("_", "-") not in lenh]
    assert not thieu, f"Tool MCP chưa có lệnh cùng tên: {thieu}"


def test_duong_dan_tuong_doi_trong_tai_lieu_co_that():
    sai = []
    for path in _file_tai_lieu():
        s = _doc(path)
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", s):
            dich = m.group(1).strip().split("#")[0]
            if not dich or dich.startswith(("http://", "https://", "mailto:")):
                continue
            if not os.path.exists(os.path.join(os.path.dirname(path), dich)):
                sai.append(f"{os.path.relpath(path, REPO)}: link {dich}")
        for token in re.findall(r"`([^`\n]+)`", s):
            if not _la_duong_dan(token):
                continue
            ung_vien = [os.path.join(REPO, token), os.path.join(os.path.dirname(path), token)]
            if not any(os.path.exists(p) for p in ung_vien):
                sai.append(f"{os.path.relpath(path, REPO)}: đường dẫn {token}")
    assert not sai, "Đường dẫn tương đối trỏ tới file không có thật:\n" + "\n".join(sorted(set(sai)))


def _la_duong_dan(token: str) -> bool:
    """Đường dẫn tương đối kiểu repo: có thư mục gốc quen thuộc, không phải công thức hay lệnh."""
    if "/" not in token or token.startswith(("~", "/", "http", "git+", "%", "#")):
        return False
    if any(ch in token for ch in (" ", "<", ">", "*", "|", "(", ")", "=", "×", "−", "≥", "+", "YYYY")):
        return False
    phan = token.rstrip("/").split("/")
    return phan[0] in THU_MUC_GOC


def test_skill_frontmatter_hop_le():
    thu_muc_skill = os.path.join(REPO, ".agents", "skills")
    ten_da_co = set()
    for ten in sorted(os.listdir(thu_muc_skill)):
        path = os.path.join(thu_muc_skill, ten, "SKILL.md")
        assert os.path.exists(path), f"Skill '{ten}' thiếu SKILL.md"
        s = _doc(path)
        assert s.startswith("---\n"), f"Skill '{ten}' thiếu frontmatter"
        frontmatter = s.split("---\n", 2)[1]
        truong = {}
        for dong in frontmatter.splitlines():
            if ":" in dong:
                k, v = dong.split(":", 1)
                truong[k.strip()] = v.strip()
        assert truong.get("name") == ten, f"Skill '{ten}': name phải trùng tên thư mục, đang là '{truong.get('name')}'"
        assert re.fullmatch(r"[a-z0-9-]+", ten), f"Skill '{ten}': tên phải chữ thường, ngăn bằng gạch ngang"
        assert truong.get("description"), f"Skill '{ten}' thiếu description"
        assert ten not in ten_da_co, f"Skill trùng tên: {ten}"
        ten_da_co.add(ten)


def test_khong_co_du_lieu_nhay_cam_trong_file_van_ban():
    mau_cam = {
        "đường dẫn máy cá nhân": re.compile("/" + r"home/|C:\\\\Users\\\\|/Users/[A-Za-z]"),
        "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
        "số điện thoại": re.compile(r"(?<![\w.-])0\d{9,10}(?![\w.-])|\+84\d{9}"),
    }
    sai = []
    for path in _duyet("*"):
        if _bo_qua(path) or os.path.splitext(path)[1] in BINARY_SUFFIX:
            continue
        if os.path.basename(path) == "uv.lock":
            continue
        try:
            s = _doc(path)
        except UnicodeDecodeError:
            continue
        for ten, rx in mau_cam.items():
            for m in rx.finditer(s):
                sai.append(f"{os.path.relpath(path, REPO)}: {ten} {m.group(0)!r}")
    assert not sai, "File chứa dữ liệu nhạy cảm:\n" + "\n".join(sorted(set(sai)))


def test_fixture_chi_dung_ten_gia():
    wb = openpyxl.load_workbook(os.path.join(FIXTURES, "olm-ket-qua-mau.xlsx"))
    ws = wb["KếtQuảThi"]
    ten = [ws[f"B{r}"].value for r in range(4, ws.max_row + 1) if ws[f"B{r}"].value]
    assert ten, "Fixture không có dòng học sinh"
    sai = [t for t in ten if not re.fullmatch(r"Học Sinh Mẫu \d{3}", str(t))]
    assert not sai, f"Fixture chứa tên không phải tên giả: {sai[:5]}"


def test_xlsx_trong_repo_khong_co_ten_nguoi_that():
    """Ô nào trông như họ tên người (2–5 từ viết hoa) mà không phải tên giả thì báo."""
    mau_ten = re.compile(r"^[A-ZĐ][a-zà-ỹ]+(?:\s+[A-ZĐ][a-zà-ỹ]+){1,4}$")
    sai = []
    for path in _duyet("*.xlsx"):
        if _bo_qua(path):
            continue
        wb = openpyxl.load_workbook(path, read_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for o in row:
                    if isinstance(o, str) and mau_ten.fullmatch(o.strip()) and not o.startswith("Học Sinh Mẫu"):
                        sai.append(f"{os.path.relpath(path, REPO)}: {o!r}")
        wb.close()
    assert not sai, "File Excel chứa chuỗi giống họ tên người thật:\n" + "\n".join(sorted(set(sai)))


def _bang_luoc_do_trong_md(path: str) -> dict[str, tuple[str, ...]]:
    """Đọc bảng lược đồ Sổ theo dõi trong file .md: | `Sheet` | `cột`, `cột` |."""
    ket_qua = {}
    for dong in _doc(path).splitlines():
        m = re.fullmatch(r"\|\s*`([A-Za-z]+)`\s*\|\s*(.+?)\s*\|", dong)
        if not m:
            continue
        cot = tuple(re.findall(r"`([a-z_]+)`", m.group(2)))
        if cot:
            ket_qua[m.group(1)] = cot
    return ket_qua


def test_bo_nho_co_du_luoc_do_10_sheet_khop_schema():
    luoc_do = _bang_luoc_do_trong_md(os.path.join(REPO, "bo-nho", "README.md"))
    assert set(luoc_do) == set(schema.COT), "bo-nho/README.md phải có đúng 10 sheet như schema.py"
    for ten, cot in schema.COT.items():
        assert luoc_do[ten] == cot, f"bo-nho/README.md: cột sheet {ten} lệch schema.py"


def test_llms_full_co_phan_cho_ai_web_va_du_luoc_do_cong_thuc():
    path = os.path.join(REPO, "llms-full.txt")
    if not os.path.exists(path):
        pytest.skip("Chưa sinh llms-full.txt (chạy teacher-loop dong-goi).")
    s = _doc(path)
    assert "## Dành cho AI trò chuyện trên web" in s
    assert "không cần file nào khác" in s
    assert "tự ẩn danh" in s
    assert "Bảng mã hóa" in s
    luoc_do = _bang_luoc_do_trong_md(path)
    for ten, cot in schema.COT.items():
        assert luoc_do.get(ten) == cot, f"llms-full.txt thiếu hoặc lệch lược đồ sheet {ten}"
    for cong_thuc in (
        "dung_sai_4y",
        "STDEV.S",
        "floor(t × (N−1) / L + 0,5) + 1",
        "ty_le = so_don_vi_dung / so_don_vi",
        "ΔX = X_sau − X_trước",
        "(T_truoc − T_sau) / T_truoc",
    ):
        assert cong_thuc in s, f"llms-full.txt thiếu công thức: {cong_thuc}"


def test_tai_lieu_khong_bat_ai_dung_khi_file_con_ten():
    """Luồng web: AI tự ẩn danh, không dừng, không bắt giáo viên chạy lệnh hay làm tay."""
    cam = (
        "từ chối phân tích",
        "không nhận file có tên",
        "Dừng, không phân tích",
        "đừng phân tích file đó",
        "không bao giờ đưa cho AI trò chuyện",
        "hướng dẫn giáo viên làm 8 bước",
    )
    sai = []
    for path in _file_tai_lieu():
        s = _doc(path)
        for cau in cam:
            if cau in s:
                sai.append(f"{os.path.relpath(path, REPO)}: {cau!r}")
    assert not sai, "Tài liệu còn câu bắt AI dừng hoặc bắt giáo viên làm tay:\n" + "\n".join(sorted(set(sai)))


def test_quy_tac_an_toan_co_luong_web_tu_an_danh():
    s = _doc(os.path.join(REPO, "quy-tac", "an-toan.md"))
    for cau in (
        "ẩn danh ngay",
        "không dừng",
        "trả Bảng mã hóa",
        "giữ mã cũ",
        "tắt chia sẻ dữ liệu để huấn luyện",
        "Gắn tên lại để in",
    ):
        assert cau in s, f"quy-tac/an-toan.md thiếu: {cau}"
    skill = _doc(os.path.join(REPO, ".agents", "skills", "an-toan-du-lieu", "SKILL.md")).lower()
    for cau in ("không dừng", "trả bảng mã hóa", "giữ mã cũ", "gắn tên lại để in"):
        assert cau in skill, f"skill an-toan-du-lieu thiếu: {cau}"
