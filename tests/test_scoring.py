"""Chấm điểm: công thức tính tay, tự kiểm 399/399, suy đáp án, cột dự phòng."""

from __future__ import annotations

import json

import pytest

from conftest import BANG_CAU_HOI, OLM
from teacher_loop.core.models import BanGhiHocSinh, DonVi
from teacher_loop.core.scoring import cham_diem, diem_toi_da, suy_dap_an, tu_kiem
from teacher_loop.io.olm import doc_olm
from teacher_loop.io.question_table import doc_bang_cau_hoi
from teacher_loop.schema import THONG_TIN_MAC_DINH

LUAT = json.loads(THONG_TIN_MAC_DINH["luat_cham"])


def _don_vi_nho() -> list[DonVi]:
    return [
        DonVi(ma_de="D1", phan="I", cau="1", dap_an="A"),
        DonVi(ma_de="D1", phan="I", cau="2", dap_an="B"),
        DonVi(ma_de="D1", phan="I", cau="3", dap_an="C"),
        DonVi(ma_de="D1", phan="II", cau="1a", dap_an="Đ"),
        DonVi(ma_de="D1", phan="II", cau="1b", dap_an="S"),
        DonVi(ma_de="D1", phan="II", cau="1c", dap_an="Đ"),
        DonVi(ma_de="D1", phan="II", cau="1d", dap_an="S"),
        DonVi(ma_de="D1", phan="III", cau="1", dap_an="5"),
    ]


def _ban_ghi(dung: dict) -> BanGhiHocSinh:
    return BanGhiHocSinh(ma_hs="HS0001", lop="12A1", ma_de="D1", dung=dung)


def test_cham_diem_tinh_tay():
    don_vis = _don_vi_nho()
    # I đúng 2/3, II đúng 3/4 ý, III đúng 1/1 → 0,5 + 0,5 + 0,5 = 1,5
    kq = cham_diem(
        _ban_ghi({("I", "1"): 1, ("I", "2"): 1, ("I", "3"): 0,
                  ("II", "1a"): 1, ("II", "1b"): 1, ("II", "1c"): 1, ("II", "1d"): 0,
                  ("III", "1"): 1}),
        don_vis,
        LUAT,
    )
    assert kq.diem == 1.5
    assert kq.diem_phan == {"I": 0.5, "II": 0.5, "III": 0.5}
    assert (kq.so_dung, kq.so_sai, kq.so_trong) == (6, 2, 0)


def test_cham_diem_lam_tron_o_tong_cuoi():
    don_vis = _don_vi_nho()
    # I đúng 3/3, II đúng 1/4 ý, III đúng 1/1 → 0,75 + 0,1 + 0,5 = 1,35
    kq = cham_diem(
        _ban_ghi({("I", "1"): 1, ("I", "2"): 1, ("I", "3"): 1,
                  ("II", "1a"): 1, ("II", "1b"): 0, ("II", "1c"): 0, ("II", "1d"): 0,
                  ("III", "1"): 1}),
        don_vis,
        LUAT,
    )
    assert kq.diem == 1.35


def test_o_bo_trong_tinh_la_chua_dat():
    don_vis = _don_vi_nho()
    kq = cham_diem(_ban_ghi({("I", "1"): 1, ("I", "2"): None, ("I", "3"): None}), don_vis, LUAT)
    assert kq.diem == 0.25
    assert kq.so_trong == 7  # I.2, I.3, II.1a–1d, III.1


def test_so_danh_gia_dung_dap_an_khi_khong_co_cot_ds():
    don_vis = _don_vi_nho()
    bg = BanGhiHocSinh(
        ma_hs="HS0002",
        ma_de="D1",
        tra_loi={("I", "1"): "A", ("I", "2"): "C", ("II", "1a"): "Đ", ("III", "1"): "5,0"},
    )
    kq = cham_diem(bg, don_vis, LUAT)
    # I: 1 đúng (A), 1 sai (C); II: 1 ý đúng; III: 5,0 = 5 đúng → 0,25 + 0,1 + 0,5
    assert kq.diem == 0.85


def test_diem_toi_da_theo_mot_ma_de():
    don_vis = _don_vi_nho()
    assert diem_toi_da(don_vis, LUAT) == 2.25  # 0,75 + 1 + 0,5


def test_suy_dap_an_lay_pho_bien_nhat():
    don_vis = [DonVi(ma_de="D1", phan="I", cau="1")]
    ban_ghi = [
        BanGhiHocSinh(ma_de="D1", dung={("I", "1"): 1}, tra_loi={("I", "1"): "A"}),
        BanGhiHocSinh(ma_de="D1", dung={("I", "1"): 1}, tra_loi={("I", "1"): "A"}),
        BanGhiHocSinh(ma_de="D1", dung={("I", "1"): 1}, tra_loi={("I", "1"): "B"}),
    ]
    dap_an, canh_bao = suy_dap_an(ban_ghi, don_vis)
    assert dap_an == {("I", "1"): "A"}
    assert canh_bao == []


def test_suy_dap_an_khong_ai_dung_thi_canh_bao():
    don_vis = [DonVi(ma_de="D1", phan="I", cau="1")]
    ban_ghi = [BanGhiHocSinh(ma_de="D1", dung={("I", "1"): 0}, tra_loi={("I", "1"): "A"})]
    dap_an, canh_bao = suy_dap_an(ban_ghi, don_vis)
    assert dap_an == {}
    assert len(canh_bao) == 1


def test_cham_lai_khop_diem_goc_399_tren_399():
    du = doc_olm(OLM)
    don_vis, _ = doc_bang_cau_hoi(BANG_CAU_HOI)
    assert len(du.hoc_sinh) == 399
    kq_list = [
        cham_diem(bg, [d for d in don_vis if d.ma_de == bg.ma_de], LUAT, du.don_vi_hop_le.get(bg.ma_de))
        for bg in du.hoc_sinh
    ]
    assert tu_kiem(kq_list) == []


def test_cot_du_phong_bi_bo_theo_ma_de():
    du = doc_olm(OLM)
    for ma_de, hop_le in du.don_vi_hop_le.items():
        assert len(hop_le) == 34, ma_de
        assert ("I", "13") not in hop_le
        assert ("II", "5a") not in hop_le
        assert ("III", "6") in hop_le


def test_luat_cham_sai_thi_bao_loi():
    from teacher_loop.errors import TeacherLoopError

    don_vis = [DonVi(ma_de="D1", phan="I", cau="1", dap_an="A")]
    with pytest.raises(TeacherLoopError):
        cham_diem(_ban_ghi({("I", "1"): 1}), don_vis, {"I": {"kieu": "la"}})
