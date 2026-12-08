"""Chấm điểm, tự kiểm với điểm gốc, suy đáp án. Lõi thuần, không đọc ghi file."""

from __future__ import annotations

from teacher_loop.core.models import BanGhiHocSinh, DonVi, KetQuaCham, KhoaDonVi
from teacher_loop.core.stats import lam_tron
from teacher_loop.core.text import chuan_hoa_tra_loi, la_ma_hs, so_khop
from teacher_loop.errors import TeacherLoopError


def _dung_cua(ban_ghi: BanGhiHocSinh, dv: DonVi) -> int | None:
    """Đúng/sai của một đơn vị: ưu tiên cột D/S của file nguồn, không có thì so đáp án."""
    if dv.khoa in ban_ghi.dung:
        return ban_ghi.dung[dv.khoa]
    khop = so_khop(ban_ghi.tra_loi.get(dv.khoa, ""), dv.dap_an, dv.phan)
    if khop is None:
        return None
    return 1 if khop else 0


def ma_hs_cua(ban_ghi: BanGhiHocSinh) -> str:
    """Mã học sinh của một dòng: cột mã, không có thì cột Họ tên khi đã ẩn danh (chứa mã HS)."""
    if ban_ghi.ma_hs:
        return ban_ghi.ma_hs.upper()
    if la_ma_hs(ban_ghi.ho_ten):
        return ban_ghi.ho_ten.upper()
    return ""


def gom_theo_phan(don_vis: list[DonVi]) -> dict[str, list[DonVi]]:
    theo_phan: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        theo_phan.setdefault(dv.phan, []).append(dv)
    return theo_phan


def cham_diem(
    ban_ghi: BanGhiHocSinh,
    don_vis: list[DonVi],
    luat_cham: dict,
    don_vi_hop_le: set[KhoaDonVi] | None = None,
) -> KetQuaCham:
    """Chấm một học sinh theo luật chấm.

    don_vi_hop_le: bỏ đơn vị không có dữ liệu của mã đề (cột dự phòng).
    Ô bỏ trống tính là chưa đạt. Tổng làm tròn 2 chữ số.
    """
    dung_map: dict[KhoaDonVi, int | None] = {}
    diem_phan: dict[str, float] = {}
    so_dung = so_sai = so_trong = 0
    for phan, ds in gom_theo_phan(don_vis).items():
        ds = [dv for dv in ds if don_vi_hop_le is None or dv.khoa in don_vi_hop_le]
        if not ds:
            continue
        luat = luat_cham.get(phan)
        if not luat:
            continue
        kieu = luat.get("kieu", "moi_cau")
        if kieu == "moi_cau":
            diem_moi_cau = float(luat.get("diem", 0))
            tong = 0.0
            for dv in ds:
                d = _dung_cua(ban_ghi, dv)
                dung_map[dv.khoa] = d
                if d == 1:
                    tong += diem_moi_cau
                    so_dung += 1
                elif d == 0:
                    so_sai += 1
                else:
                    so_trong += 1
            diem_phan[phan] = lam_tron(tong, 2)
        elif kieu == "dung_sai_4y":
            bang = [float(x) for x in luat.get("bang_diem", [])]
            if not bang:
                raise TeacherLoopError(
                    f"Luật chấm phần {phan} kiểu dung_sai_4y nhưng thiếu bang_diem.",
                    "Thêm bang_diem vào luat_cham trong sheet ThongTin, ví dụ [0, 0.1, 0.25, 0.5, 1.0].",
                )
            nhom_cau: dict[str, list[DonVi]] = {}
            for dv in ds:
                nhom_cau.setdefault(dv.cau_goc, []).append(dv)
            tong = 0.0
            for ds_cau in nhom_cau.values():
                n = 0
                for dv in ds_cau:
                    d = _dung_cua(ban_ghi, dv)
                    dung_map[dv.khoa] = d
                    if d == 1:
                        n += 1
                        so_dung += 1
                    elif d == 0:
                        so_sai += 1
                    else:
                        so_trong += 1
                tong += bang[min(n, len(bang) - 1)]
            diem_phan[phan] = lam_tron(tong, 2)
        else:
            raise TeacherLoopError(
                f"Luật chấm phần {phan} có kiểu '{kieu}' không hỗ trợ.",
                "Dùng kieu 'moi_cau' hoặc 'dung_sai_4y' trong luat_cham.",
            )
    tong = lam_tron(sum(diem_phan.values()), 2)
    return KetQuaCham(
        ma_hs=ma_hs_cua(ban_ghi),
        lop=ban_ghi.lop,
        ma_de=ban_ghi.ma_de,
        diem=tong,
        diem_goc=ban_ghi.diem_goc,
        diem_phan=diem_phan,
        so_dung=so_dung,
        so_sai=so_sai,
        so_trong=so_trong,
        tra_loi=dict(ban_ghi.tra_loi),
        dung=dung_map,
    )


def tu_kiem(ket_qua_list: list[KetQuaCham], sai_so: float = 0.01) -> list[dict]:
    """Danh sách học sinh lệch điểm gốc quá sai_so."""
    lech = []
    for kq in ket_qua_list:
        if kq.diem_goc is None:
            continue
        if abs(kq.diem - kq.diem_goc) > sai_so:
            lech.append({"ma_hs": kq.ma_hs, "diem_tinh": kq.diem, "diem_goc": kq.diem_goc})
    return lech


def suy_dap_an(ban_ghi_list: list[BanGhiHocSinh], don_vis: list[DonVi]) -> tuple[dict[KhoaDonVi, str], list[str]]:
    """Suy đáp án cho đơn vị chưa có: câu trả lời phổ biến nhất trong các bài có D.

    Xét theo từng mã đề. Không ai đúng thì để trống và cảnh báo.
    """
    canh_bao: list[str] = []
    ket_qua: dict[KhoaDonVi, str] = {}
    for dv in don_vis:
        if chuan_hoa_tra_loi(dv.dap_an, dv.phan):
            continue
        dem: dict[str, int] = {}
        for bg in ban_ghi_list:
            if bg.ma_de != dv.ma_de:
                continue
            if bg.dung.get(dv.khoa) == 1:
                tl = chuan_hoa_tra_loi(bg.tra_loi.get(dv.khoa, ""), dv.phan)
                if tl:
                    dem[tl] = dem.get(tl, 0) + 1
        if dem:
            ket_qua[dv.khoa] = min(dem.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        else:
            canh_bao.append(
                f"Không suy được đáp án cho {dv.phan}.{dv.cau} mã đề {dv.ma_de}: không có bài nào đúng đơn vị này."
            )
    return ket_qua, canh_bao


def kiem_luat_cham(don_vis: list[DonVi], luat_cham: dict) -> list[str]:
    """Cảnh báo khi luật chấm và bảng câu hỏi không khớp phần nào."""
    canh_bao: list[str] = []
    phan_co_don_vi = set(gom_theo_phan(don_vis))
    for phan in sorted(phan_co_don_vi - set(luat_cham)):
        canh_bao.append(f"Phần {phan} có câu hỏi nhưng luật chấm không có phần này; phần này không được tính điểm.")
    for phan in sorted(set(luat_cham) - phan_co_don_vi):
        canh_bao.append(f"Luật chấm có phần {phan} nhưng bảng câu hỏi không có câu nào của phần này.")
    return canh_bao


def diem_toi_da(don_vis: list[DonVi], luat_cham: dict) -> float:
    """Điểm tối đa của bài theo luật chấm, tính cho một mã đề (lấy mã đề cao nhất)."""
    theo_de: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        theo_de.setdefault(dv.ma_de, []).append(dv)
    return max((_diem_toi_da_mot_de(ds, luat_cham) for ds in theo_de.values()), default=0.0)


def _diem_toi_da_mot_de(don_vis: list[DonVi], luat_cham: dict) -> float:
    tong = 0.0
    for phan, ds in gom_theo_phan(don_vis).items():
        luat = luat_cham.get(phan)
        if not luat:
            continue
        kieu = luat.get("kieu", "moi_cau")
        if kieu == "moi_cau":
            tong += len(ds) * float(luat.get("diem", 0))
        elif kieu == "dung_sai_4y":
            bang = [float(x) for x in luat.get("bang_diem", [])]
            so_cau = len({dv.cau_goc for dv in ds})
            tong += so_cau * (max(bang) if bang else 0.0)
    return lam_tron(tong, 2)


def cham_diem_truc_tiep(
    ban_ghi: BanGhiHocSinh,
    don_vis: list[DonVi],
    don_vi_hop_le: set[KhoaDonVi] | None = None,
) -> KetQuaCham:
    """Chấm khi bảng kết quả đã ghi điểm từng câu: tổng là tổng điểm các ô."""
    diem_phan: dict[str, float] = {}
    so_dung = so_sai = so_trong = 0
    for dv in don_vis:
        if don_vi_hop_le is not None and dv.khoa not in don_vi_hop_le:
            continue
        diem = ban_ghi.diem_truc_tiep.get(dv.khoa)
        if diem is None:
            so_trong += 1
            continue
        diem_phan[dv.phan] = diem_phan.get(dv.phan, 0.0) + diem
        if diem > 0:
            so_dung += 1
        else:
            so_sai += 1
    tong = lam_tron(sum(diem_phan.values()), 2)
    return KetQuaCham(
        ma_hs=ma_hs_cua(ban_ghi),
        lop=ban_ghi.lop,
        ma_de=ban_ghi.ma_de,
        diem=tong,
        diem_goc=ban_ghi.diem_goc,
        diem_phan={k: lam_tron(v, 2) for k, v in diem_phan.items()},
        so_dung=so_dung,
        so_sai=so_sai,
        so_trong=so_trong,
        tra_loi=dict(ban_ghi.tra_loi),
        dung=dict(ban_ghi.dung),
    )
