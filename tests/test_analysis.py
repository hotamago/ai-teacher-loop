"""Phân tích một bài: công thức tính tay, điểm nghẽn, điểm yếu, phương án nhiễu, dãy trả lời."""

from __future__ import annotations

from teacher_loop.core.analysis import day_tra_loi, phan_tich_ket_qua, ten_chan_doan
from teacher_loop.core.models import DonVi, KetQuaCham

CAU_HINH = {
    "ten_nhom": "Cần hỗ trợ|Đạt cơ bản|Nâng cao",
    "nguong_diem": "4.0|5.5",
    "nguong_dat_muc": "0.5",
    "nguong_yeu": "0.5",
    "so_cau_toi_thieu": "2",
    "so_diem_yeu_toi_da": "3",
    "cach_chia_nhom": "diem",
}

DON_VIS = [
    DonVi(ma_de="D1", phan="I", cau="1", dap_an="A", chu_de="A", muc_do="Biết"),
    DonVi(ma_de="D1", phan="I", cau="2", dap_an="B", chu_de="A", muc_do="Hiểu"),
    DonVi(ma_de="D1", phan="I", cau="3", dap_an="C", chu_de="B", muc_do="Biết"),
    DonVi(ma_de="D1", phan="III", cau="1", dap_an="5", chu_de="B", muc_do="Vận dụng"),
]


def _kq(ma: str, dung: dict, diem: float) -> KetQuaCham:
    return KetQuaCham(ma_hs=ma, lop="12A1", ma_de="D1", diem=diem, dung=dung)


def test_phan_tich_tinh_tay():
    kq_list = [
        _kq("HS0001", {("I", "1"): 1, ("I", "2"): 0, ("I", "3"): 1, ("III", "1"): 0}, 3.0),
        _kq("HS0002", {("I", "1"): 1, ("I", "2"): 1, ("I", "3"): 0, ("III", "1"): 0}, 5.0),
    ]
    pt = phan_tich_ket_qua("D1", kq_list, DON_VIS, CAU_HINH)
    assert pt.tong_quan["so_hoc_sinh"] == 2
    assert pt.tong_quan["trung_binh"] == 4.0
    assert pt.tong_quan["thap_nhat"] == 3.0
    assert pt.tong_quan["cao_nhat"] == 5.0
    chu_de = {d["ten"]: d for d in pt.theo_chu_de}
    assert chu_de["A"]["so_dung"] == 3 and chu_de["A"]["so_luot"] == 4
    assert chu_de["A"]["ty_le_dung"] == 0.75
    assert chu_de["B"]["ty_le_dung"] == 0.25
    assert [d["ten"] for d in pt.diem_nghen] == ["B"]
    muc_do = {d["ten"]: d for d in pt.theo_muc_do}
    assert muc_do["Biết"]["ty_le_dung"] == 0.75  # I.1 và I.3: 3/4
    assert muc_do["Hiểu"]["ty_le_dung"] == 0.5
    assert muc_do["Vận dụng"]["ty_le_dung"] == 0.0
    assert [d["chu_de"] for d in pt.diem_yeu["HS0002"]] == ["B"]
    assert pt.diem_yeu["HS0001"] == []


def test_phan_tich_theo_lop_va_phan():
    kq_list = [
        _kq("HS0001", {("I", "1"): 1, ("I", "2"): 0, ("I", "3"): 1, ("III", "1"): 0}, 3.0),
        _kq("HS0002", {("I", "1"): 1, ("I", "2"): 1, ("I", "3"): 0, ("III", "1"): 0}, 5.0),
    ]
    pt = phan_tich_ket_qua("D1", kq_list, DON_VIS, CAU_HINH)
    assert pt.theo_lop[0]["lop"] == "12A1"
    assert pt.theo_lop[0]["so_hoc_sinh"] == 2
    phan = {d["ten"]: d for d in pt.theo_phan}
    assert phan["I"]["so_dung"] == 4 and phan["I"]["so_luot"] == 6
    assert phan["III"]["so_dung"] == 0 and phan["III"]["so_luot"] == 2


def test_phuong_an_nhieu_chi_phan_I():
    kq_list = [
        KetQuaCham(ma_hs="HS0001", lop="12A1", ma_de="D1", diem=0.0,
                   tra_loi={("I", "1"): "B", ("I", "2"): "B", ("I", "3"): "C"}, dung={("I", "1"): 0, ("I", "2"): 1, ("I", "3"): 1}),
        KetQuaCham(ma_hs="HS0002", lop="12A1", ma_de="D1", diem=0.0,
                   tra_loi={("I", "1"): "B", ("I", "2"): "A", ("I", "3"): "C"}, dung={("I", "1"): 0, ("I", "2"): 0, ("I", "3"): 1}),
    ]
    pt = phan_tich_ket_qua("D1", kq_list, DON_VIS, CAU_HINH)
    cau1 = [d for d in pt.phuong_an_nhieu if d["cau"] == "1"][0]
    assert cau1["phuong_an"] == "B" and cau1["so_hs"] == 2
    assert all(d["cau"] != "1" or d["ma_de"] == "D1" for d in pt.phuong_an_nhieu)


def test_ten_chan_doan_fallback():
    assert ten_chan_doan(DonVi(ma_de="D1", phan="I", cau="1", chu_de="A", noi_dung="B")) == "A"
    assert ten_chan_doan(DonVi(ma_de="D1", phan="I", cau="1", noi_dung="B")) == "B"
    assert ten_chan_doan(DonVi(ma_de="D1", phan="I", cau="1")) == "I.1"


def test_day_tra_loi_danh_dau_cau_sai():
    kq = KetQuaCham(
        ma_hs="HS0001", lop="12A1", ma_de="D1", diem=0.0,
        tra_loi={("I", "1"): "A", ("I", "2"): "C", ("I", "3"): ""},
        dung={("I", "1"): 1, ("I", "2"): 0, ("I", "3"): None},
    )
    day = dict(day_tra_loi(kq, DON_VIS, "D1"))
    assert day["I"] == "1: A/A, 2: C/B ✗, 3: –/C (trống)"


def test_hoc_sinh_can_chu_y_lay_10_phan_tram_it_nhat_3_em():
    from teacher_loop.core.analysis import hoc_sinh_can_chu_y

    # 20 em lớp 12A1: nhóm thấp nhất là 3 em (10% = 2, làm tròn lên 2, tối thiểu 3).
    kq_list = [
        KetQuaCham(ma_hs=f"HS{i:04d}", lop="12A1", ma_de="D1", diem=float(i), nhom_de_xuat=1 if i <= 5 else 2)
        for i in range(1, 21)
    ]
    chu_de = {"HS0001": [{"chu_de": "A", "la_diem_yeu": True}, {"chu_de": "B", "la_diem_yeu": True}]}
    can_chu_y = hoc_sinh_can_chu_y(kq_list, chu_de, so_diem_yeu_toi_da=3)
    assert [h["ma_hs"] for h in can_chu_y] == ["HS0001", "HS0002", "HS0003"]
    assert can_chu_y[0]["diem_yeu"] == ["A", "B"]
    assert can_chu_y[1]["diem_yeu"] == [] and can_chu_y[1]["ghi_chu"] == "chưa đủ căn cứ"


def test_hoc_sinh_can_chu_y_chi_lay_nhom_1_va_toi_da_diem_yeu():
    from teacher_loop.core.analysis import hoc_sinh_can_chu_y

    # 40 em: nhóm thấp nhất là 4 em; em điểm thấp nhất thuộc nhóm 2 thì không lấy.
    kq_list = [
        KetQuaCham(ma_hs=f"HS{i:04d}", lop="12B3", ma_de="D1", diem=float(i), nhom_de_xuat=2 if i == 1 else 1)
        for i in range(1, 41)
    ]
    chu_de = {"HS0002": [{"chu_de": c, "la_diem_yeu": True} for c in ("A", "B", "C", "D")]}
    can_chu_y = hoc_sinh_can_chu_y(kq_list, chu_de, so_diem_yeu_toi_da=3)
    assert [h["ma_hs"] for h in can_chu_y] == ["HS0002", "HS0003", "HS0004"]
    assert can_chu_y[0]["diem_yeu"] == ["A", "B", "C"]
