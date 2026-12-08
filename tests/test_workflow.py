"""Hai bài giả lập từ fixture: tiến bộ, so sánh thực nghiệm – đối chứng, báo cáo Word/Excel."""

from __future__ import annotations

import os

import docx
import openpyxl
import pytest

from conftest import BANG_CAU_HOI, CAU_HINH_MAU, OLM, tao_olm_loc
from teacher_loop.services import (
    an_danh,
    ghi_thoi_gian,
    nhap_bai,
    phan_tich_bai,
    so_sanh_lop,
    so_tao,
    tien_bo,
    tong_hop_thoi_gian,
    xuat_bao_cao,
)


def _tao_bai_sau(path: str, them_diem_cho: set[str], nguon: str = OLM) -> None:
    """Chép fixture, đổi một số ô S thành D cho học sinh lớp chỉ định, tính lại điểm gốc.

    Điểm gốc tính lại theo đúng luật chấm mặc định để bài giả lập tự kiểm được.
    """
    from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

    wb = openpyxl.load_workbook(nguon)
    ws1 = wb["KếtQuảThi"]
    ws2 = wb["ketquathi_DS"]
    p1 = [gl(i) for i in range(ci("M"), ci("X") + 1)]
    p2 = [gl(i) for i in range(ci("BA"), ci("BP") + 1)]
    p3 = [gl(i) for i in range(ci("CG"), ci("CL") + 1)]
    bang = [0, 0.1, 0.25, 0.5, 1.0]
    for r in range(4, ws1.max_row + 1):
        lop = ws1[f"F{r}"].value
        if lop not in them_diem_cho:
            continue
        doi = 0
        for col in ("M", "N", "O", "P", "Q", "R", "CG", "CH", "CI"):
            if ws2[f"{col}{r}"].value == "S":
                ws2[f"{col}{r}"] = "D"
                doi += 1
                if doi >= 6:
                    break
        diem = sum(0.25 for c in p1 if ws2[f"{c}{r}"].value == "D")
        for q in range(4):
            n = sum(1 for c in p2[q * 4 : (q + 1) * 4] if ws2[f"{c}{r}"].value == "D")
            diem += bang[n]
        diem += sum(0.5 for c in p3 if ws2[f"{c}{r}"].value == "D")
        ws1[f"L{r}"] = round(diem, 2)
    wb.save(path)


def test_hai_bai_tien_bo_va_so_sanh(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    file_olm = str(tmp_path / "olm-nho.xlsx")
    so_hoc_sinh = tao_olm_loc(file_olm)
    so_tao(thu_muc, CAU_HINH_MAU)
    kq = an_danh(thu_muc, file_olm)
    file_truoc = kq["file_an_danh"]
    file_sau = str(tmp_path / "bai-sau.xlsx")
    _tao_bai_sau(file_sau, {"12A1", "12A2"}, nguon=file_olm)

    nhap_bai(thu_muc, file_truoc, ma_bai="dau-vao", ngay="2025-09-10", loai="khao-sat-dau-vao", file_bang_cau_hoi=BANG_CAU_HOI)
    nhap_bai(thu_muc, file_sau, ma_bai="cuoi-ky", ngay="2025-12-05", loai="cuoi-ky", file_bang_cau_hoi=BANG_CAU_HOI)
    phan_tich_bai(thu_muc, "dau-vao")
    phan_tich_bai(thu_muc, "cuoi-ky")

    tb = tien_bo(thu_muc)
    assert tb["thu_tu_bai"] == ["dau-vao", "cuoi-ky"]
    hs1 = next(h for h in tb["hoc_sinh"] if h["ma_hs"] == "HS0001")
    assert hs1["xu_huong"] in ("tang", "giam", "on-dinh")
    assert hs1["chenh_lech"][0]["chenh_lech"] > 0  # HS0001 lớp 12A1 được thêm điểm

    ss = so_sanh_lop(thu_muc, "dau-vao", "cuoi-ky")
    assert ss["so_hoc_sinh_chung"] == so_hoc_sinh
    assert ss["nhom"]["thuc_nghiem"]["delta_x"] > ss["nhom"]["doi_chung"]["delta_x"]
    assert ss["kiem_dinh"]["p"] is not None

    # Báo cáo tiến bộ và so sánh, cả Word và Excel, đọc lại được
    for loai, dinh_dang, duoi in (
        ("tien_bo", "word", ".docx"),
        ("tien_bo", "excel", ".xlsx"),
        ("so_sanh", "word", ".docx"),
        ("so_sanh", "excel", ".xlsx"),
    ):
        kq = xuat_bao_cao(
            thu_muc,
            loai=loai,
            ma_bai_truoc="dau-vao",
            ma_bai_sau="cuoi-ky",
            dinh_dang=dinh_dang,
        )
        assert kq["file"].endswith(duoi)
        assert os.path.getsize(kq["file"]) > 0
        if duoi == ".docx":
            d = docx.Document(kq["file"])
            assert d.paragraphs
        else:
            wb = openpyxl.load_workbook(kq["file"])
            assert wb.sheetnames


def test_bao_cao_tien_bo_mot_hoc_sinh(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    file_olm = str(tmp_path / "olm-nho.xlsx")
    tao_olm_loc(file_olm)
    so_tao(thu_muc, CAU_HINH_MAU)
    kq = an_danh(thu_muc, file_olm)
    nhap_bai(thu_muc, kq["file_an_danh"], ma_bai="b1", ngay="2025-11-01", file_bang_cau_hoi=BANG_CAU_HOI)
    file_sau = str(tmp_path / "bai-sau.xlsx")
    _tao_bai_sau(file_sau, {"12A1"}, nguon=file_olm)
    nhap_bai(thu_muc, file_sau, ma_bai="b2", ngay="2025-12-01", file_bang_cau_hoi=BANG_CAU_HOI)
    kq = xuat_bao_cao(thu_muc, loai="tien_bo", ma_hs="HS0001", dinh_dang="word")
    d = docx.Document(kq["file"])
    assert "HS0001" in d.paragraphs[0].text


def test_thoi_gian_qua_cli_service(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    so_tao(thu_muc, CAU_HINH_MAU)
    ghi_thoi_gian(thu_muc, "Chấm bài", "truoc-ai", 120)
    ghi_thoi_gian(thu_muc, "Chấm bài", "co-ai", 40)
    kq = tong_hop_thoi_gian(thu_muc)
    assert kq["theo_cong_viec"][0]["ty_le_tiet_kiem"] == 0.6667
    for dinh_dang, duoi in (("word", ".docx"), ("excel", ".xlsx")):
        kq = xuat_bao_cao(thu_muc, loai="thoi_gian", dinh_dang=dinh_dang)
        assert kq["file"].endswith(duoi)
        assert os.path.getsize(kq["file"]) > 0


def test_bao_cao_co_hoc_sinh_can_chu_y_va_nhan_nhom(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    file_olm = str(tmp_path / "olm-nho.xlsx")
    tao_olm_loc(file_olm)
    so_tao(thu_muc, CAU_HINH_MAU)
    kq = an_danh(thu_muc, file_olm)
    nhap_bai(thu_muc, kq["file_an_danh"], ma_bai="b1", ngay="2025-11-01", file_bang_cau_hoi=BANG_CAU_HOI)
    pt = phan_tich_bai(thu_muc, "b1")
    assert pt["nhan_nhom"] == ["Dưới 4,0", "Từ 4,0 đến 5,5", "Trên 5,5"]
    assert pt["hoc_sinh_can_chu_y"]
    for h in pt["hoc_sinh_can_chu_y"]:
        assert h["diem_yeu"] or h["ghi_chu"] == "chưa đủ căn cứ"

    kq = xuat_bao_cao(thu_muc, loai="bai", ma_bai="b1", dinh_dang="excel")
    wb = openpyxl.load_workbook(kq["file"])
    assert "HocSinhCanChuY" in wb.sheetnames
    kq = xuat_bao_cao(thu_muc, loai="bai", ma_bai="b1", dinh_dang="word")
    d = docx.Document(kq["file"])
    assert any("Học sinh cần chú ý" in p.text for p in d.paragraphs)


def test_ghi_can_thiep_cap_nhat_ket_qua_sau(tmp_path):
    from teacher_loop.errors import TeacherLoopError
    from teacher_loop.services import ghi_can_thiep, so_doc

    thu_muc = str(tmp_path / "du-lieu")
    so_tao(thu_muc, CAU_HINH_MAU)
    ghi_can_thiep(thu_muc, noi_dung="Dạy lại Thể tích chóp", doi_tuong="lop:12B3", ngay="2025-09-15")
    kq = ghi_can_thiep(
        thu_muc,
        noi_dung="Dạy lại Thể tích chóp",
        doi_tuong="lop:12B3",
        ket_qua_sau="Nhóm 1 giảm từ 88% xuống 74%",
        cap_nhat=True,
    )
    assert kq["cap_nhat"] is True
    dong = so_doc(thu_muc, sheet="CanThiep")["dong"]
    assert len(dong) == 1
    assert dong[0]["ket_qua_sau"] == "Nhóm 1 giảm từ 88% xuống 74%"
    with pytest.raises(TeacherLoopError):
        ghi_can_thiep(thu_muc, noi_dung="x", doi_tuong="lop:12Z9", ket_qua_sau="y", cap_nhat=True)
