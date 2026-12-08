"""Vòng đầy đủ qua CLI: khoi-tao, an-danh, nhap-bai, phan-tich-bai, chia-nhom, ghi-quyet-dinh, xuat-bao-cao, gan-ten."""

from __future__ import annotations

import json
import os

import docx
import openpyxl

from conftest import BANG_CAU_HOI, tao_olm_loc
from teacher_loop.cli import main


def _chay(capsys, *argv) -> tuple[int, str]:
    ma = main(list(argv))
    out = capsys.readouterr()
    return ma, out.out + out.err


def test_vong_day_du_qua_cli(tmp_path, capsys):
    thu_muc = str(tmp_path / "du-lieu")
    file_olm = str(tmp_path / "olm-nho.xlsx")
    so_hoc_sinh = tao_olm_loc(file_olm)
    ma, out = _chay(
        capsys,
        "khoi-tao",
        thu_muc,
        "--mon",
        "Toán",
        "--nam-hoc",
        "2025-2026",
        "--lop-thuc-nghiem",
        "12A1,12A2",
        "--lop-doi-chung",
        "12B1,12B2",
    )
    assert ma == 0, out
    assert os.path.exists(os.path.join(thu_muc, "so-theo-doi.xlsx"))
    assert os.path.exists(os.path.join(thu_muc, "bang-ma-hoa.xlsx"))
    assert os.path.exists(os.path.join(thu_muc, "AGENTS.md"))
    assert os.path.isdir(os.path.join(thu_muc, "goc"))
    assert os.path.isdir(os.path.join(thu_muc, "an-danh"))
    assert os.path.isdir(os.path.join(thu_muc, "ban-in"))
    assert os.path.isdir(os.path.join(thu_muc, "bao-cao"))

    ma, out = _chay(capsys, "-d", thu_muc, "an-danh", file_olm)
    assert ma == 0, out
    file_an_danh = os.path.join(thu_muc, "an-danh", "olm-nho-an-danh.xlsx")
    assert os.path.exists(file_an_danh)
    assert os.path.exists(os.path.join(thu_muc, "goc", "olm-nho.xlsx"))
    assert f"so_ma_moi: {so_hoc_sinh}" in out

    ma, out = _chay(
        capsys,
        "-d",
        thu_muc,
        "nhap-bai",
        file_an_danh,
        "--ma-bai",
        "giua-ky-1",
        "--ten",
        "Giữa kỳ 1",
        "--ngay",
        "2025-11-20",
        "--loai",
        "giua-ky",
        "--bang-cau-hoi",
        BANG_CAU_HOI,
    )
    assert ma == 0, out
    assert f"khop_diem_goc: {so_hoc_sinh}/{so_hoc_sinh}" in out

    ma, out = _chay(capsys, "-d", thu_muc, "phan-tich-bai", "giua-ky-1")
    assert ma == 0, out
    assert f"{so_hoc_sinh} học sinh" in out
    assert "Điểm nghẽn" in out

    ma, out = _chay(capsys, "-d", thu_muc, "chia-nhom", "giua-ky-1")
    assert ma == 0, out
    assert f"so_hoc_sinh: {so_hoc_sinh}" in out

    ma, out = _chay(
        capsys,
        "-d",
        thu_muc,
        "ghi-quyet-dinh",
        "--ma-bai",
        "giua-ky-1",
        "--ma-hs",
        "HS0001",
        "--nhom-gv",
        "3",
        "--nguoi-quyet-dinh",
        "GV",
    )
    assert ma == 0, out
    assert "so_dong_da_ghi: 1" in out

    ma, out = _chay(
        capsys,
        "-d",
        thu_muc,
        "xuat-bao-cao",
        "--loai",
        "bai",
        "--ma-bai",
        "giua-ky-1",
        "--dinh-dang",
        "word",
        "--ket-luan",
        "Lớp yếu phần III.",
    )
    assert ma == 0, out
    file_word = json.loads(out)["file"] if out.strip().startswith("{") else None
    assert file_word is None  # mặc định in tiếng Việt, không phải JSON
    bao_cao = os.path.join(thu_muc, "bao-cao")
    file_word = [f for f in os.listdir(bao_cao) if f.endswith(".docx")][0]
    file_word = os.path.join(bao_cao, file_word)
    d = docx.Document(file_word)
    assert any("Lớp yếu phần III." in p.text for p in d.paragraphs)
    assert len(d.tables) >= 4

    ma, out = _chay(
        capsys, "-d", thu_muc, "xuat-bao-cao", "--loai", "bai", "--ma-bai", "giua-ky-1", "--dinh-dang", "excel"
    )
    assert ma == 0, out
    file_excel = [f for f in os.listdir(bao_cao) if f.endswith(".xlsx")][0]
    wb = openpyxl.load_workbook(os.path.join(bao_cao, file_excel))
    assert "TheoLop" in wb.sheetnames
    assert "HocSinh" in wb.sheetnames

    ma, out = _chay(capsys, "-d", thu_muc, "gan-ten", file_word, "--ra", os.path.join(bao_cao, "ban-in.docx"))
    assert ma == 0, out
    assert "so_lan_thay:" in out
    d = docx.Document(os.path.join(bao_cao, "ban-in.docx"))
    text = "\n".join(p.text for p in d.paragraphs)
    assert "Học Sinh Mẫu 001" in text
    assert "HS0001" not in text


def test_cli_json_va_loi_ma_2(tmp_path, capsys):
    ma, out = _chay(capsys, "--json", "-d", str(tmp_path), "so-doc")
    assert ma == 2
    assert "Lỗi:" in out
    assert "Cách sửa:" in out

    thu_muc = str(tmp_path / "du-lieu")
    ma, out = _chay(capsys, "--json", "khoi-tao", thu_muc)
    assert ma == 0
    kq = json.loads(out)
    assert kq["so_theo_doi"].endswith("so-theo-doi.xlsx")


def test_cli_help(capsys):
    import pytest

    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for lenh in (
        "khoi-tao",
        "cai-skill",
        "dong-goi",
        "so-tao",
        "so-doc",
        "an-danh",
        "gan-ten",
        "nhap-bai",
        "kiem-bang-cau-hoi",
        "cap-nhat-bang-cau-hoi",
        "phan-tich-bai",
        "chia-nhom",
        "ghi-quyet-dinh",
        "ghi-can-thiep",
        "tien-bo",
        "so-sanh-lop",
        "ghi-thoi-gian",
        "tong-hop-thoi-gian",
        "xuat-bao-cao",
    ):
        assert lenh in out
