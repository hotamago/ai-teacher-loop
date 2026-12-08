"""Tiến bộ, so sánh thực nghiệm – đối chứng, tổng hợp thời gian. Lõi thuần."""

from __future__ import annotations

from itertools import pairwise

from teacher_loop.core.models import DonVi, KetQuaCham
from teacher_loop.core.stats import (
    cohens_d,
    do_lech_chuan,
    kiem_dinh_welch,
    lam_tron,
    mo_ta_muc_anh_huong,
    trung_binh,
)
from teacher_loop.core.text import chuan_hoa_chuoi


def _bai_theo_ngay(bai_list: list[dict]) -> list[dict]:
    """Sắp bài theo ngày; bài không có ngày xuống cuối, giữ thứ tự gốc."""
    co_ngay = [b for b in bai_list if chuan_hoa_chuoi(b.get("ngay"))]
    khong_ngay = [b for b in bai_list if not chuan_hoa_chuoi(b.get("ngay"))]
    co_ngay.sort(key=lambda b: chuan_hoa_chuoi(b["ngay"]))
    return co_ngay + khong_ngay


def tinh_tien_bo(
    ket_qua_theo_bai: dict[str, list[KetQuaCham]],
    bai_list: list[dict],
    diem_yeu_theo_bai: dict[str, dict[str, list[dict]]] | None = None,
    can_thiep_list: list[dict] | None = None,
    ma_hs: str | None = None,
    lop: str | None = None,
) -> dict:
    """Tiến bộ của một em, một lớp hoặc cả sổ.

    ket_qua_theo_bai: {ma_bai: [KetQuaCham]}; bai_list: dòng BaiKiemTra.
    """
    bai_sap_xep = _bai_theo_ngay(bai_list)
    ma_bai_theo_thu_tu = [b["ma_bai"] for b in bai_sap_xep]
    diem_yeu_theo_bai = diem_yeu_theo_bai or {}
    can_thiep_list = can_thiep_list or []

    # Học sinh cần xét
    tat_ca: dict[str, dict] = {}
    for ma_bai in ma_bai_theo_thu_tu:
        for kq in ket_qua_theo_bai.get(ma_bai, []):
            if ma_hs and kq.ma_hs != ma_hs:
                continue
            if lop and kq.lop != lop:
                continue
            tat_ca.setdefault(kq.ma_hs, {"ma_hs": kq.ma_hs, "lop": kq.lop, "diem": {}, "nhom": {}})
            tat_ca[kq.ma_hs]["diem"][ma_bai] = kq.diem

    hoc_sinh = []
    for ma in sorted(tat_ca):
        hs = tat_ca[ma]
        diem = hs["diem"]
        cac_bai_co = [b for b in ma_bai_theo_thu_tu if b in diem]
        chenh_lech = []
        for truoc, sau in pairwise(cac_bai_co):
            chenh_lech.append({"tu_bai": truoc, "den_bai": sau, "chenh_lech": lam_tron(diem[sau] - diem[truoc], 2)})
        if not chenh_lech:
            xu_huong = "chua-du-du-lieu"
        else:
            cuoi = chenh_lech[-1]["chenh_lech"]
            if abs(cuoi) < 0.5:
                xu_huong = "on-dinh"
            elif cuoi > 0:
                xu_huong = "tang"
            else:
                xu_huong = "giam"
        diem_yeu_con = []
        for ma_bai in cac_bai_co:
            yeu = diem_yeu_theo_bai.get(ma_bai, {}).get(ma, [])
            diem_yeu_con.append({"ma_bai": ma_bai, "chu_de": [d["chu_de"] for d in yeu]})
        hoc_sinh.append(
            {
                "ma_hs": ma,
                "lop": hs["lop"],
                "diem_theo_bai": {b: diem[b] for b in cac_bai_co},
                "chenh_lech": chenh_lech,
                "xu_huong": xu_huong,
                "diem_yeu_con": diem_yeu_con,
            }
        )

    # Bảng chuyển nhóm giữa hai bài liên tiếp
    chuyen_nhom = []
    for truoc, sau in pairwise(ma_bai_theo_thu_tu):
        nhom_truoc = {kq.ma_hs: kq for kq in ket_qua_theo_bai.get(truoc, [])}
        nhom_sau = {kq.ma_hs: kq for kq in ket_qua_theo_bai.get(sau, [])}
        dem: dict[str, int] = {}
        for ma in nhom_truoc.keys() & nhom_sau.keys():
            if ma_hs and ma != ma_hs:
                continue
            if lop and nhom_truoc[ma].lop != lop:
                continue
            a = nhom_truoc[ma].nhom
            b = nhom_sau[ma].nhom
            if a is None or b is None:
                continue
            khoa = f"{a}->{b}"
            dem[khoa] = dem.get(khoa, 0) + 1
        chuyen_nhom.append({"tu_bai": truoc, "den_bai": sau, "so_hoc_sinh": dem})

    # Biện pháp áp dụng giữa hai bài
    bien_phap = []
    for ct in can_thiep_list:
        doi_tuong = chuan_hoa_chuoi(ct.get("doi_tuong"))
        if ma_hs and doi_tuong != ma_hs:
            continue
        if lop and ma_hs and not doi_tuong.startswith("lop:"):
            continue
        bien_phap.append(
            {
                "ngay": ct.get("ngay", ""),
                "ma_bai_can_cu": ct.get("ma_bai_can_cu", ""),
                "doi_tuong": doi_tuong,
                "noi_dung": ct.get("noi_dung", ""),
                "ket_qua_sau": ct.get("ket_qua_sau", ""),
            }
        )

    return {
        "pham_vi": {"ma_hs": ma_hs, "lop": lop},
        "thu_tu_bai": ma_bai_theo_thu_tu,
        "hoc_sinh": hoc_sinh,
        "chuyen_nhom": chuyen_nhom,
        "bien_phap": bien_phap,
    }


def so_sanh_hai_nhom(
    ket_qua_truoc: list[KetQuaCham],
    ket_qua_sau: list[KetQuaCham],
    lop_thuc_nghiem: list[str],
    lop_doi_chung: list[str],
    don_vis: list[DonVi] | None = None,
    nguong_dat: float = 5.0,
) -> dict:
    """So sánh thực nghiệm và đối chứng trên hai bài trước/sau.

    Chỉ tính học sinh có mặt cả hai bài. Kiểm định t Welch trên ΔX, Cohen's d.
    """
    truoc = {kq.ma_hs: kq for kq in ket_qua_truoc}
    sau = {kq.ma_hs: kq for kq in ket_qua_sau}
    chung = sorted(truoc.keys() & sau.keys())

    def la_nhom(lop: str, ds_lop: list[str]) -> bool:
        return lop in ds_lop

    ket_qua_nhom = {}
    for ten, ds_lop in (("thuc_nghiem", lop_thuc_nghiem), ("doi_chung", lop_doi_chung)):
        ma_list = [ma for ma in chung if la_nhom(truoc[ma].lop, ds_lop)]
        diem_truoc = [truoc[ma].diem for ma in ma_list]
        diem_sau = [sau[ma].diem for ma in ma_list]
        delta = [lam_tron(b - a, 2) for a, b in zip(diem_truoc, diem_sau)]
        so_tien_bo = sum(1 for d in delta if d > 0)
        nhom1_truoc = sum(1 for ma in ma_list if truoc[ma].nhom == 1)
        nhom1_sau = sum(1 for ma in ma_list if sau[ma].nhom == 1)
        dat_truoc = sum(1 for d in diem_truoc if d >= nguong_dat)
        dat_sau = sum(1 for d in diem_sau if d >= nguong_dat)
        n = len(ma_list)
        ket_qua_nhom[ten] = {
            "lop": ds_lop,
            "so_hoc_sinh": n,
            "trung_binh_truoc": lam_tron(trung_binh(diem_truoc), 2) if diem_truoc else None,
            "trung_binh_sau": lam_tron(trung_binh(diem_sau), 2) if diem_sau else None,
            "do_lech_chuan_truoc": lam_tron(do_lech_chuan(diem_truoc), 2) if len(diem_truoc) >= 2 else None,
            "do_lech_chuan_sau": lam_tron(do_lech_chuan(diem_sau), 2) if len(diem_sau) >= 2 else None,
            "delta_x": lam_tron(trung_binh(delta), 2) if delta else None,
            "ty_le_tien_bo": lam_tron(so_tien_bo / n, 4) if n else None,
            "ty_le_nhom1_truoc": lam_tron(nhom1_truoc / n, 4) if n else None,
            "ty_le_nhom1_sau": lam_tron(nhom1_sau / n, 4) if n else None,
            "muc_giam_nhom1": lam_tron((nhom1_truoc - nhom1_sau) / n, 4) if n else None,
            "ty_le_dat_truoc": lam_tron(dat_truoc / n, 4) if n else None,
            "ty_le_dat_sau": lam_tron(dat_sau / n, 4) if n else None,
            "delta": delta,
        }

    tn = ket_qua_nhom["thuc_nghiem"]["delta"]
    dc = ket_qua_nhom["doi_chung"]["delta"]
    kiem_dinh = kiem_dinh_welch(tn, dc)
    d = cohens_d(tn, dc)
    canh_bao = []
    if len(tn) < 5 or len(dc) < 5:
        canh_bao.append(
            f"Chỉ có {len(tn)} học sinh thực nghiệm và {len(dc)} học sinh đối chứng; quá ít để kết luận chắc chắn."
        )
    if kiem_dinh is None:
        giai_thich = "Chưa đủ dữ liệu để so sánh hai nhóm lớp."
    else:
        y_nghia = "có ý nghĩa thống kê" if kiem_dinh["p"] < 0.05 else "chưa đủ ý nghĩa thống kê"
        giai_thich = (
            f"Mức tăng trung bình của lớp thực nghiệm so với đối chứng {y_nghia} "
            f"(p = {lam_tron(kiem_dinh['p'], 3)}); {mo_ta_muc_anh_huong(d)}."
        )

    theo_chu_de = []
    if don_vis:
        index = {}
        for dv in don_vis:
            index.setdefault(dv.ma_de, {})[dv.khoa] = dv
        for ten, ds_lop in (("thuc_nghiem", lop_thuc_nghiem), ("doi_chung", lop_doi_chung)):
            ma_list = [ma for ma in chung if la_nhom(truoc[ma].lop, ds_lop)]
            for nhan, nguon in (("truoc", truoc), ("sau", sau)):
                gom: dict[str, list[int]] = {}
                for ma in ma_list:
                    kq = nguon[ma]
                    for khoa, dd in kq.dung.items():
                        dv = index.get(kq.ma_de, {}).get(khoa)
                        if dv is None:
                            continue
                        chu_de = chuan_hoa_chuoi(dv.chu_de) or chuan_hoa_chuoi(dv.noi_dung) or f"{dv.phan}.{dv.cau}"
                        g = gom.setdefault(chu_de, [0, 0])
                        g[0] += 1
                        if dd == 1:
                            g[1] += 1
                for chu_de, (so_luot, so_dung) in gom.items():
                    theo_chu_de.append(
                        {
                            "nhom_lop": ten,
                            "bai": nhan,
                            "chu_de": chu_de,
                            "ty_le_dung": lam_tron(so_dung / so_luot, 4) if so_luot else None,
                        }
                    )

    return {
        "so_hoc_sinh_chung": len(chung),
        "nhom": ket_qua_nhom,
        "kiem_dinh": {
            "t": lam_tron(kiem_dinh["t"], 3) if kiem_dinh else None,
            "df": lam_tron(kiem_dinh["df"], 2) if kiem_dinh else None,
            "p": lam_tron(kiem_dinh["p"], 4) if kiem_dinh else None,
            "cohens_d": lam_tron(d, 3) if d is not None else None,
            "giai_thich": giai_thich,
        },
        "theo_chu_de": theo_chu_de,
        "canh_bao": canh_bao,
    }


def tong_hop_thoi_gian_theo_cong_viec(dong_list: list[dict]) -> dict:
    """Gom theo cong_viec: trung bình phút trước-ai và co-ai, tỷ lệ tiết kiệm."""
    gom: dict[str, dict[str, list[float]]] = {}
    for dong in dong_list:
        cong_viec = chuan_hoa_chuoi(dong.get("cong_viec"))
        cach_lam = chuan_hoa_chuoi(dong.get("cach_lam"))
        if not cong_viec or cach_lam not in ("truoc-ai", "co-ai"):
            continue
        try:
            so_phut = float(str(dong.get("so_phut", "")).replace(",", "."))
        except ValueError:
            continue
        gom.setdefault(cong_viec, {"truoc-ai": [], "co-ai": []})[cach_lam].append(so_phut)
    ket_qua = []
    for cong_viec in sorted(gom):
        truoc = gom[cong_viec]["truoc-ai"]
        sau = gom[cong_viec]["co-ai"]
        t_truoc = trung_binh(truoc)
        t_sau = trung_binh(sau)
        if t_truoc is None or t_sau is None:
            ty_le = None
            ghi_chu = "chưa đủ dữ liệu"
        elif t_truoc == 0:
            ty_le = None
            ghi_chu = "thời gian trước AI bằng 0, không tính được tỷ lệ"
        else:
            ty_le = lam_tron((t_truoc - t_sau) / t_truoc, 4)
            ghi_chu = ""
        ket_qua.append(
            {
                "cong_viec": cong_viec,
                "so_lan_truoc_ai": len(truoc),
                "so_lan_co_ai": len(sau),
                "trung_binh_truoc_ai": lam_tron(t_truoc, 1) if t_truoc is not None else None,
                "trung_binh_co_ai": lam_tron(t_sau, 1) if t_sau is not None else None,
                "ty_le_tiet_kiem": ty_le,
                "ghi_chu": ghi_chu,
            }
        )
    return {"theo_cong_viec": ket_qua}
