"""Riêng tư: chạy mọi tool trên dữ liệu có tên, không chuỗi họ tên nào xuất hiện trong kết quả trả về."""

from __future__ import annotations

import json
import os

import pytest

from conftest import BANG_CAU_HOI, CAU_HINH_MAU, OLM, tao_file_co_ten
from teacher_loop import services


def _khong_co_ten(kq, ten_list: list[str]) -> None:
    van_ban = json.dumps(kq, ensure_ascii=False, default=str)
    for ten in ten_list:
        assert ten not in van_ban, f"Kết quả lộ họ tên: {ten}"


def test_moi_tool_khong_tra_ho_ten(tmp_path):
    file_co_ten_path = str(tmp_path / "co-ten.xlsx")
    ten_list = tao_file_co_ten(file_co_ten_path, so_hoc_sinh=60)
    thu_muc = str(tmp_path / "du-lieu")

    kq = services.so_tao(thu_muc, CAU_HINH_MAU)
    _khong_co_ten(kq, ten_list)

    kq = services.so_doc(thu_muc)
    _khong_co_ten(kq, ten_list)

    kq = services.an_danh(thu_muc, file_co_ten_path)
    _khong_co_ten(kq, ten_list)
    file_an_danh = kq["file_an_danh"]

    kq = services.nhap_bai(
        thu_muc,
        file_an_danh,
        ma_bai="giua-ky-1",
        ngay="2025-11-20",
        loai="giua-ky",
        file_bang_cau_hoi=BANG_CAU_HOI,
    )
    _khong_co_ten(kq, ten_list)

    kq = services.kiem_bang_cau_hoi(thu_muc)
    _khong_co_ten(kq, ten_list)

    kq = services.cap_nhat_bang_cau_hoi(thu_muc, BANG_CAU_HOI, ma_bai="giua-ky-1")
    _khong_co_ten(kq, ten_list)

    kq = services.phan_tich_bai(thu_muc, "giua-ky-1")
    _khong_co_ten(kq, ten_list)

    kq = services.chia_nhom(thu_muc, "giua-ky-1")
    _khong_co_ten(kq, ten_list)

    kq = services.ghi_quyet_dinh(thu_muc, ma_bai="giua-ky-1", ma_hs="HS0001", nhom_gv=2, nguoi_quyet_dinh="GV")
    _khong_co_ten(kq, ten_list)

    kq = services.ghi_can_thiep(thu_muc, noi_dung="Ôn tập chủ đề A", doi_tuong="HS0001")
    _khong_co_ten(kq, ten_list)

    kq = services.tien_bo(thu_muc)
    _khong_co_ten(kq, ten_list)

    kq = services.ghi_thoi_gian(thu_muc, "Chấm bài", "truoc-ai", 120)
    _khong_co_ten(kq, ten_list)
    kq = services.ghi_thoi_gian(thu_muc, "Chấm bài", "co-ai", 40)
    _khong_co_ten(kq, ten_list)
    kq = services.tong_hop_thoi_gian(thu_muc)
    _khong_co_ten(kq, ten_list)

    kq = services.xuat_bao_cao(thu_muc, loai="bai", ma_bai="giua-ky-1", dinh_dang="excel")
    _khong_co_ten(kq, ten_list)

    kq = services.gan_ten(thu_muc, kq["file"], file_ra=os.path.join(thu_muc, "bao-cao", "ban-in.xlsx"))
    _khong_co_ten(kq, ten_list)


def test_so_doc_khong_tra_ten_trong_sheet_hoc_sinh(file_co_ten, tmp_path):
    file_co_ten_path, ten_list = file_co_ten
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    kq = services.an_danh(thu_muc, file_co_ten_path)
    services.nhap_bai(thu_muc, kq["file_an_danh"], ma_bai="b1", file_bang_cau_hoi=BANG_CAU_HOI)
    kq = services.so_doc(thu_muc, sheet="HocSinh")
    _khong_co_ten(kq, ten_list)
    assert all(d["ma_hs"].startswith("HS") for d in kq["dong"])


def test_an_danh_file_lan_lon_bao_loi(file_co_ten, tmp_path):
    import openpyxl

    from teacher_loop.errors import TeacherLoopError

    file_co_ten_path, _ = file_co_ten
    wb = openpyxl.load_workbook(file_co_ten_path)
    wb["KếtQuảThi"]["B4"] = "HS0001"
    path = str(tmp_path / "lan-lon.xlsx")
    wb.save(path)
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    with pytest.raises(TeacherLoopError) as exc:
        services.an_danh(thu_muc, path)
    assert "lẫn lộn" in str(exc.value)


def test_an_danh_file_da_an_danh_bao_loi(du_lieu_an_danh):
    from teacher_loop.errors import TeacherLoopError

    thu_muc, file_an_danh = du_lieu_an_danh
    with pytest.raises(TeacherLoopError) as exc:
        services.an_danh(thu_muc, file_an_danh)
    assert "đã ẩn danh" in str(exc.value)


def test_an_danh_ghi_vao_thu_muc_an_danh_va_chep_goc(file_co_ten, tmp_path):
    file_co_ten_path, _ = file_co_ten
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    kq = services.an_danh(thu_muc, file_co_ten_path)
    assert kq["file_an_danh"] == os.path.join(thu_muc, "an-danh", "co-ten-an-danh.xlsx")
    assert os.path.exists(kq["file_an_danh"])
    assert kq["file_goc"] == os.path.join(thu_muc, "goc", "co-ten.xlsx")
    assert os.path.exists(kq["file_goc"])
    # Chạy lại trên file gốc đã nằm trong goc/: không chép đè, không cảnh báo.
    kq2 = services.an_danh(thu_muc, kq["file_goc"])
    assert kq2["file_goc"] == kq["file_goc"]
    assert not any("Không chép đè" in c for c in kq2["canh_bao"])


def test_gan_ten_mac_dinh_ghi_vao_ban_in(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    kq = services.an_danh(thu_muc, OLM)
    services.nhap_bai(thu_muc, kq["file_an_danh"], ma_bai="b1", file_bang_cau_hoi=BANG_CAU_HOI)
    bao_cao = services.xuat_bao_cao(thu_muc, loai="bai", ma_bai="b1", dinh_dang="excel")
    kq = services.gan_ten(thu_muc, bao_cao["file"])
    assert kq["file_gan_ten"] == os.path.join(thu_muc, "ban-in", os.path.basename(bao_cao["file"]).replace(".xlsx", "-co-ten.xlsx"))
    assert os.path.exists(kq["file_gan_ten"])


def test_an_danh_xoa_ca_ghi_chu_o_ca_hai_sheet(file_co_ten, tmp_path):
    import openpyxl

    file_co_ten_path, _ = file_co_ten
    wb = openpyxl.load_workbook(file_co_ten_path)
    wb["KếtQuảThi"]["E4"] = "ghi chú có tên riêng"
    wb["ketquathi_DS"]["E4"] = "ghi chú có tên riêng"
    path = str(tmp_path / "co-ghi-chu.xlsx")
    wb.save(path)
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    kq = services.an_danh(thu_muc, path)
    wb = openpyxl.load_workbook(kq["file_an_danh"])
    for ten_sheet in ("KếtQuảThi", "ketquathi_DS"):
        ws = wb[ten_sheet]
        assert ws["E4"].value in (None, ""), f"{ten_sheet}: Ghi chú chưa bị xóa"
        assert str(ws["B4"].value).startswith("HS"), f"{ten_sheet}: Họ tên chưa thành mã"


def test_an_danh_giu_ma_cu_khi_da_co_bang_ma_hoa(file_co_ten, tmp_path):
    import openpyxl

    file_co_ten_path, ten_list = file_co_ten
    thu_muc = str(tmp_path / "du-lieu")
    services.so_tao(thu_muc, CAU_HINH_MAU)
    kq1 = services.an_danh(thu_muc, file_co_ten_path)
    # Bài sau: cùng học sinh, chỉ giữ 5 em đầu; mã phải giữ nguyên, không cấp lại.
    wb = openpyxl.load_workbook(file_co_ten_path)
    ws1 = wb["KếtQuảThi"]
    ws2 = wb["ketquathi_DS"]
    ws1.delete_rows(9, ws1.max_row - 8)
    ws2.delete_rows(9, ws2.max_row - 8)
    path2 = str(tmp_path / "bai-sau.xlsx")
    wb.save(path2)
    kq2 = services.an_danh(thu_muc, path2)
    assert kq2["so_ma_moi"] == 0
    assert kq2["so_khop"] == 5
    wb1 = openpyxl.load_workbook(kq1["file_an_danh"])
    wb2 = openpyxl.load_workbook(kq2["file_an_danh"])
    ma1 = [wb1["KếtQuảThi"][f"B{r}"].value for r in range(4, 9)]
    ma2 = [wb2["KếtQuảThi"][f"B{r}"].value for r in range(4, 9)]
    assert ma1 == ma2
