"""Chia nhóm theo điểm và theo mức độ: 3 nhóm, 4 nhóm, ngưỡng ở biên."""

from __future__ import annotations

import pytest

from teacher_loop.core.grouping import (
    chia_nhom_de_xuat,
    chia_nhom_diem,
    chia_nhom_muc_do,
    doc_cau_hinh_nhom,
    ty_le_theo_muc,
)
from teacher_loop.core.models import DonVi, KetQuaCham
from teacher_loop.errors import TeacherLoopError

CAU_HINH_3 = {
    "ten_nhom": "Cần hỗ trợ|Đạt cơ bản|Nâng cao",
    "nguong_diem": "4.0|5.5",
    "nguong_dat_muc": "0.5",
    "cach_chia_nhom": "diem",
}
CAU_HINH_4 = {
    "ten_nhom": "Chưa đạt nền|Đạt cơ bản còn sai kĩ năng|Đạt khá|Tốt",
    "nguong_diem": "3.5|5.0|6.5",
    "nguong_dat_muc": "0.5",
    "cach_chia_nhom": "diem",
}


def test_chia_nhom_diem_3_nhom_bien():
    nguong = [4.0, 5.5]
    assert chia_nhom_diem(3.5, nguong, 3) == 1
    assert chia_nhom_diem(4.0, nguong, 3) == 2
    assert chia_nhom_diem(5.49, nguong, 3) == 2
    assert chia_nhom_diem(5.5, nguong, 3) == 2  # bằng ngưỡng cuối vẫn ở nhóm N−1
    assert chia_nhom_diem(5.51, nguong, 3) == 3
    assert chia_nhom_diem(7.0, nguong, 3) == 3


def test_chia_nhom_diem_4_nhom_bien():
    nguong = [3.5, 5.0, 6.5]
    assert chia_nhom_diem(3.49, nguong, 4) == 1
    assert chia_nhom_diem(3.5, nguong, 4) == 2
    assert chia_nhom_diem(5.0, nguong, 4) == 3
    assert chia_nhom_diem(6.5, nguong, 4) == 3
    assert chia_nhom_diem(6.51, nguong, 4) == 4


def test_chia_nhom_muc_do_3_nhom_3_muc():
    # t = 0 → 1; t = 1, 2 → 2; t = 3 → 3
    assert chia_nhom_muc_do({"Biết": 0.25, "Hiểu": 0.0, "Vận dụng": 0.0}, 0.5, 3)[0] == 1
    assert chia_nhom_muc_do({"Biết": 0.75, "Hiểu": 0.33, "Vận dụng": 0.0}, 0.5, 3)[0] == 2
    assert chia_nhom_muc_do({"Biết": 0.5, "Hiểu": 0.5, "Vận dụng": 0.4}, 0.5, 3)[0] == 2
    assert chia_nhom_muc_do({"Biết": 1.0, "Hiểu": 1.0, "Vận dụng": 1.0}, 0.5, 3)[0] == 3


def test_chia_nhom_muc_do_4_nhom_3_muc():
    # t = 0 → 1; t = 1 → 2; t = 2 → 3; t = 3 → 4
    assert chia_nhom_muc_do({"Biết": 0.25, "Hiểu": 0.0, "Vận dụng": 0.0}, 0.5, 4)[0] == 1
    assert chia_nhom_muc_do({"Biết": 0.75, "Hiểu": 0.33, "Vận dụng": 0.0}, 0.5, 4)[0] == 2
    assert chia_nhom_muc_do({"Biết": 0.5, "Hiểu": 0.5, "Vận dụng": 0.4}, 0.5, 4)[0] == 3
    assert chia_nhom_muc_do({"Biết": 1.0, "Hiểu": 1.0, "Vận dụng": 1.0}, 0.5, 4)[0] == 4


def test_nguong_dat_muc_dung_bang_la_dat():
    assert chia_nhom_muc_do({"Biết": 0.5, "Hiểu": 0.0, "Vận dụng": 0.0}, 0.5, 3)[1] == 1


def test_bo_muc_khong_co_don_vi():
    # Chỉ có Biết và Vận dụng: L = 2, 3 nhóm → t=0 → 1; t=1 → 2; t=2 → 3
    assert chia_nhom_muc_do({"Biết": 0.9, "Hiểu": None, "Vận dụng": 0.1}, 0.5, 3)[0] == 2
    assert chia_nhom_muc_do({"Biết": 0.9, "Hiểu": None, "Vận dụng": 0.9}, 0.5, 3)[0] == 3


def test_doc_cau_hinh_nhom_kiem_loi():
    with pytest.raises(TeacherLoopError):
        doc_cau_hinh_nhom({"ten_nhom": "A|B|C", "nguong_diem": "4.0", "nguong_dat_muc": "0.5"})
    with pytest.raises(TeacherLoopError):
        doc_cau_hinh_nhom({"ten_nhom": "A|B", "nguong_diem": "5.0|4.0", "nguong_dat_muc": "0.5"})


def test_chia_nhom_de_xuat_ly_do_co_can_cu():
    kq_list = [
        KetQuaCham(ma_hs="HS0001", lop="12A1", ma_de="D1", diem=3.5),
        KetQuaCham(ma_hs="HS0002", lop="12A1", ma_de="D1", diem=4.0),
        KetQuaCham(ma_hs="HS0003", lop="12A1", ma_de="D1", diem=5.5),
        KetQuaCham(ma_hs="HS0004", lop="12A1", ma_de="D1", diem=6.0),
    ]
    nhom = chia_nhom_de_xuat(kq_list, [], CAU_HINH_3)
    assert [nhom[m]["nhom"] for m in ("HS0001", "HS0002", "HS0003", "HS0004")] == [1, 2, 2, 3]
    assert "4,0" in nhom["HS0002"]["ly_do"]


def test_ty_le_theo_muc_bo_qua_don_vi_khoi_chan_doan():
    don_vis = [
        DonVi(ma_de="D1", phan="I", cau="1", muc_do="Biết"),
        DonVi(ma_de="D1", phan="I", cau="2", muc_do="Biết"),
        DonVi(ma_de="D1", phan="I", cau="3", muc_do="Hiểu", loai_khoi_chan_doan="1"),
    ]
    kq = KetQuaCham(ma_hs="HS0001", lop="12A1", ma_de="D1", diem=0.5, dung={("I", "1"): 1, ("I", "2"): 0, ("I", "3"): 1})
    ty_le = ty_le_theo_muc(kq, don_vis)
    assert ty_le["Biết"] == 0.5
    assert ty_le["Hiểu"] is None
    assert ty_le["Vận dụng"] is None


def test_nhan_nhom_co_nguong_dung_bien():
    from teacher_loop.core.grouping import nhan_nhom_co_nguong

    assert nhan_nhom_co_nguong(CAU_HINH_3, ["A", "B", "C"]) == ["Dưới 4,0", "Từ 4,0 đến 5,5", "Trên 5,5"]
    assert nhan_nhom_co_nguong(CAU_HINH_4, ["A", "B", "C", "D"]) == [
        "Dưới 3,5",
        "Từ 3,5 đến dưới 5,0",
        "Từ 5,0 đến 6,5",
        "Trên 6,5",
    ]
    # Chia theo mức độ không có ngưỡng điểm: trả tên nhóm.
    assert nhan_nhom_co_nguong({"cach_chia_nhom": "muc_do"}, ["A", "B"]) == ["A", "B"]
