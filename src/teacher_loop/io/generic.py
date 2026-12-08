"""Đọc bảng tổng quát: mỗi dòng một học sinh, mỗi câu một cột ghi đúng/sai hoặc điểm.

Định dạng khác (Azota, Google Forms, chấm tay) chỉ cần thêm một lớp đọc như file này.
"""

from __future__ import annotations

import re

from teacher_loop.core.models import BanGhiHocSinh, DonVi, DuLieuDoc, KhoaDonVi
from teacher_loop.core.text import chuan_hoa_chuoi, khoa_tieu_de
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.xlsx import chuoi_gia_tri, doc_rows, mo_workbook, o_gia_tri, so_gia_tri

COT_DINH_DANH_TQ = {
    "ho ten": "ho_ten",
    "ma hs": "ma_hs",
    "so bao danh": "so_bao_danh",
    "lop": "lop",
    "ma de": "ma_de",
    "ma de thi": "ma_de",
    "diem": "diem_goc",
    "ngay sinh": "ngay_sinh",
    "ghi chu": "ghi_chu",
    "stt": "stt",
}

_DUNG_TQ = {"d", "đ", "1", "true", "t", "đúng", "dung", "x"}
_SAI_TQ = {"s", "0", "false", "f", "sai"}
_KIEU_GIA_TRI = ("tu_dong", "dung_sai", "diem", "tra_loi")


def _phan_tu_so(s: str) -> str | None:
    s = s.casefold()
    if s in ("i", "1"):
        return "I"
    if s in ("ii", "2"):
        return "II"
    if s in ("iii", "3"):
        return "III"
    return None


def _parse_cot_cau(v) -> tuple[str | None, str] | None:
    """Tiêu đề cột câu → (phần hoặc None, nhãn câu). Không phải cột câu thì None."""
    t = chuan_hoa_chuoi(v).casefold()
    if not t:
        return None
    t = re.sub(r"^(câu|cau)\s+", "", t)
    phan = None
    m = re.match(r"^(?:phần|phan|p)\s*([ivx]+|\d)\s*[.\-:_ ]*\s*(.*)$", t)
    if m:
        phan = _phan_tu_so(m.group(1))
        t = re.sub(r"^(câu|cau)\s+", "", m.group(2).strip(" .-:_"))
    else:
        m = re.match(r"^([ivx]+|\d)\s*[.\-:_]\s*(.*)$", t)
        if m:
            phan = _phan_tu_so(m.group(1))
            t = re.sub(r"^(câu|cau)\s+", "", m.group(2).strip(" .-:_"))
    if not re.fullmatch(r"\d{1,3}[a-d]?", t):
        return None
    return phan, t


def _la_dung_sai(v) -> bool:
    return chuan_hoa_chuoi(v).casefold() in _DUNG_TQ | _SAI_TQ


def _la_phuong_an(v) -> bool:
    t = chuan_hoa_chuoi(v)
    return len(t) == 1 and t.isalpha()


def _kieu_cot(values: list) -> str | None:
    co = [v for v in values if chuoi_gia_tri(v)]
    if not co:
        return None
    if all(_la_dung_sai(v) for v in co):
        return "dung_sai"
    if all(_la_phuong_an(v) for v in co):
        return "tra_loi"
    if all(so_gia_tri(v) is not None for v in co):
        return "diem"
    return None


def _tim_tieu_de_tq(rows: list[list]) -> int | None:
    for i, row in enumerate(rows[:20]):
        keys = {khoa_tieu_de(v) for v in row if chuan_hoa_chuoi(v)}
        if keys & {"ho ten", "ma hs", "so bao danh"} and len(keys) >= 2:
            return i
    return None


def la_bang_tong_quat(rows: list[list]) -> bool:
    return _tim_tieu_de_tq(rows) is not None


def _giai_phan(
    phan: str | None,
    nhan: str,
    don_vis_tham_khao: list[DonVi] | None,
    canh_bao: list[str],
) -> str:
    if phan:
        return phan
    if don_vis_tham_khao:
        khop = {dv.phan for dv in don_vis_tham_khao if dv.cau == nhan}
        if len(khop) == 1:
            return next(iter(khop))
        if len(khop) > 1:
            raise TeacherLoopError(
                f"Cột câu '{nhan}' có ở nhiều phần ({', '.join(sorted(khop))}) nên không biết thuộc phần nào.",
                f"Ghi rõ phần trong tiêu đề cột, ví dụ 'I.{nhan}' hoặc 'III.{nhan}'.",
            )
    if nhan[-1] in "abcd":
        return "II"
    canh_bao.append(f"Cột câu '{nhan}' không ghi phần, tạm coi là phần I.")
    return "I"


def doc_bang_tong_quat(
    path: str,
    ten_sheet: str | None = None,
    don_vis_tham_khao: list[DonVi] | None = None,
    kieu_gia_tri: str = "tu_dong",
) -> DuLieuDoc:
    """Đọc bảng tổng quát thành dữ liệu thuần."""
    if kieu_gia_tri not in _KIEU_GIA_TRI:
        raise TeacherLoopError(
            f"Kiểu giá trị '{kieu_gia_tri}' không hỗ trợ.",
            "Dùng một trong: tu_dong, dung_sai, diem, tra_loi.",
        )
    with mo_workbook(path) as wb:
        ws = wb[ten_sheet] if ten_sheet and ten_sheet in wb.sheetnames else wb.worksheets[0]
        rows = doc_rows(ws)
    h = _tim_tieu_de_tq(rows)
    if h is None:
        raise TeacherLoopError(
            f"File '{path}' không có dòng tiêu đề bảng tổng quát.",
            "Dòng tiêu đề cần cột định danh (Họ tên, Mã HS hoặc Số báo danh) và cột Lớp.",
        )
    header = rows[h]
    dinh_danh: dict[str, int] = {}
    cot_cau: list[tuple[int, str | None, str]] = []
    for j, v in enumerate(header):
        key = khoa_tieu_de(v)
        if key in COT_DINH_DANH_TQ:
            dinh_danh[COT_DINH_DANH_TQ[key]] = j
            continue
        parsed = _parse_cot_cau(v)
        if parsed:
            cot_cau.append((j, parsed[0], parsed[1]))
    if not cot_cau:
        raise TeacherLoopError(
            f"File '{path}' không có cột câu nào.",
            "Đặt tiêu đề cột câu dạng '1', '1a', 'Câu 1', 'I.1' hoặc 'III.2'.",
        )
    canh_bao: list[str] = []
    if "lop" not in dinh_danh:
        canh_bao.append("Bảng không có cột Lớp; học sinh sẽ không có lớp.")

    # Kiểu giá trị từng cột
    du_lieu_cot: list[tuple[int, str, str, str]] = []
    for j, phan, nhan in cot_cau:
        values = [o_gia_tri(r, j) for r in rows[h + 1 :]]
        kieu = _kieu_cot(values)
        if kieu is None:
            if not any(chuoi_gia_tri(v) for v in values):
                canh_bao.append(f"Bỏ cột câu '{nhan}' vì không có dữ liệu.")
                continue
            raise TeacherLoopError(
                f"Cột câu '{nhan}' có giá trị không hiểu được.",
                "Mỗi ô ghi đúng/sai (D/S, Đ/S, 1/0) hoặc điểm; hoặc dùng kieu_gia_tri để chỉ rõ.",
            )
        if kieu_gia_tri != "tu_dong":
            kieu = kieu_gia_tri
        phan = _giai_phan(phan, nhan, don_vis_tham_khao, canh_bao)
        du_lieu_cot.append((j, phan, nhan, kieu))

    if kieu_gia_tri == "tra_loi" or any(k == "tra_loi" for _, _, _, k in du_lieu_cot):
        thieu = [
            f"{p}.{c}"
            for _, p, c, k in du_lieu_cot
            if k == "tra_loi" and not any(dv.phan == p and dv.cau == c and chuan_hoa_chuoi(dv.dap_an) for dv in (don_vis_tham_khao or []))
        ]
        if thieu:
            raise TeacherLoopError(
                "Cột ghi phương án trả lời nhưng bảng câu hỏi thiếu đáp án cho: " + ", ".join(thieu[:10]) + ".",
                "Điền cột Đáp án trong bảng câu hỏi, hoặc ghi đúng/sai trực tiếp trong bảng kết quả.",
            )

    ban_ghi_list: list[BanGhiHocSinh] = []
    for chi_so, r in enumerate(rows[h + 1 :], start=h + 2):
        ten = chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("ho_ten")))
        ma_hs = chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("ma_hs")))
        sbd = chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("so_bao_danh")))
        if not ten and not ma_hs and not sbd:
            continue
        bg = BanGhiHocSinh(
            ho_ten=ten,
            ma_hs=ma_hs,
            so_bao_danh=sbd,
            ngay_sinh=chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("ngay_sinh"))),
            lop=chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("lop"))),
            ma_de=chuoi_gia_tri(o_gia_tri(r, dinh_danh.get("ma_de"))),
            diem_goc=so_gia_tri(o_gia_tri(r, dinh_danh.get("diem_goc"))),
            dong=chi_so,
        )
        for j, phan, nhan, kieu in du_lieu_cot:
            khoa: KhoaDonVi = (phan, nhan)
            v = o_gia_tri(r, j)
            bg.tra_loi[khoa] = chuoi_gia_tri(v)
            if kieu == "dung_sai":
                t = chuan_hoa_chuoi(v).casefold()
                bg.dung[khoa] = 1 if t in _DUNG_TQ else (0 if t in _SAI_TQ else None)
            elif kieu == "diem":
                so = so_gia_tri(v)
                if so is not None:
                    bg.diem_truc_tiep[khoa] = so
                    bg.dung[khoa] = 1 if so > 0 else 0
                else:
                    bg.dung[khoa] = None
            else:
                bg.dung[khoa] = None
        ban_ghi_list.append(bg)

    if not ban_ghi_list:
        raise TeacherLoopError(
            f"File '{path}' không có dòng học sinh nào.",
            "Kiểm tra dữ liệu phải bắt đầu ngay sau dòng tiêu đề.",
        )
    hop_le: dict[str, set[KhoaDonVi]] = {}
    for bg in ban_ghi_list:
        s = hop_le.setdefault(bg.ma_de, set())
        for _, phan, nhan, _ in du_lieu_cot:
            s.add((phan, nhan))
    return DuLieuDoc(hoc_sinh=ban_ghi_list, don_vi_hop_le=hop_le, canh_bao=canh_bao)
