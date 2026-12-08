"""Đọc bảng câu hỏi giáo viên điền: sheet BangCauHoi hoặc tên cột của sheet CauHoi."""

from __future__ import annotations

from teacher_loop.core.grouping import chuan_hoa_muc_do
from teacher_loop.core.models import DonVi
from teacher_loop.core.text import chuan_hoa_cau, chuan_hoa_chuoi, chuan_hoa_phan, khoa_tieu_de
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.xlsx import chuoi_gia_tri, doc_rows, mo_workbook, o_gia_tri
from teacher_loop.schema import COT_BANG_CAU_HOI, COT, SHEET_BANG_CAU_HOI, SHEET_CAU_HOI

# Nhận cả nhãn giáo viên thấy lẫn tên cột trong sổ.
_TEN_COT: dict[str, str] = {khoa_tieu_de(nhan): cot for nhan, cot in COT_BANG_CAU_HOI.items()}
for _cot in COT[SHEET_CAU_HOI]:
    _TEN_COT.setdefault(khoa_tieu_de(_cot), _cot)


def _tim_tieu_de_ch(rows: list[list]) -> int | None:
    for i, row in enumerate(rows[:20]):
        keys = {khoa_tieu_de(v) for v in row if chuan_hoa_chuoi(v)}
        if "ma de" in keys and "cau" in keys:
            return i
    return None


def doc_bang_cau_hoi(path: str, ten_sheet: str | None = None) -> tuple[list[DonVi], list[str]]:
    """Đọc bảng câu hỏi thành danh sách đơn vị. Trả (đơn vị, cảnh báo)."""
    with mo_workbook(path) as wb:
        if ten_sheet and ten_sheet in wb.sheetnames:
            ws = wb[ten_sheet]
        elif SHEET_BANG_CAU_HOI in wb.sheetnames:
            ws = wb[SHEET_BANG_CAU_HOI]
        else:
            ws = wb.worksheets[0]
        rows = doc_rows(ws)
    h = _tim_tieu_de_ch(rows)
    if h is None:
        raise TeacherLoopError(
            f"File '{path}' không có dòng tiêu đề bảng câu hỏi.",
            "Dòng tiêu đề cần có cột Mã đề và cột Câu. Xem mẫu mau/bang-cau-hoi.xlsx.",
        )
    cot: dict[str, int] = {}
    for j, v in enumerate(rows[h]):
        key = khoa_tieu_de(v)
        if key in _TEN_COT:
            cot[_TEN_COT[key]] = j
    if "ma_de" not in cot or "cau" not in cot:
        raise TeacherLoopError(
            f"File '{path}' thiếu cột Mã đề hoặc Câu.",
            "Dòng tiêu đề cần có cột Mã đề và cột Câu. Xem mẫu mau/bang-cau-hoi.xlsx.",
        )
    don_vis: list[DonVi] = []
    canh_bao: list[str] = []
    da_co: set[tuple[str, str, str]] = set()
    for r in rows[h + 1 :]:
        ma_de = chuoi_gia_tri(o_gia_tri(r, cot.get("ma_de")))
        cau = chuan_hoa_cau(o_gia_tri(r, cot.get("cau")))
        if not ma_de or not cau:
            continue
        phan = chuan_hoa_phan(o_gia_tri(r, cot.get("phan"))) or ("II" if cau[-1] in "abcd" else "I")
        khoa = (ma_de, phan, cau)
        if khoa in da_co:
            canh_bao.append(f"Bảng câu hỏi có dòng trùng {ma_de} phần {phan} câu {cau}; giữ dòng đầu.")
            continue
        da_co.add(khoa)
        don_vis.append(
            DonVi(
                ma_de=ma_de,
                phan=phan,
                cau=cau,
                dap_an=chuoi_gia_tri(o_gia_tri(r, cot.get("dap_an"))),
                noi_dung=chuoi_gia_tri(o_gia_tri(r, cot.get("noi_dung"))),
                chu_de=chuoi_gia_tri(o_gia_tri(r, cot.get("chu_de"))),
                muc_do=chuan_hoa_muc_do(o_gia_tri(r, cot.get("muc_do"))),
                yeu_cau_can_dat=chuoi_gia_tri(o_gia_tri(r, cot.get("yeu_cau_can_dat"))),
                loai_khoi_chan_doan=chuoi_gia_tri(o_gia_tri(r, cot.get("loai_khoi_chan_doan"))),
                ghi_chu=chuoi_gia_tri(o_gia_tri(r, cot.get("ghi_chu"))),
            )
        )
    if not don_vis:
        raise TeacherLoopError(
            f"File '{path}' không có dòng câu hỏi nào.",
            "Mỗi dòng một đơn vị trả lời: mã đề, phần, câu. Xem mẫu mau/bang-cau-hoi.xlsx.",
        )
    return don_vis, canh_bao
