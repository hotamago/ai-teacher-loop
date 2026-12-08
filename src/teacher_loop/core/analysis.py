"""Phân tích một bài: tổng quan, theo lớp/phần/câu/chủ đề/mức độ, điểm nghẽn, phương án nhiễu, điểm yếu."""

from __future__ import annotations

import math

from teacher_loop.core.grouping import chia_nhom_de_xuat, chuan_hoa_muc_do
from teacher_loop.core.models import DonVi, KetQuaCham, PhanTichBai
from teacher_loop.core.stats import do_lech_chuan, lam_tron, trung_binh
from teacher_loop.core.text import chuan_hoa_chuoi, chuan_hoa_tra_loi


def ten_chan_doan(dv: DonVi) -> str:
    """Tên gom chẩn đoán: chủ đề, không có thì nội dung, không nữa thì phần.câu."""
    return chuan_hoa_chuoi(dv.chu_de) or chuan_hoa_chuoi(dv.noi_dung) or f"{dv.phan}.{dv.cau}"


def _thong_ke_luot(gom: dict[str, dict]) -> list[dict]:
    ket_qua = []
    for ten, g in gom.items():
        so_luot = g["so_luot"]
        ket_qua.append(
            {
                "ten": ten,
                "so_don_vi": len(g["so_don_vi"]),
                "so_hoc_sinh": len(g["hoc_sinh"]),
                "so_luot": so_luot,
                "so_dung": g["so_dung"],
                "so_trong": g["so_trong"],
                "ty_le_dung": lam_tron(g["so_dung"] / so_luot, 4) if so_luot else None,
            }
        )
    return ket_qua


def _gom_luot(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict], khoa_chon) -> dict[str, dict]:
    gom: dict[str, dict] = {}
    for kq in ket_qua_list:
        index = index_theo_de.get(kq.ma_de, {})
        for khoa, d in kq.dung.items():
            dv = index.get(khoa)
            if dv is None:
                continue
            ten = khoa_chon(dv)
            if not ten:
                continue
            g = gom.setdefault(
                ten,
                {"so_don_vi": set(), "so_luot": 0, "so_dung": 0, "so_trong": 0, "hoc_sinh": set()},
            )
            g["so_don_vi"].add((dv.ma_de, dv.phan, dv.cau))
            g["so_luot"] += 1
            g["hoc_sinh"].add(kq.ma_hs)
            if d == 1:
                g["so_dung"] += 1
            elif d is None:
                g["so_trong"] += 1
    return gom


def _tong_quan(ket_qua_list: list[KetQuaCham], nhom: dict[str, dict], ten_nhom: list[str]) -> dict:
    diem = [kq.diem for kq in ket_qua_list]
    phan_bo = {ten: 0 for ten in ten_nhom}
    for kq in ket_qua_list:
        n = nhom.get(kq.ma_hs, {}).get("nhom")
        if n and 1 <= n <= len(ten_nhom):
            phan_bo[ten_nhom[n - 1]] += 1
    return {
        "so_hoc_sinh": len(ket_qua_list),
        "trung_binh": lam_tron(trung_binh(diem), 2) if diem else None,
        "do_lech_chuan": lam_tron(do_lech_chuan(diem), 2) if len(diem) >= 2 else None,
        "thap_nhat": min(diem) if diem else None,
        "cao_nhat": max(diem) if diem else None,
        "phan_bo_nhom": phan_bo,
    }


def _theo_lop(ket_qua_list: list[KetQuaCham], nhom: dict[str, dict], ten_nhom: list[str]) -> list[dict]:
    theo_lop: dict[str, list[KetQuaCham]] = {}
    for kq in ket_qua_list:
        theo_lop.setdefault(kq.lop or "(chưa ghi lớp)", []).append(kq)
    ket_qua = []
    for lop in sorted(theo_lop):
        ds = theo_lop[lop]
        diem = [kq.diem for kq in ds]
        phan_bo = {ten: 0 for ten in ten_nhom}
        for kq in ds:
            n = nhom.get(kq.ma_hs, {}).get("nhom")
            if n and 1 <= n <= len(ten_nhom):
                phan_bo[ten_nhom[n - 1]] += 1
        ket_qua.append(
            {
                "lop": lop,
                "so_hoc_sinh": len(ds),
                "trung_binh": lam_tron(trung_binh(diem), 2),
                "do_lech_chuan": lam_tron(do_lech_chuan(diem), 2) if len(diem) >= 2 else None,
                "thap_nhat": min(diem),
                "cao_nhat": max(diem),
                "phan_bo_nhom": phan_bo,
            }
        )
    return ket_qua


def _theo_phan(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    gom = _gom_luot(ket_qua_list, index_theo_de, lambda dv: dv.phan)
    ket_qua = _thong_ke_luot(gom)
    diem_phan: dict[str, list[float]] = {}
    for kq in ket_qua_list:
        for phan, diem in kq.diem_phan.items():
            diem_phan.setdefault(phan, []).append(diem)
    for dong in ket_qua:
        ds = diem_phan.get(dong["ten"], [])
        dong["diem_trung_binh"] = lam_tron(trung_binh(ds), 2) if ds else None
    ket_qua.sort(key=lambda d: d["ten"])
    return ket_qua


def _theo_cau(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    """Gom các mã đề cùng nội dung câu (câu gốc)."""

    def khoa(dv: DonVi) -> str:
        noi_dung = chuan_hoa_chuoi(dv.noi_dung)
        return noi_dung or f"{dv.phan}.{dv.cau}"

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    ket_qua.sort(key=lambda d: (-(d["ty_le_dung"] or 0), d["ten"]))
    return ket_qua


def _theo_chu_de(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    def khoa(dv: DonVi) -> str:
        if chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            return ""
        return ten_chan_doan(dv)

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    ket_qua.sort(key=lambda d: (d["ty_le_dung"] if d["ty_le_dung"] is not None else 1, d["ten"]))
    return ket_qua


def _theo_muc_do(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    def khoa(dv: DonVi) -> str:
        if chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            return ""
        return chuan_hoa_muc_do(dv.muc_do)

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    thu_tu = {"Biết": 0, "Hiểu": 1, "Vận dụng": 2}
    ket_qua.sort(key=lambda d: (thu_tu.get(d["ten"], 9), d["ten"]))
    return ket_qua


def _phuong_an_nhieu(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    ket_qua = []
    for ma_de in sorted(index_theo_de):
        hs_cua_de = [kq for kq in ket_qua_list if kq.ma_de == ma_de]
        if not hs_cua_de:
            continue
        for khoa, dv in index_theo_de[ma_de].items():
            if dv.phan != "I":
                continue
            dap_an = chuan_hoa_tra_loi(dv.dap_an, "I")
            dem: dict[str, int] = {}
            for kq in hs_cua_de:
                tl = chuan_hoa_tra_loi(kq.tra_loi.get(khoa, ""), "I")
                if tl:
                    dem[tl] = dem.get(tl, 0) + 1
            sai = {a: n for a, n in dem.items() if a != dap_an}
            if not sai:
                continue
            phuong_an, so_hs = min(sai.items(), key=lambda kv: (-kv[1], kv[0]))
            ket_qua.append(
                {
                    "ma_de": ma_de,
                    "cau": dv.cau,
                    "dap_an": dap_an,
                    "phuong_an": phuong_an,
                    "so_hs": so_hs,
                    "ty_le": lam_tron(so_hs / len(hs_cua_de), 4),
                }
            )
    ket_qua.sort(key=lambda d: (-d["so_hs"], d["ma_de"], d["cau"]))
    return ket_qua


def thong_ke_chu_de_theo_hoc_sinh(
    ket_qua_list: list[KetQuaCham],
    index_theo_de: dict[str, dict],
    nguong_yeu: float,
    so_cau_toi_thieu: int,
    so_diem_yeu_toi_da: int,
) -> dict[str, list[dict]]:
    """Mỗi học sinh: mọi chủ đề chẩn đoán với tỷ lệ đúng và cờ điểm yếu, đã sắp xếp."""
    ket_qua: dict[str, list[dict]] = {}
    for kq in ket_qua_list:
        index = index_theo_de.get(kq.ma_de, {})
        theo_chu_de: dict[str, list[int]] = {}
        for khoa, d in kq.dung.items():
            dv = index.get(khoa)
            if dv is None or chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
                continue
            ten = ten_chan_doan(dv)
            g = theo_chu_de.setdefault(ten, [0, 0])
            g[0] += 1
            if d == 1:
                g[1] += 1
        dong = []
        for ten, (so_don_vi, so_dung) in theo_chu_de.items():
            ty_le = so_dung / so_don_vi
            dong.append(
                {
                    "chu_de": ten,
                    "so_don_vi": so_don_vi,
                    "so_dung": so_dung,
                    "ty_le": lam_tron(ty_le, 4),
                    "la_diem_yeu": ty_le < nguong_yeu and so_don_vi >= so_cau_toi_thieu,
                }
            )
        dong.sort(key=lambda d: (d["ty_le"], -d["so_don_vi"], d["chu_de"]))
        ket_qua[kq.ma_hs] = dong
    return ket_qua


def _diem_yeu(
    ket_qua_list: list[KetQuaCham],
    index_theo_de: dict[str, dict],
    nguong_yeu: float,
    so_cau_toi_thieu: int,
    so_diem_yeu_toi_da: int,
) -> dict[str, list[dict]]:
    tat_ca = thong_ke_chu_de_theo_hoc_sinh(
        ket_qua_list, index_theo_de, nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da
    )
    return {
        ma: [d for d in dong if d["la_diem_yeu"]][:so_diem_yeu_toi_da]
        for ma, dong in tat_ca.items()
    }


def hoc_sinh_can_chu_y(
    ket_qua_list: list[KetQuaCham],
    chu_de_theo_hs: dict[str, list[dict]],
    so_diem_yeu_toi_da: int,
) -> list[dict]:
    """Học sinh nhóm 1 có điểm thuộc nhóm thấp nhất của lớp, ít nhất 3 em mỗi lớp.

    Nhóm thấp nhất của lớp là max(3, 10% số học sinh) em điểm thấp nhất; em đồng điểm ở
    ngưỡng thì lấy hết. Mỗi em kèm tối đa so_diem_yeu_toi_da điểm yếu lấy từ ChuDe của chính
    em; không có thì ghi "chưa đủ căn cứ".
    """
    theo_lop: dict[str, list[KetQuaCham]] = {}
    for kq in ket_qua_list:
        theo_lop.setdefault(kq.lop or "", []).append(kq)
    ket_qua: list[dict] = []
    for lop in sorted(theo_lop):
        hs = theo_lop[lop]
        k = max(3, math.ceil(0.1 * len(hs)))
        diem_sap = sorted(kq.diem for kq in hs)
        nguong = diem_sap[min(k, len(hs)) - 1]
        nhom_1 = sorted((kq for kq in hs if kq.nhom == 1), key=lambda kq: (kq.diem, kq.ma_hs))
        chon = [kq for kq in nhom_1 if kq.diem <= nguong]
        if len(chon) < 3:
            chon = nhom_1[:3]
        for kq in chon:
            yeu = [d["chu_de"] for d in chu_de_theo_hs.get(kq.ma_hs, []) if d["la_diem_yeu"]][
                :so_diem_yeu_toi_da
            ]
            ket_qua.append(
                {
                    "ma_hs": kq.ma_hs,
                    "lop": kq.lop,
                    "diem": kq.diem,
                    "diem_yeu": yeu,
                    "ghi_chu": "" if yeu else "chưa đủ căn cứ",
                }
            )
    return ket_qua


def phan_tich_ket_qua(
    ma_bai: str,
    ket_qua_list: list[KetQuaCham],
    don_vis: list[DonVi],
    cau_hinh: dict,
) -> PhanTichBai:
    """Phân tích một bài theo đặc tả mục 6. Trả dữ liệu thuần, không ghi file."""
    if not ket_qua_list:
        return PhanTichBai(ma_bai=ma_bai, canh_bao=["Chưa có kết quả học sinh nào cho bài này."])
    index_theo_de: dict[str, dict] = {}
    for dv in don_vis:
        index_theo_de.setdefault(dv.ma_de, {})[dv.khoa] = dv
    nhom = chia_nhom_de_xuat(ket_qua_list, don_vis, cau_hinh)
    ten_nhom = [t.strip() for t in str(cau_hinh.get("ten_nhom", "")).split("|") if t.strip()]
    nguong_yeu = float(str(cau_hinh.get("nguong_yeu", "0.5")).replace(",", "."))
    so_cau_toi_thieu = int(float(str(cau_hinh.get("so_cau_toi_thieu", "2")).replace(",", ".")))
    so_diem_yeu_toi_da = int(float(str(cau_hinh.get("so_diem_yeu_toi_da", "3")).replace(",", ".")))

    canh_bao: list[str] = []
    thieu_chu_de = sorted(
        {
            f"{dv.phan}.{dv.cau}"
            for dv in don_vis
            if not chuan_hoa_chuoi(dv.chu_de) and not chuan_hoa_chuoi(dv.noi_dung)
        }
    )
    if thieu_chu_de:
        canh_bao.append(
            "Một số đơn vị chưa có chủ đề và nội dung, tạm gom theo phần.câu: " + ", ".join(thieu_chu_de[:10])
        )
    thieu_muc_do = sorted({dv.phan for dv in don_vis if not chuan_hoa_chuoi(dv.muc_do)})
    if thieu_muc_do:
        canh_bao.append(
            "Một số đơn vị chưa gán mức độ nên không vào phân tích theo mức độ: phần " + ", ".join(thieu_muc_do)
        )

    theo_chu_de = _theo_chu_de(ket_qua_list, index_theo_de)
    diem_nghen = [d for d in theo_chu_de if d["ty_le_dung"] is not None and d["ty_le_dung"] < nguong_yeu]
    return PhanTichBai(
        ma_bai=ma_bai,
        tong_quan=_tong_quan(ket_qua_list, nhom, ten_nhom),
        theo_lop=_theo_lop(ket_qua_list, nhom, ten_nhom),
        theo_phan=_theo_phan(ket_qua_list, index_theo_de),
        theo_cau=_theo_cau(ket_qua_list, index_theo_de),
        theo_chu_de=theo_chu_de,
        theo_muc_do=_theo_muc_do(ket_qua_list, index_theo_de),
        diem_nghen=diem_nghen,
        phuong_an_nhieu=_phuong_an_nhieu(ket_qua_list, index_theo_de),
        diem_yeu=_diem_yeu(ket_qua_list, index_theo_de, nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da),
        canh_bao=canh_bao,
    )


def sap_cau(cau: str) -> tuple[int, str]:
    """Khóa sắp xếp nhãn câu: '10' sau '9', '1a' sau '1'."""
    so = "".join(ch for ch in cau if ch.isdigit())
    return (int(so) if so else 0, cau)


def day_tra_loi(kq: KetQuaCham, don_vis: list[DonVi], ma_de: str) -> list[tuple[str, str]]:
    """Theo từng phần: dãy 'câu: trả lời/đáp án', đánh dấu câu sai. Dùng cho phiếu cá nhân."""
    theo_phan: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        if dv.ma_de != ma_de:
            continue
        theo_phan.setdefault(dv.phan, []).append(dv)
    ket_qua = []
    for phan in sorted(theo_phan):
        ds = sorted(theo_phan[phan], key=lambda dv: sap_cau(dv.cau))
        phan_doan = []
        for dv in ds:
            tra_loi = chuan_hoa_chuoi(kq.tra_loi.get(dv.khoa, "")) or "–"
            dap_an = chuan_hoa_chuoi(dv.dap_an) or "–"
            d = kq.dung.get(dv.khoa)
            if d == 1:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an}")
            elif d == 0:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an} ✗")
            else:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an} (trống)")
        ket_qua.append((phan, ", ".join(phan_doan)))
    return ket_qua
