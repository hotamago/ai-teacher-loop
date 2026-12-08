"""Đọc đầu vào: OLM, OLM ẩn danh tay, bảng tổng quát, bảng câu hỏi."""

from __future__ import annotations

import openpyxl
import pytest

from conftest import BANG_CAU_HOI, OLM
from teacher_loop.core.text import phan_loai_danh_tinh
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.generic import doc_bang_tong_quat
from teacher_loop.io.olm import doc_olm, la_olm
from teacher_loop.io.question_table import doc_bang_cau_hoi
from teacher_loop.io.registry import doc_file_ket_qua


def test_doc_olm_co_ban():
    du = doc_olm(OLM)
    assert len(du.hoc_sinh) == 399
    bg = du.hoc_sinh[0]
    assert bg.ho_ten == "Học Sinh Mẫu 001"
    assert bg.lop == "12A1"
    assert bg.ma_de == "0101"
    assert bg.diem_goc == 3.1
    assert bg.tra_loi[("I", "1")] == "A"
    assert bg.dung[("I", "1")] == 0
    assert len(du.don_vi_hop_le["0101"]) == 34


def test_la_olm_va_bang_tong_quat():
    du = doc_olm(OLM)
    assert du.hoc_sinh
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Họ tên", "Lớp", "Câu 1", "Câu 2"])
    ws.append(["HS0001", "12A1", "D", "S"])
    path = "/tmp/khong-dung.xlsx"
    wb.save(path)
    with open(path, "rb"):
        pass
    du2 = doc_bang_tong_quat(path)
    assert len(du2.hoc_sinh) == 1
    assert du2.hoc_sinh[0].dung[("I", "1")] == 1
    assert du2.hoc_sinh[0].dung[("I", "2")] == 0


def test_olm_an_danh_tay_dung_thang_ma(tmp_path):
    wb = openpyxl.load_workbook(OLM)
    ws1 = wb["KếtQuảThi"]
    ws2 = wb["ketquathi_DS"]
    for r in range(4, ws1.max_row + 1):
        ma = f"HS{r - 3:04d}"
        ws1[f"B{r}"] = ma
        ws1[f"C{r}"] = None
        ws1[f"G{r}"] = None
        ws2[f"B{r}"] = ma
        ws2[f"C{r}"] = None
    path = str(tmp_path / "olm-an-danh-tay.xlsx")
    wb.save(path)
    du = doc_olm(path)
    assert du.hoc_sinh[0].ho_ten == "HS0001"
    assert du.hoc_sinh[0].so_bao_danh == ""
    assert phan_loai_danh_tinh([bg.ho_ten for bg in du.hoc_sinh]) == "ma"


def test_olm_lan_lon_ma_va_ten_bao_loi(tmp_path):
    wb = openpyxl.load_workbook(OLM)
    ws1 = wb["KếtQuảThi"]
    ws1["B4"] = "HS0001"
    path = str(tmp_path / "lan-lon.xlsx")
    wb.save(path)
    du = doc_olm(path)
    assert phan_loai_danh_tinh([bg.ho_ten for bg in du.hoc_sinh]) == "hon-hop"


def test_bang_tong_quat_diem_truc_tiep(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Mã HS", "Lớp", "Mã đề", "Điểm", "1", "2", "3"])
    ws.append(["HS0001", "12A1", "D1", 2.5, 1.0, 0.5, 1.0])
    ws.append(["HS0002", "12A1", "D1", 0.5, 0.25, 0.25, 0.0])
    path = str(tmp_path / "diem.xlsx")
    wb.save(path)
    du = doc_bang_tong_quat(path, kieu_gia_tri="diem")
    assert du.hoc_sinh[0].diem_truc_tiep[("I", "1")] == 1.0
    assert du.hoc_sinh[1].dung[("I", "1")] == 1
    assert du.hoc_sinh[1].dung[("I", "3")] == 0


def test_bang_tong_quat_phuong_an_can_dap_an(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Họ tên", "Lớp", "Câu 1"])
    ws.append(["HS0001", "12A1", "A"])
    path = str(tmp_path / "phuong-an.xlsx")
    wb.save(path)
    with pytest.raises(TeacherLoopError):
        doc_bang_tong_quat(path)


def test_bang_tong_quat_phuong_an_co_dap_an(tmp_path):
    from teacher_loop.core.models import DonVi

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Họ tên", "Lớp", "Câu 1"])
    ws.append(["HS0001", "12A1", "A"])
    ws.append(["HS0002", "12A1", "B"])
    path = str(tmp_path / "phuong-an.xlsx")
    wb.save(path)
    du = doc_bang_tong_quat(path, don_vis_tham_khao=[DonVi(ma_de="", phan="I", cau="1", dap_an="A")])
    assert du.hoc_sinh[0].tra_loi[("I", "1")] == "A"
    assert du.hoc_sinh[0].dung[("I", "1")] is None


def test_doc_bang_cau_hoi():
    don_vis, canh_bao = doc_bang_cau_hoi(BANG_CAU_HOI)
    assert len(don_vis) == 272
    assert canh_bao == []
    dv = [d for d in don_vis if d.ma_de == "0101" and d.phan == "II" and d.cau == "1a"][0]
    assert dv.dap_an == "S"


def test_nhan_dang_dinh_dang():
    du = doc_file_ket_qua(OLM)
    assert len(du.hoc_sinh) == 399
    assert la_olm([["Họ tên", "Lớp", "Mã đề thi", "Phần Ⅰ"]])
