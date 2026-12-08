"""dong-goi: file sinh ra trùng file trong repo; đầu ra ổn định qua hai lần chạy."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys

import openpyxl
import pytest

from conftest import REPO

MAU = os.path.join(REPO, "mau")
BUNDLE = os.path.join(REPO, "cong-cu", "teacher_loop_bundle.py")
LLMS_FULL = os.path.join(REPO, "llms-full.txt")


def _sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _chay_dong_goi(repo: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "teacher_loop.cli", "dong-goi", "--thu-muc-repo", repo],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO,
        timeout=180,
    )


def _khac_nhau(moi: str, cu: str) -> str:
    """Mô tả chỗ khác giữa hai file để biết nguyên nhân khi CI trên hệ điều hành khác báo lỗi."""
    if not moi.endswith((".xlsx", ".docx")):
        return "nội dung khác"
    import zipfile

    with zipfile.ZipFile(moi) as a, zipfile.ZipFile(cu) as b:
        ta = {i.filename: i for i in a.infolist()}
        tb = {i.filename: i for i in b.infolist()}
        if list(ta) != list(tb):
            return f"danh sách mục khác: {list(ta)} != {list(tb)}"
        khac = []
        for ten, ia in ta.items():
            ib = tb[ten]
            if a.read(ten) != b.read(ten):
                khac.append(f"{ten}: nội dung")
            elif (ia.compress_type, ia.create_system, ia.external_attr, ia.date_time) != (
                ib.compress_type, ib.create_system, ib.external_attr, ib.date_time
            ):
                khac.append(f"{ten}: thuộc tính zip")
        return "; ".join(khac) or "chỉ khác byte nén"


def test_dong_goi_sinh_file_trung_repo(tmp_path):
    """File sinh ra phải trùng file trong repo. Đỏ khi worker A, C còn đang viết tài liệu."""
    repo = str(tmp_path / "repo")
    shutil.copytree(
        REPO,
        repo,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "tests"),
    )
    r = _chay_dong_goi(repo)
    assert r.returncode == 0, r.stderr
    for rel in ("mau/so-theo-doi.xlsx", "mau/bang-cau-hoi.xlsx", "mau/bang-ma-hoa.xlsx",
                "cong-cu/teacher_loop_bundle.py", "llms-full.txt"):
        moi = os.path.join(repo, rel)
        cu = os.path.join(REPO, rel)
        assert os.path.exists(moi), rel
        assert os.path.exists(cu), f"{rel} chưa có trong repo; chạy uv run teacher-loop dong-goi"
        assert _sha(moi) == _sha(cu), (
            f"{rel} khác với file trong repo ({_khac_nhau(moi, cu)}); chạy uv run teacher-loop dong-goi"
        )


def test_dong_goi_on_dinh_hai_lan(tmp_path):
    repo = str(tmp_path / "repo")
    shutil.copytree(
        REPO,
        repo,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "tests"),
    )
    r = _chay_dong_goi(repo)
    assert r.returncode == 0, r.stderr
    lan1 = {rel: _sha(os.path.join(repo, rel)) for rel in ("mau/so-theo-doi.xlsx", "mau/bang-cau-hoi.xlsx",
                                                           "mau/bang-ma-hoa.xlsx", "cong-cu/teacher_loop_bundle.py",
                                                           "llms-full.txt")}
    r = _chay_dong_goi(repo)
    assert r.returncode == 0, r.stderr
    lan2 = {rel: _sha(os.path.join(repo, rel)) for rel in lan1}
    assert lan1 == lan2


def test_mau_so_theo_doi_co_du_sheet_va_thong_tin():
    path = os.path.join(MAU, "so-theo-doi.xlsx")
    if not os.path.exists(path):
        pytest.skip("Chưa sinh mau/so-theo-doi.xlsx")
    wb = openpyxl.load_workbook(path)
    from teacher_loop.schema import COT, SHEET_THONG_TIN, THONG_TIN_MAC_DINH, THU_TU_SHEET

    assert wb.sheetnames == list(THU_TU_SHEET)
    for ten in THU_TU_SHEET:
        header = [c.value for c in wb[ten][1]]
        assert tuple(header) == COT[ten], ten
    thong_tin = {r[0]: r[1] for r in wb[SHEET_THONG_TIN].iter_rows(min_row=2, values_only=True)}
    assert thong_tin["phien_ban_so"] == THONG_TIN_MAC_DINH["phien_ban_so"]
    assert thong_tin["luat_cham"] == THONG_TIN_MAC_DINH["luat_cham"]
    assert wb[SHEET_THONG_TIN].freeze_panes == "A2"


def test_mau_bang_cau_hoi_va_bang_ma_hoa():
    from teacher_loop.schema import COT_BANG_CAU_HOI, COT_MA_HOA

    path = os.path.join(MAU, "bang-cau-hoi.xlsx")
    if not os.path.exists(path):
        pytest.skip("Chưa sinh mau/bang-cau-hoi.xlsx")
    wb = openpyxl.load_workbook(path)
    assert tuple(c.value for c in wb["BangCauHoi"][1]) == tuple(COT_BANG_CAU_HOI)
    path = os.path.join(MAU, "bang-ma-hoa.xlsx")
    wb = openpyxl.load_workbook(path)
    assert tuple(c.value for c in wb["MaHoa"][1]) == COT_MA_HOA


def test_llms_full_gop_du_skill_va_references():
    if not os.path.exists(LLMS_FULL):
        pytest.skip("Chưa sinh llms-full.txt")
    noi_dung = open(LLMS_FULL, encoding="utf-8").read()
    skills = os.path.join(REPO, ".agents", "skills")
    for ten in sorted(os.listdir(skills)):
        if os.path.isdir(os.path.join(skills, ten)):
            assert f".agents/skills/{ten}/SKILL.md" in noi_dung, ten
    refs = os.path.join(skills, "ra-de-kiem-tra", "references")
    if os.path.isdir(refs):
        for f in os.listdir(refs):
            assert f".agents/skills/ra-de-kiem-tra/references/{f}" in noi_dung
    assert "## AGENTS.md" in noi_dung
    assert "## quy-trinh/README.md" in noi_dung


def test_dong_goi_tu_nguon_crlf_ra_file_giong_het(tmp_path):
    """Nguồn checkout Windows (CRLF) phải sinh ra file giống hệt nguồn LF."""
    repo = str(tmp_path / "repo")
    shutil.copytree(
        REPO,
        repo,
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "tests"),
    )
    for goc, _, ten in os.walk(repo):
        for f in ten:
            if not f.endswith((".md", ".py", ".txt")):
                continue
            path = os.path.join(goc, f)
            with open(path, "rb") as fh:
                data = fh.read()
            data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            with open(path, "wb") as fh:
                fh.write(data)
    r = _chay_dong_goi(repo)
    assert r.returncode == 0, r.stderr
    for rel in ("mau/so-theo-doi.xlsx", "mau/bang-cau-hoi.xlsx", "mau/bang-ma-hoa.xlsx",
                "cong-cu/teacher_loop_bundle.py", "llms-full.txt"):
        moi, cu = os.path.join(repo, rel), os.path.join(REPO, rel)
        assert _sha(moi) == _sha(cu), f"{rel}: {_khac_nhau(moi, cu)}"


def test_on_dinh_zip_bo_thuoc_tinh_phu_thuoc_he_dieu_hanh(tmp_path):
    """Hai zip chỉ khác thuộc tính của hệ điều hành (như Windows và Linux) phải ra byte giống hệt."""
    import zipfile

    from teacher_loop.store.templates import on_dinh_zip

    duong_dan = []
    for i, (he, quyen) in enumerate(((0, 0x20), (3, 0o100600 << 16))):
        path = str(tmp_path / f"{i}.xlsx")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            info = zipfile.ZipInfo("xl/worksheets/sheet1.xml", date_time=(2026, 12, 8, 12, i, 0))
            info.create_system = he
            info.external_attr = quyen
            z.writestr(info, b"<worksheet/>")
        on_dinh_zip(path, nen=False)
        duong_dan.append(path)
    assert _sha(duong_dan[0]) == _sha(duong_dan[1])
    with zipfile.ZipFile(duong_dan[0]) as z:
        (info,) = z.infolist()
    assert (info.create_system, info.external_attr, info.compress_type) == (3, 0o100644 << 16, zipfile.ZIP_STORED)
