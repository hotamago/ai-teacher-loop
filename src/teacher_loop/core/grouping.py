"""Chia nhóm theo điểm hoặc theo mức độ. Nhóm 1 là nhóm cần hỗ trợ nhiều nhất."""

from __future__ import annotations

import math
from itertools import pairwise

from teacher_loop.core.models import DonVi, KetQuaCham
from teacher_loop.core.text import chuan_hoa_chuoi
from teacher_loop.errors import TeacherLoopError
from teacher_loop.schema import MUC_DO


def _so_cau_hinh(s, ten: str) -> float:
    try:
        return float(str(s).strip().replace(",", "."))
    except (TypeError, ValueError):
        raise TeacherLoopError(
            f"Giá trị '{s}' của {ten} không phải số.",
            "Sửa trong sheet ThongTin của Sổ theo dõi, ví dụ nguong_diem = 4.0|5.5.",
        )


def doc_cau_hinh_nhom(cau_hinh: dict) -> dict:
    """Đọc và kiểm cấu hình chia nhóm từ sheet ThongTin."""
    ten_nhom = [t.strip() for t in str(cau_hinh.get("ten_nhom", "")).split("|") if t.strip()]
    if len(ten_nhom) < 2:
        raise TeacherLoopError(
            "Cần ít nhất 2 tên nhóm trong ten_nhom.",
            "Sửa ten_nhom trong sheet ThongTin, các tên ngăn bằng dấu |, ví dụ: Cần hỗ trợ|Đạt cơ bản|Nâng cao.",
        )
    nguong_diem = []
    for t in str(cau_hinh.get("nguong_diem", "")).split("|"):
        if t.strip():
            nguong_diem.append(_so_cau_hinh(t, "nguong_diem"))
    if len(nguong_diem) != len(ten_nhom) - 1:
        raise TeacherLoopError(
            f"Có {len(ten_nhom)} nhóm nhưng {len(nguong_diem)} ngưỡng điểm; cần đúng {len(ten_nhom) - 1} ngưỡng.",
            "Sửa nguong_diem trong sheet ThongTin, các ngưỡng ngăn bằng dấu |, ví dụ 4.0|5.5 cho 3 nhóm.",
        )
    if any(b <= a for a, b in pairwise(nguong_diem)):
        raise TeacherLoopError(
            "Các ngưỡng điểm phải tăng dần.",
            "Sửa nguong_diem trong sheet ThongTin, ví dụ 4.0|5.5.",
        )
    return {
        "ten_nhom": ten_nhom,
        "nguong_diem": nguong_diem,
        "nguong_dat_muc": _so_cau_hinh(cau_hinh.get("nguong_dat_muc", "0.5"), "nguong_dat_muc"),
    }


def chia_nhom_diem(diem: float, nguong: list[float], so_nhom: int) -> int:
    """Nhóm theo điểm. Điểm bằng ngưỡng cuối vẫn ở nhóm N−1."""
    for k, ng in enumerate(nguong, start=1):
        if diem < ng:
            return k
    if diem == nguong[-1]:
        return so_nhom - 1
    return so_nhom


def chuan_hoa_muc_do(s) -> str:
    """Đưa mức độ về đúng tên chuẩn Biết/Hiểu/Vận dụng; không khớp thì trả nguyên văn."""
    t = chuan_hoa_chuoi(s)
    for muc in MUC_DO:
        if t.casefold() == muc.casefold():
            return muc
    return t


def ty_le_theo_muc(kq: KetQuaCham, don_vis: list[DonVi]) -> dict[str, float | None]:
    """Tỷ lệ đúng từng mức của một học sinh; None nếu mức không có đơn vị nào."""
    index = {dv.khoa: dv for dv in don_vis}
    dem: dict[str, list[int]] = {}
    for khoa, d in kq.dung.items():
        dv = index.get(khoa)
        if dv is None or chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            continue
        muc = chuan_hoa_muc_do(dv.muc_do)
        if not muc:
            continue
        g = dem.setdefault(muc, [0, 0])
        g[0] += 1
        if d == 1:
            g[1] += 1
    return {muc: (dem[muc][1] / dem[muc][0] if muc in dem else None) for muc in MUC_DO}


def chia_nhom_muc_do(ty_le: dict[str, float | None], nguong_dat_muc: float, so_nhom: int) -> tuple[int, int, int]:
    """Nhóm theo mức độ. Trả (nhóm, bậc t, số mức L)."""
    co = [m for m in ty_le if ty_le[m] is not None]
    so_muc = len(co)
    if so_muc == 0:
        raise TeacherLoopError(
            "Không có đơn vị nào được gán mức độ nên không chia nhóm theo mức độ được.",
            "Điền cột Mức độ trong bảng câu hỏi (Biết, Hiểu, Vận dụng), hoặc dùng cách chia nhóm theo điểm.",
        )
    bac = 0
    for muc in co:
        if ty_le[muc] >= nguong_dat_muc:
            bac += 1
        else:
            break
    nhom = math.floor(bac * (so_nhom - 1) / so_muc + 0.5) + 1
    return nhom, bac, so_muc


def _so_vn(v: float) -> str:
    """Số kiểu Việt Nam: dấu phẩy thập phân, ít nhất một chữ số sau dấu phẩy."""
    s = f"{v:.2f}".rstrip("0")
    if s.endswith("."):
        s += "0"
    return s.replace(".", ",")


def _ly_do_diem(diem: float, nhom: int, cfg: dict) -> str:
    ten = cfg["ten_nhom"][nhom - 1]
    nguong = cfg["nguong_diem"]
    so_nhom = len(cfg["ten_nhom"])
    if nhom == 1:
        return f"Điểm {_so_vn(diem)} dưới ngưỡng {_so_vn(nguong[0])} nên vào nhóm 1 ({ten})."
    if nhom == so_nhom:
        return f"Điểm {_so_vn(diem)} trên ngưỡng {_so_vn(nguong[-1])} nên vào nhóm {so_nhom} ({ten})."
    if diem == nguong[-1]:
        return f"Điểm {_so_vn(diem)} bằng ngưỡng {_so_vn(nguong[-1])} nên vẫn ở nhóm {nhom} ({ten})."
    return (
        f"Điểm {_so_vn(diem)} từ ngưỡng {_so_vn(nguong[nhom - 2])} đến ngưỡng {_so_vn(nguong[nhom - 1])} "
        f"nên vào nhóm {nhom} ({ten})."
    )


def _ly_do_muc_do(ty_le: dict[str, float | None], nhom: int, bac: int, so_muc: int, cfg: dict) -> str:
    ten = cfg["ten_nhom"][nhom - 1]
    phan = ", ".join(
        f"{muc} {_so_vn(ty_le[muc])}" for muc in ty_le if ty_le[muc] is not None
    )
    return f"Đạt {bac}/{so_muc} mức liên tiếp ({phan}) nên vào nhóm {nhom} ({ten})."


def chia_nhom_de_xuat(ket_qua_list: list[KetQuaCham], don_vis: list[DonVi], cau_hinh: dict) -> dict[str, dict]:
    """Chia nhóm đề xuất cho từng học sinh. Trả {ma_hs: {nhom, ly_do}}."""
    cfg = doc_cau_hinh_nhom(cau_hinh)
    cach = str(cau_hinh.get("cach_chia_nhom", "diem")).strip() or "diem"
    so_nhom = len(cfg["ten_nhom"])
    ket_qua: dict[str, dict] = {}
    for kq in ket_qua_list:
        if cach == "diem":
            nhom = chia_nhom_diem(kq.diem, cfg["nguong_diem"], so_nhom)
            ly_do = _ly_do_diem(kq.diem, nhom, cfg)
        elif cach == "muc_do":
            ty_le = ty_le_theo_muc(kq, don_vis)
            nhom, bac, so_muc = chia_nhom_muc_do(ty_le, cfg["nguong_dat_muc"], so_nhom)
            ly_do = _ly_do_muc_do(ty_le, nhom, bac, so_muc, cfg)
        else:
            raise TeacherLoopError(
                f"Cách chia nhóm '{cach}' không hỗ trợ.",
                "Đặt cach_chia_nhom trong sheet ThongTin là 'diem' hoặc 'muc_do'.",
            )
        ket_qua[kq.ma_hs] = {"nhom": nhom, "ly_do": ly_do}
    return ket_qua


def nhan_nhom_co_nguong(cau_hinh: dict, ten_nhom: list[str]) -> list[str]:
    """Nhãn nhóm kèm ngưỡng điểm, dùng nguyên văn trong báo cáo.

    Ví dụ 3 nhóm, ngưỡng 4.0|5.5: 'Dưới 4,0', 'Từ 4,0 đến 5,5', 'Trên 5,5'.
    Chia theo mức độ thì không có ngưỡng điểm, trả tên nhóm.
    """
    cach = str(cau_hinh.get("cach_chia_nhom", "diem"))
    if cach != "diem":
        return list(ten_nhom)
    nguong = [float(t.replace(",", ".")) for t in str(cau_hinh.get("nguong_diem", "")).split("|") if t.strip()]
    so_nhom = len(ten_nhom)
    if len(nguong) != so_nhom - 1:
        return list(ten_nhom)
    nhan = []
    for k in range(1, so_nhom + 1):
        if k == 1:
            nhan.append(f"Đến {_so_vn(nguong[0])}" if so_nhom == 2 else f"Dưới {_so_vn(nguong[0])}")
        elif k == so_nhom:
            nhan.append(f"Trên {_so_vn(nguong[-1])}")
        elif k == so_nhom - 1:
            nhan.append(f"Từ {_so_vn(nguong[k - 2])} đến {_so_vn(nguong[k - 1])}")
        else:
            nhan.append(f"Từ {_so_vn(nguong[k - 2])} đến dưới {_so_vn(nguong[k - 1])}")
    return nhan
