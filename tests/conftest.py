"""Dữ liệu dùng chung cho test: đường dẫn fixture, thư mục dữ liệu tạm, file có tên giả.

Fixture phạm vi session tạo một lần dữ liệu đã ẩn danh và đã nhập bài; mỗi test nhận một bản sao
để không phải chấm lại 399 học sinh nhiều lần.
"""

from __future__ import annotations

import os
import shutil

import openpyxl
import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(REPO, "tests", "fixtures")
OLM = os.path.join(FIXTURES, "olm-ket-qua-mau.xlsx")
BANG_CAU_HOI = os.path.join(FIXTURES, "bang-cau-hoi-mau.xlsx")

CAU_HINH_MAU = {
    "mon": "Toán",
    "nam_hoc": "2025-2026",
    "lop_thuc_nghiem": "12A1,12A2",
    "lop_doi_chung": "12B1,12B2",
}


LOP_NHO = ("12A1", "12A2", "12B1", "12B2")


def tao_olm_loc(path: str, cac_lop=LOP_NHO) -> int:
    """Chép fixture, chỉ giữ học sinh của các lớp chỉ định. Trả số học sinh còn lại."""
    wb = openpyxl.load_workbook(OLM)
    ws1 = wb["KếtQuảThi"]
    ws2 = wb["ketquathi_DS"]
    giu = {r for r in range(4, ws1.max_row + 1) if ws1[f"F{r}"].value in cac_lop}
    for r in range(ws1.max_row, 3, -1):
        if r not in giu:
            ws1.delete_rows(r)
            ws2.delete_rows(r)
    wb.save(path)
    return len(giu)


def tao_file_co_ten(path: str, so_hoc_sinh: int | None = None) -> list[str]:
    """Chép fixture OLM, thay mã bằng họ tên giả. Trả danh sách họ tên giả."""
    wb = openpyxl.load_workbook(OLM)
    ws1 = wb["KếtQuảThi"]
    ws2 = wb["ketquathi_DS"]
    cuoi = ws1.max_row if so_hoc_sinh is None else min(ws1.max_row, 3 + so_hoc_sinh)
    ten_list = []
    for r in range(4, cuoi + 1):
        ma = ws1[f"B{r}"].value
        ten = f"Học Sinh Mẫu {str(ma)[-3:]}"
        ten_list.append(ten)
        ws1[f"B{r}"] = ten
        ws2[f"B{r}"] = ten
    if cuoi < ws1.max_row:
        ws1.delete_rows(cuoi + 1, ws1.max_row - cuoi)
        ws2.delete_rows(cuoi + 1, ws2.max_row - cuoi)
    wb.save(path)
    return ten_list


@pytest.fixture(scope="session")
def _goc_an_danh(tmp_path_factory):
    """Tạo một lần: sổ mới + file fixture đã ẩn danh."""
    from teacher_loop.services import an_danh, so_tao

    d = tmp_path_factory.mktemp("goc-an-danh") / "du-lieu"
    d.mkdir()
    so_tao(str(d), CAU_HINH_MAU)
    kq = an_danh(str(d), OLM)
    return str(d), kq["file_an_danh"]


@pytest.fixture(scope="session")
def _goc_da_nhap(_goc_an_danh, tmp_path_factory):
    """Tạo một lần: sổ đã nhập bài giữa kỳ 1 kèm bảng câu hỏi."""
    from teacher_loop.services import nhap_bai

    goc, file_an_danh = _goc_an_danh
    d = tmp_path_factory.mktemp("goc-da-nhap") / "du-lieu"
    shutil.copytree(goc, d)
    nhap_bai(
        str(d),
        os.path.join(str(d), os.path.relpath(file_an_danh, goc)),
        ma_bai="giua-ky-1",
        ten_bai="Giữa kỳ 1",
        ngay="2025-11-20",
        loai="giua-ky",
        file_bang_cau_hoi=BANG_CAU_HOI,
    )
    return str(d)


@pytest.fixture
def thu_muc(tmp_path):
    d = tmp_path / "du-lieu"
    d.mkdir()
    return str(d)


@pytest.fixture
def so_moi(thu_muc):
    from teacher_loop.services import so_tao

    so_tao(thu_muc, CAU_HINH_MAU)
    return thu_muc


@pytest.fixture
def du_lieu_an_danh(_goc_an_danh, tmp_path):
    goc, file_an_danh = _goc_an_danh
    d = tmp_path / "du-lieu"
    shutil.copytree(goc, d)
    return str(d), os.path.join(str(d), os.path.relpath(file_an_danh, goc))


@pytest.fixture
def bai_da_nhap(_goc_da_nhap, tmp_path):
    d = tmp_path / "du-lieu"
    shutil.copytree(_goc_da_nhap, d)
    return str(d)


@pytest.fixture(scope="session")
def _file_co_ten_goc(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("co-ten") / "co-ten.xlsx")
    ten_list = tao_file_co_ten(path)
    return path, ten_list


@pytest.fixture
def file_co_ten(_file_co_ten_goc, tmp_path):
    goc, ten_list = _file_co_ten_goc
    path = str(tmp_path / "co-ten.xlsx")
    shutil.copyfile(goc, path)
    return path, ten_list
