"""Đọc file xuất của OLM: sheet KếtQuảThi (câu trả lời, điểm gốc) và ketquathi_DS (đúng/sai).

Tìm cột theo tiêu đề, không theo vị trí. Chữ số La Mã có thể là ký tự Unicode hoặc chữ thường.
Cột dự phòng không có dữ liệu D/S trong một mã đề thì bỏ với mã đề đó.
"""

from __future__ import annotations

import re

from teacher_loop.core.models import BanGhiHocSinh, DuLieuDoc, KhoaDonVi
from teacher_loop.core.text import chuan_hoa_chuoi, chuan_hoa_phan, khoa_tieu_de
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.xlsx import chuoi_gia_tri, doc_rows, mo_workbook, o_gia_tri, so_gia_tri

COT_DINH_DANH_OLM = {
    "ho ten": "ho_ten",
    "ma hs": "ma_hs",
    "so bao danh": "so_bao_danh",
    "lop": "lop",
    "ma de thi": "ma_de",
    "ma de": "ma_de",
    "diem": "diem_goc",
    "ngay sinh": "ngay_sinh",
    "stt": "stt",
    "ghi chu": "ghi_chu",
    "phong thi": "phong_thi",
    "gioi tinh": "gioi_tinh",
    "dung": "dung",
    "sai": "sai",
}

_PHAN = ("I", "II", "III", "IV", "V")
_NHAN_CAU = re.compile(r"\d{1,3}[a-d]?")
_DUNG_OLM = {"d", "đ", "1", "true", "t", "đúng", "dung", "x"}
_SAI_OLM = {"s", "0", "false", "f", "sai"}


def _phan_tu_nhom(v) -> str | None:
    """Ô tiêu đề nhóm cột: 'Phần Ⅰ', 'phần ii', 'I' → 'I', 'II'."""
    t = chuan_hoa_chuoi(v)
    if not t:
        return None
    p = chuan_hoa_phan(t)
    if p not in _PHAN:
        return None
    thuong = t.casefold()
    if "phần" in thuong or "phan" in thuong or t.strip(" .:-_") == p:
        return p
    return None


def _la_nhan_cau(v) -> bool:
    if v is None or isinstance(v, bool):
        return False
    if isinstance(v, int):
        return 1 <= v <= 999
    if isinstance(v, float):
        return v.is_integer() and 1 <= v <= 999
    return bool(_NHAN_CAU.fullmatch(chuan_hoa_chuoi(v).casefold()))


def _chuan_nhan_cau(v) -> str:
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return chuan_hoa_chuoi(v).casefold()


def _suy_phan(nhan: str) -> str | None:
    """Không có tiêu đề nhóm: nhãn có chữ a–d là phần II; còn lại chưa rõ."""
    if nhan and nhan[-1] in "abcd":
        return "II"
    return None


def _tim_tieu_de_olm(rows: list[list]) -> int | None:
    """Dòng tiêu đề: có cột họ tên hoặc mã HS và cột lớp."""
    for i, row in enumerate(rows[:20]):
        keys = {khoa_tieu_de(v) for v in row if chuan_hoa_chuoi(v)}
        if ("ho ten" in keys or "ma hs" in keys) and "lop" in keys:
            return i
    return None


def la_olm(rows: list[list]) -> bool:
    """Có dòng tiêu đề OLM: họ tên, lớp, mã đề thi và tiêu đề nhóm Phần."""
    h = _tim_tieu_de_olm(rows)
    if h is None:
        return False
    keys = {khoa_tieu_de(v) for v in rows[h] if chuan_hoa_chuoi(v)}
    if "ma de thi" not in keys and "ma de" not in keys:
        return False
    return any(_phan_tu_nhom(v) for v in rows[h])


def _xay_ban_do(rows: list[list], header_idx: int) -> tuple[dict[str, int], list[tuple[int, str, str]]]:
    """Trả (cột định danh, danh sách cột câu (chỉ số cột, phần, câu))."""
    header = rows[header_idx]
    label_row = rows[header_idx + 1] if header_idx + 1 < len(rows) else []
    above = rows[header_idx - 1] if header_idx > 0 else []
    dinh_danh: dict[str, int] = {}
    cau_cot: list[tuple[int, str, str]] = []
    phan: str | None = None
    for j, v in enumerate(header):
        key = khoa_tieu_de(v)
        if key in COT_DINH_DANH_OLM:
            dinh_danh[COT_DINH_DANH_OLM[key]] = j
            continue
        p = _phan_tu_nhom(v)
        if p:
            phan = p
        elif j < len(above):
            p2 = _phan_tu_nhom(above[j])
            if p2:
                phan = p2
        nhan = None
        if j < len(label_row) and _la_nhan_cau(label_row[j]):
            nhan = _chuan_nhan_cau(label_row[j])
        elif _la_nhan_cau(v):
            nhan = _chuan_nhan_cau(v)
        if nhan:
            cau_cot.append((j, phan or _suy_phan(nhan) or "I", nhan))
    return dinh_danh, cau_cot


def _bat_dau_du_lieu(rows: list[list], header_idx: int, dinh_danh: dict[str, int], cau_cot) -> int:
    """Dòng dữ liệu đầu tiên: sau dòng nhãn câu nếu có."""
    sau = header_idx + 1
    if sau >= len(rows):
        return sau
    row = rows[sau]
    cot_ten = dinh_danh.get("ho_ten", dinh_danh.get("ma_hs"))
    ten_trong = not chuoi_gia_tri(o_gia_tri(row, cot_ten))
    co_nhan = any(_la_nhan_cau(o_gia_tri(row, j)) for j, _, _ in cau_cot)
    if ten_trong and co_nhan:
        return sau + 1
    return sau


def _doc_dung(v) -> int | None:
    t = chuan_hoa_chuoi(v).casefold()
    if t in _DUNG_OLM:
        return 1
    if t in _SAI_OLM:
        return 0
    return None


def _chon_sheet_olm(wb):
    ws1 = None
    ws2 = None
    for ws in wb.worksheets:
        key = khoa_tieu_de(ws.title)
        if ws1 is None and key in ("ket qua thi", "ketquathi"):
            ws1 = ws
        if ws2 is None and key.replace(" ", "") in ("ketquathids", "ket qua thi ds"):
            ws2 = ws
    if ws1 is None:
        ws1 = wb.worksheets[0]
    if ws2 is None:
        for ws in wb.worksheets:
            if ws is not ws1 and "ds" in khoa_tieu_de(ws.title).split():
                ws2 = ws
                break
    if ws2 is None and len(wb.worksheets) > 1:
        ws2 = wb.worksheets[1]
    return ws1, ws2


def doc_olm(path: str, ten_sheet: str | None = None) -> DuLieuDoc:
    """Đọc file xuất OLM thành dữ liệu thuần."""
    with mo_workbook(path) as wb:
        ws1, ws2 = _chon_sheet_olm(wb)
        if ten_sheet and ten_sheet in wb.sheetnames:
            ws1 = wb[ten_sheet]
        rows1 = doc_rows(ws1)
        rows2 = doc_rows(ws2) if ws2 is not None else []
    h1 = _tim_tieu_de_olm(rows1)
    if h1 is None:
        raise TeacherLoopError(
            f"File '{path}' không có dòng tiêu đề OLM (cần cột Họ tên và Lớp).",
            "Kiểm tra đây có phải file xuất OLM không, hoặc dùng bảng tổng quát.",
        )
    map1, cau1 = _xay_ban_do(rows1, h1)
    if "ma_de" not in map1:
        raise TeacherLoopError(
            f"File '{path}' thiếu cột Mã đề thi.",
            "File xuất OLM cần cột Mã đề thi. Kiểm tra lại file hoặc dùng bảng tổng quát.",
        )
    start1 = _bat_dau_du_lieu(rows1, h1, map1, cau1)
    h2 = _tim_tieu_de_olm(rows2) if rows2 else None
    if h2 is not None:
        map2, cau2 = _xay_ban_do(rows2, h2)
        start2 = _bat_dau_du_lieu(rows2, h2, map2, cau2)
        cot2 = {(p, c): j for j, p, c in cau2}
    else:
        map2, start2 = map1, start1
        cot2 = {(p, c): j for j, p, c in cau1}

    # Ghép dòng hai sheet: theo khóa (số báo danh, họ tên) nếu sheet 2 có tiêu đề, không thì theo dòng.
    map2_theo_khoa: dict[tuple[str, str], list] = {}
    if h2 is not None:
        for k in range(start2, len(rows2)):
            r = rows2[k]
            sbd = chuoi_gia_tri(o_gia_tri(r, map2.get("so_bao_danh")))
            ten = chuoi_gia_tri(o_gia_tri(r, map2.get("ho_ten")))
            if sbd or ten:
                map2_theo_khoa[(sbd, ten)] = r

    ban_ghi_list: list[BanGhiHocSinh] = []
    canh_bao: list[str] = []
    for k in range(start1, len(rows1)):
        row1 = rows1[k]
        ten = chuoi_gia_tri(o_gia_tri(row1, map1.get("ho_ten")))
        ma_hs = chuoi_gia_tri(o_gia_tri(row1, map1.get("ma_hs")))
        sbd = chuoi_gia_tri(o_gia_tri(row1, map1.get("so_bao_danh")))
        if not ten and not ma_hs and not sbd:
            continue
        if h2 is not None:
            row2 = map2_theo_khoa.get((sbd, ten))
            if row2 is None and start2 + (k - start1) < len(rows2):
                row2 = rows2[start2 + (k - start1)]
        else:
            row2 = rows2[start2 + (k - start1)] if start2 + (k - start1) < len(rows2) else None
        bg = BanGhiHocSinh(
            ho_ten=ten,
            ma_hs=ma_hs,
            so_bao_danh=sbd,
            ngay_sinh=chuoi_gia_tri(o_gia_tri(row1, map1.get("ngay_sinh"))),
            lop=chuoi_gia_tri(o_gia_tri(row1, map1.get("lop"))),
            ma_de=chuoi_gia_tri(o_gia_tri(row1, map1.get("ma_de"))),
            diem_goc=so_gia_tri(o_gia_tri(row1, map1.get("diem_goc"))),
            dong=k + 1,
        )
        for j, phan, cau in cau1:
            khoa: KhoaDonVi = (phan, cau)
            bg.tra_loi[khoa] = chuoi_gia_tri(o_gia_tri(row1, j))
            j2 = cot2.get(khoa)
            bg.dung[khoa] = _doc_dung(o_gia_tri(row2, j2)) if row2 is not None else None
        ban_ghi_list.append(bg)

    if not ban_ghi_list:
        raise TeacherLoopError(
            f"File '{path}' không có dòng học sinh nào.",
            "Kiểm tra dòng tiêu đề và dòng nhãn câu; dữ liệu phải bắt đầu sau dòng nhãn câu.",
        )

    # Đơn vị hợp lệ theo từng mã đề: chỉ giữ cột có dữ liệu D/S (hoặc có câu trả lời nếu không có sheet D/S).
    co_ds = any(d is not None for bg in ban_ghi_list for d in bg.dung.values())
    hop_le: dict[str, set[KhoaDonVi]] = {}
    for bg in ban_ghi_list:
        s = hop_le.setdefault(bg.ma_de, set())
        for khoa in bg.dung:
            if co_ds:
                if bg.dung.get(khoa) is not None:
                    s.add(khoa)
            elif bg.tra_loi.get(khoa):
                s.add(khoa)
    so_bo = 0
    for bg in ban_ghi_list:
        s = hop_le[bg.ma_de]
        so_bo = max(so_bo, len(bg.dung) - len(s))
    if so_bo:
        canh_bao.append(
            f"Đã bỏ tối đa {so_bo} cột không có dữ liệu D/S trong một mã đề (cột dự phòng)."
        )
    return DuLieuDoc(hoc_sinh=ban_ghi_list, don_vi_hop_le=hop_le, canh_bao=canh_bao)
