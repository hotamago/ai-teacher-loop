"""Tiến bộ, so sánh thực nghiệm – đối chứng, tổng hợp thời gian."""

from __future__ import annotations

import pytest

from teacher_loop.core.models import DonVi, KetQuaCham
from teacher_loop.core.progress import so_sanh_hai_nhom, tinh_tien_bo, tong_hop_thoi_gian_theo_cong_viec


def _kq(ma: str, lop: str, diem: float, nhom: int | None = None) -> KetQuaCham:
    return KetQuaCham(ma_hs=ma, lop=lop, ma_de="D1", diem=diem, nhom_de_xuat=nhom)


def test_tien_bo_xu_huong_va_chenh_lech():
    bai_list = [
        {"ma_bai": "b2", "ngay": "2025-12-01"},
        {"ma_bai": "b1", "ngay": "2025-11-01"},
    ]
    ket_qua = {
        "b1": [_kq("HS0001", "12A1", 3.0, 1), _kq("HS0002", "12A1", 5.0, 2), _kq("HS0003", "12A1", 7.0, 3)],
        "b2": [_kq("HS0001", "12A1", 4.0, 2), _kq("HS0002", "12A1", 5.2, 2), _kq("HS0003", "12A1", 6.0, 3)],
    }
    tb = tinh_tien_bo(ket_qua, bai_list)
    assert tb["thu_tu_bai"] == ["b1", "b2"]
    hs = {h["ma_hs"]: h for h in tb["hoc_sinh"]}
    assert hs["HS0001"]["chenh_lech"][0]["chenh_lech"] == 1.0
    assert hs["HS0001"]["xu_huong"] == "tang"
    assert hs["HS0002"]["xu_huong"] == "on-dinh"  # 0,2 < 0,5
    assert hs["HS0003"]["xu_huong"] == "giam"
    assert tb["chuyen_nhom"][0]["so_hoc_sinh"] == {"1->2": 1, "2->2": 1, "3->3": 1}


def test_tien_bo_chua_du_du_lieu():
    tb = tinh_tien_bo({"b1": [_kq("HS0001", "12A1", 3.0)]}, [{"ma_bai": "b1", "ngay": "2025-11-01"}])
    assert tb["hoc_sinh"][0]["xu_huong"] == "chua-du-du-lieu"


def test_tien_bo_loc_theo_hoc_sinh_va_lop():
    bai_list = [{"ma_bai": "b1", "ngay": "2025-11-01"}, {"ma_bai": "b2", "ngay": "2025-12-01"}]
    ket_qua = {
        "b1": [_kq("HS0001", "12A1", 3.0), _kq("HS0002", "12B1", 5.0)],
        "b2": [_kq("HS0001", "12A1", 4.0), _kq("HS0002", "12B1", 6.0)],
    }
    tb = tinh_tien_bo(ket_qua, bai_list, ma_hs="HS0001")
    assert [h["ma_hs"] for h in tb["hoc_sinh"]] == ["HS0001"]
    tb = tinh_tien_bo(ket_qua, bai_list, lop="12B1")
    assert [h["ma_hs"] for h in tb["hoc_sinh"]] == ["HS0002"]


def test_so_sanh_hai_nhom_vi_du_quy_tac():
    # quy-tac/so-sanh.md: ΔX thực nghiệm 1,0; 0,5; 1,5; 0,0; 2,0; đối chứng 0,5; −0,5; 0,0; 0,5; 1,0
    truoc_tn = [_kq(f"HS000{i}", "12A1", 5.0, 2) for i in range(1, 6)]
    sau_tn = [_kq(f"HS000{i}", "12A1", 5.0 + d, 2) for i, d in enumerate([1.0, 0.5, 1.5, 0.0, 2.0], start=1)]
    truoc_dc = [_kq(f"HS000{i}", "12B1", 5.0, 2) for i in range(6, 11)]
    sau_dc = [_kq(f"HS000{i}", "12B1", 5.0 + d, 2) for i, d in enumerate([0.5, -0.5, 0.0, 0.5, 1.0], start=6)]
    ss = so_sanh_hai_nhom(truoc_tn + truoc_dc, sau_tn + sau_dc, ["12A1"], ["12B1"])
    assert ss["so_hoc_sinh_chung"] == 10
    assert ss["nhom"]["thuc_nghiem"]["delta_x"] == 1.0
    assert ss["nhom"]["doi_chung"]["delta_x"] == 0.3
    assert ss["nhom"]["thuc_nghiem"]["ty_le_tien_bo"] == 0.8
    assert ss["nhom"]["doi_chung"]["ty_le_tien_bo"] == 0.6
    assert ss["kiem_dinh"]["t"] == pytest.approx(1.6059, abs=1e-3)
    assert ss["kiem_dinh"]["p"] == pytest.approx(0.1507, abs=1e-3)
    assert ss["kiem_dinh"]["cohens_d"] == pytest.approx(1.0157, abs=1e-3)
    assert "chưa đủ ý nghĩa thống kê" in ss["kiem_dinh"]["giai_thich"]


def test_so_sanh_chi_tinh_hoc_sinh_co_mat_ca_hai_bai():
    truoc = [_kq("HS0001", "12A1", 5.0), _kq("HS0002", "12A1", 5.0), _kq("HS0003", "12B1", 5.0)]
    sau = [_kq("HS0001", "12A1", 6.0), _kq("HS0003", "12B1", 6.0), _kq("HS0004", "12B1", 6.0)]
    ss = so_sanh_hai_nhom(truoc, sau, ["12A1"], ["12B1"])
    assert ss["so_hoc_sinh_chung"] == 2
    assert ss["nhom"]["thuc_nghiem"]["so_hoc_sinh"] == 1
    assert ss["nhom"]["doi_chung"]["so_hoc_sinh"] == 1


def test_so_sanh_bao_khi_qua_it_hoc_sinh():
    truoc = [_kq("HS0001", "12A1", 5.0), _kq("HS0002", "12B1", 5.0)]
    sau = [_kq("HS0001", "12A1", 6.0), _kq("HS0002", "12B1", 6.0)]
    ss = so_sanh_hai_nhom(truoc, sau, ["12A1"], ["12B1"])
    assert ss["kiem_dinh"]["t"] is None
    assert ss["canh_bao"]


def test_so_sanh_ty_le_dung_theo_chu_de():
    don_vis = [DonVi(ma_de="D1", phan="I", cau="1", chu_de="A")]
    truoc = [KetQuaCham(ma_hs="HS0001", lop="12A1", ma_de="D1", diem=5.0, dung={("I", "1"): 0})]
    sau = [KetQuaCham(ma_hs="HS0001", lop="12A1", ma_de="D1", diem=6.0, dung={("I", "1"): 1})]
    ss = so_sanh_hai_nhom(truoc, sau, ["12A1"], ["12B1"], don_vis=don_vis)
    theo_chu_de = {(x["nhom_lop"], x["bai"]): x["ty_le_dung"] for x in ss["theo_chu_de"]}
    assert theo_chu_de[("thuc_nghiem", "truoc")] == 0.0
    assert theo_chu_de[("thuc_nghiem", "sau")] == 1.0


def test_tong_hop_thoi_gian():
    dong = [
        {"cong_viec": "Chấm bài", "cach_lam": "truoc-ai", "so_phut": 120},
        {"cong_viec": "Chấm bài", "cach_lam": "truoc-ai", "so_phut": 100},
        {"cong_viec": "Chấm bài", "cach_lam": "co-ai", "so_phut": 40},
        {"cong_viec": "Viết nhận xét", "cach_lam": "co-ai", "so_phut": 30},
    ]
    kq = tong_hop_thoi_gian_theo_cong_viec(dong)
    cham = {d["cong_viec"]: d for d in kq["theo_cong_viec"]}["Chấm bài"]
    assert cham["trung_binh_truoc_ai"] == 110.0
    assert cham["trung_binh_co_ai"] == 40.0
    assert cham["ty_le_tiet_kiem"] == pytest.approx(0.6364, abs=1e-3)
    nhan_xet = {d["cong_viec"]: d for d in kq["theo_cong_viec"]}["Viết nhận xét"]
    assert nhan_xet["ty_le_tiet_kiem"] is None
    assert nhan_xet["ghi_chu"] == "chưa đủ dữ liệu"
