"""Bundle một file: chạy trong tiến trình con với -I, chấm lại khớp 399/399, chạy lệnh không cần Word."""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

from conftest import BANG_CAU_HOI, OLM, REPO

BUNDLE = os.path.join(REPO, "cong-cu", "teacher_loop_bundle.py")


def _chay(args: list[str], cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-I", BUNDLE, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd or REPO,
        timeout=180,
    )


@pytest.fixture(scope="module")
def bundle_co_mat():
    if not os.path.exists(BUNDLE):
        pytest.skip("Chưa sinh cong-cu/teacher_loop_bundle.py (chạy teacher-loop dong-goi).")
    return BUNDLE


def test_bundle_chi_can_thu_vien_chuan_va_openpyxl(bundle_co_mat):
    src = open(BUNDLE, encoding="utf-8").read()
    cap_module = [line for line in src.splitlines() if line and not line[0].isspace()]
    assert not any(line.startswith(("import mcp", "from mcp", "import docx", "from docx")) for line in cap_module)
    assert "openpyxl" in src
    assert "Các hàm chính" in src


def test_bundle_cham_lai_khop_399_tren_399(bundle_co_mat, tmp_path):
    script = tmp_path / "cham.py"
    script.write_text(
        "\n".join(
            [
                "import json, sys",
                f"sys.path.insert(0, {os.path.dirname(BUNDLE)!r})",
                "from teacher_loop_bundle import doc_olm, doc_bang_cau_hoi, cham_diem, tu_kiem, THONG_TIN_MAC_DINH",
                f"du = doc_olm({OLM!r})",
                f"don_vis, _ = doc_bang_cau_hoi({BANG_CAU_HOI!r})",
                "luat = json.loads(THONG_TIN_MAC_DINH['luat_cham'])",
                "kq = [cham_diem(bg, [d for d in don_vis if d.ma_de == bg.ma_de], luat, du.don_vi_hop_le.get(bg.ma_de)) for bg in du.hoc_sinh]",
                "print(len(kq), len(tu_kiem(kq)))",
            ]
        ),
        encoding="utf-8",
    )
    r = subprocess.run(
        [sys.executable, "-I", str(script)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=180,
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "399 0"


def test_bundle_chay_lenh_khong_can_word(bundle_co_mat, tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    r = _chay(["khoi-tao", thu_muc, "--mon", "Toán"])
    assert r.returncode == 0, r.stderr
    r = _chay(["-d", thu_muc, "an-danh", OLM])
    assert r.returncode == 0, r.stderr
    file_an_danh = os.path.join(thu_muc, "an-danh", "olm-ket-qua-mau-an-danh.xlsx")
    r = _chay(["-d", thu_muc, "nhap-bai", file_an_danh, "--ma-bai", "b1", "--bang-cau-hoi", BANG_CAU_HOI])
    assert r.returncode == 0, r.stderr
    assert "399/399" in r.stdout
    r = _chay(["-d", thu_muc, "phan-tich-bai", "b1"])
    assert r.returncode == 0, r.stderr
    assert "399 học sinh" in r.stdout
    r = _chay(["-d", thu_muc, "xuat-bao-cao", "--loai", "bai", "--ma-bai", "b1", "--dinh-dang", "excel"])
    assert r.returncode == 0, r.stderr


def test_bundle_word_bao_loi_ro(bundle_co_mat, tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    _chay(["khoi-tao", thu_muc])
    _chay(["-d", thu_muc, "an-danh", OLM])
    file_an_danh = os.path.join(thu_muc, "an-danh", "olm-ket-qua-mau-an-danh.xlsx")
    _chay(["-d", thu_muc, "nhap-bai", file_an_danh, "--ma-bai", "b1", "--bang-cau-hoi", BANG_CAU_HOI])
    r = _chay(["-d", thu_muc, "xuat-bao-cao", "--loai", "bai", "--ma-bai", "b1", "--dinh-dang", "word"])
    assert r.returncode == 2
    assert "python-docx" in r.stderr


def test_bundle_help(bundle_co_mat):
    r = _chay(["--help"])
    assert r.returncode == 0
    assert "teacher-loop" in r.stdout


def test_bundle_an_danh_roi_cham_dung_ma_va_chia_nhom(bundle_co_mat, tmp_path):
    """Luồng AI web: ẩn danh bằng bundle rồi chấm thẳng; mã lấy từ cột Họ tên, nhóm 351/37/11."""
    script = tmp_path / "web.py"
    script.write_text(
        "\n".join(
            [
                "import json, sys",
                f"sys.path.insert(0, {os.path.dirname(BUNDLE)!r})",
                "from teacher_loop_bundle import (",
                "    an_danh_file, doc_olm, doc_bang_cau_hoi, cham_diem, tu_kiem, chia_nhom_de_xuat,",
                "    tao_bang_ma_hoa, THONG_TIN_MAC_DINH,",
                ")",
                f"bmd = {str(tmp_path / 'bang-ma-hoa.xlsx')!r}",
                "tao_bang_ma_hoa(bmd)",
                f"du = doc_olm({OLM!r})",
                f"ra = {str(tmp_path / 'an-danh.xlsx')!r}",
                "kq_an_danh = an_danh_file(" + f"{OLM!r}, ra, bmd, du.hoc_sinh" + ")",
                "du = doc_olm(ra)",
                f"don_vis, _ = doc_bang_cau_hoi({BANG_CAU_HOI!r})",
                "luat = json.loads(THONG_TIN_MAC_DINH['luat_cham'])",
                "kq = [cham_diem(bg, [d for d in don_vis if d.ma_de == bg.ma_de], luat, du.don_vi_hop_le.get(bg.ma_de)) for bg in du.hoc_sinh]",
                "nhom = chia_nhom_de_xuat(kq, don_vis, THONG_TIN_MAC_DINH)",
                "from collections import Counter",
                "print(kq_an_danh['so_ma_moi'], len(tu_kiem(kq)), all(k.ma_hs.startswith('HS') for k in kq), sorted(Counter(v['nhom'] for v in nhom.values()).items()))",
            ]
        ),
        encoding="utf-8",
    )
    r = subprocess.run(
        [sys.executable, "-I", str(script)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=180,
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "399 0 True [(1, 351), (2, 37), (3, 11)]"
