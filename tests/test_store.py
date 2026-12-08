"""Sổ theo dõi: tạo, đọc, ghi, không xóa dòng cũ, NhatKy, nhập lại giữ nhom_gv."""

from __future__ import annotations

import os

import pytest

from conftest import BANG_CAU_HOI, CAU_HINH_MAU
from teacher_loop.errors import TeacherLoopError
from teacher_loop.schema import (
    SHEET_BAI_KIEM_TRA,
    SHEET_KET_QUA,
    SHEET_NHAT_KY,
    SHEET_THONG_TIN,
    SO_THEO_DOI_FILE,
)
from teacher_loop.services import ghi_quyet_dinh, nhap_bai, so_doc, so_tao
from teacher_loop.store.workbook import SoTheoDoi


def test_so_tao_co_du_sheet_va_cau_hinh(thu_muc):
    so_tao(thu_muc, CAU_HINH_MAU)
    so = SoTheoDoi(os.path.join(thu_muc, SO_THEO_DOI_FILE))
    assert so.doc_thong_tin()["mon"] == "Toán"
    assert so.doc_thong_tin()["lop_thuc_nghiem"] == "12A1,12A2"
    assert so.doc_sheet(SHEET_NHAT_KY)[0]["viec"] == "so_tao"


def test_so_tao_khong_ghi_de(thu_muc):
    so_tao(thu_muc, CAU_HINH_MAU)
    with pytest.raises(TeacherLoopError):
        so_tao(thu_muc, CAU_HINH_MAU)


def test_ghi_dong_ghi_de_dung_dong_va_them_nhat_ky(thu_muc):
    so_tao(thu_muc, CAU_HINH_MAU)
    so = SoTheoDoi(os.path.join(thu_muc, SO_THEO_DOI_FILE))
    so.ghi_dong(SHEET_BAI_KIEM_TRA, {"ma_bai": "b1", "ten": "Bài 1", "ngay": "2025-11-01"})
    so.ghi_dong(SHEET_BAI_KIEM_TRA, {"ma_bai": "b1", "ten": "Bài 1 sửa", "ngay": "2025-11-02"})
    so.ghi_nhat_ky("sua_bai", "Sửa tên bài")
    so.luu()
    bai = so.doc_sheet(SHEET_BAI_KIEM_TRA)
    assert len(bai) == 1
    assert bai[0]["ten"] == "Bài 1 sửa"
    assert len(so.doc_sheet(SHEET_NHAT_KY)) == 2


def test_nhap_bai_ghi_du_sheet_va_khong_co_ten(bai_da_nhap):
    so = SoTheoDoi(os.path.join(bai_da_nhap, SO_THEO_DOI_FILE))
    assert len(so.doc_sheet(SHEET_KET_QUA)) == 399
    assert len(so.doc_sheet("TraLoi")) == 399 * 34
    assert len(so.doc_sheet("CauHoi")) == 272
    assert len(so.doc_sheet("HocSinh")) == 399
    # Không có họ tên trong sổ
    for dong in so.doc_sheet("HocSinh"):
        assert dong["ma_hs"].startswith("HS")


def test_nhap_lai_cung_bai_giu_nhom_gv(bai_da_nhap):
    from conftest import OLM

    ghi_quyet_dinh(bai_da_nhap, ma_bai="giua-ky-1", ma_hs="HS0001", nhom_gv=3, nguoi_quyet_dinh="GV")
    so = SoTheoDoi(os.path.join(bai_da_nhap, SO_THEO_DOI_FILE))
    truoc = len(so.doc_sheet(SHEET_KET_QUA))
    nhap_bai(
        bai_da_nhap,
        OLM,
        ma_bai="giua-ky-1",
        ten_bai="Giữa kỳ 1",
        ngay="2025-11-20",
        loai="giua-ky",
        file_bang_cau_hoi=BANG_CAU_HOI,
        file_bang_ma_hoa=os.path.join(bai_da_nhap, "bang-ma-hoa.xlsx"),
    )
    so = SoTheoDoi(os.path.join(bai_da_nhap, SO_THEO_DOI_FILE))
    ket_qua = so.doc_sheet(SHEET_KET_QUA)
    assert len(ket_qua) == truoc  # thay dữ liệu bài đó, không nhân đôi
    hs1 = [d for d in ket_qua if d["ma_hs"] == "HS0001"][0]
    assert hs1["nhom_gv"] == 3


def test_nhap_bai_lech_diem_goc_thi_dung(du_lieu_an_danh, tmp_path):
    import openpyxl

    thu_muc, file_an_danh = du_lieu_an_danh
    wb = openpyxl.load_workbook(file_an_danh)
    ws = wb["KếtQuảThi"]
    ws["L4"] = 9.9  # điểm gốc sai
    path = str(tmp_path / "sai-diem.xlsx")
    wb.save(path)
    with pytest.raises(TeacherLoopError) as exc:
        nhap_bai(thu_muc, path, ma_bai="b1")
    assert "lệch điểm gốc" in str(exc.value)


def test_so_doc_tom_tat(bai_da_nhap):
    kq = so_doc(bai_da_nhap)
    assert kq["so_hoc_sinh"] == 399
    assert kq["cac_bai"][0]["ma_bai"] == "giua-ky-1"
    assert kq["cac_bai"][0]["da_phan_tich"] is False
    assert any("chưa phân tích" in v for v in kq["viec_con_do"])


def test_so_doc_sheet_co_loc(bai_da_nhap):
    kq = so_doc(bai_da_nhap, sheet=SHEET_KET_QUA, loc={"ma_hs": "HS0001"})
    assert kq["so_dong"] == 1
    assert kq["dong"][0]["ma_hs"] == "HS0001"
