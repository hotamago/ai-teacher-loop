"""Tạo file mẫu Excel: Sổ theo dõi, Bảng câu hỏi, Bảng mã hóa. Đầu ra ổn định, chạy hai lần giống hệt."""

from __future__ import annotations

import datetime as _dt
import os
import zipfile

import openpyxl
from openpyxl.styles import Font, PatternFill

from teacher_loop.schema import (
    BANG_CAU_HOI_FILE,
    BANG_MA_HOA_FILE,
    COT,
    COT_BANG_CAU_HOI,
    COT_MA_HOA,
    DO_RONG_COT,
    SHEET_BANG_CAU_HOI,
    SHEET_MA_HOA,
    SHEET_THONG_TIN,
    SO_THEO_DOI_FILE,
    THONG_TIN_MAC_DINH,
    THU_TU_SHEET,
)

THOI_DIEM_CO_DINH = _dt.datetime(2025, 1, 1, 0, 0, 0)
TAC_GIA = "AI – Teacher Loop"


def _dat_thuoc_tinh(wb, tieu_de: str) -> None:
    """Đặt thuộc tính file cố định để chạy hai lần ra file giống hệt."""
    p = wb.properties
    p.creator = TAC_GIA
    p.lastModifiedBy = TAC_GIA
    p.title = tieu_de
    p.created = THOI_DIEM_CO_DINH
    p.modified = THOI_DIEM_CO_DINH
    p.description = "Sinh bằng teacher-loop dong-goi. Không sửa tay."


def _dinh_dang_sheet(ws, ten: str) -> None:
    """Dòng 1 cố định, in đậm, tô nhạt, đóng băng, độ rộng cột hợp lý."""
    do_rong = DO_RONG_COT.get(ten, {})
    for j, cot in enumerate(COT.get(ten, ()), start=1):
        ws.cell(row=1, column=j).font = Font(bold=True)
        ws.cell(row=1, column=j).fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = do_rong.get(cot, 16)
    ws.freeze_panes = "A2"


_NGAY_CO_DINH = b"2025-01-01T00:00:00Z"


def _on_dinh_core_xml(data: bytes) -> bytes:
    """Đặt thời gian sửa trong docProps/core.xml về mốc cố định (openpyxl tự ghi giờ hiện tại)."""
    import re

    data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)", rb"\g<1>" + _NGAY_CO_DINH + rb"\g<2>", data)
    return re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)", rb"\g<1>" + _NGAY_CO_DINH + rb"\g<2>", data)


def on_dinh_zip(path: str, nen: bool = True) -> None:
    """Ghi lại file zip với thời gian cố định để hai lần chạy ra byte giống hệt.

    nen=False lưu không nén: byte nén deflate phụ thuộc bản zlib của từng bản Python, nên file
    cần giống hệt trên mọi hệ điều hành (mẫu trong mau/) phải lưu không nén.

    Thuộc tính zip cũng cố định: create_system = 3 (mặc định của zipfile là 0 trên Windows, 3
    trên Unix) và external_attr = tệp thường rw-r--r--. openpyxl ghi các sheet từ file tạm nên
    external_attr gốc mang quyền file tạm của hệ điều hành, khác nhau giữa Windows và Linux.
    """
    tam = path + ".tam"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tam, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = _on_dinh_core_xml(data)
            info = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED if nen else zipfile.ZIP_STORED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            zout.writestr(info, data)
    os.replace(tam, path)


def _luu(wb, path: str) -> None:
    """Lưu file mẫu không nén để giống hệt từng byte trên mọi hệ điều hành."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)
    on_dinh_zip(path, nen=False)


def tao_so_theo_doi(path: str, cau_hinh: dict[str, str] | None = None) -> None:
    """Tạo Sổ theo dõi mới: đủ sheet, dòng 1 là tên cột, ThongTin điền mặc định."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for ten in THU_TU_SHEET:
        ws = wb.create_sheet(ten)
        ws.append(list(COT[ten]))
        _dinh_dang_sheet(ws, ten)
    thong_tin = dict(THONG_TIN_MAC_DINH)
    for khoa, gia_tri in (cau_hinh or {}).items():
        if khoa in thong_tin:
            thong_tin[khoa] = "" if gia_tri is None else str(gia_tri)
    ws = wb[SHEET_THONG_TIN]
    for khoa, gia_tri in thong_tin.items():
        ws.append([khoa, gia_tri])
    _dat_thuoc_tinh(wb, SO_THEO_DOI_FILE)
    _luu(wb, path)


def tao_bang_cau_hoi(path: str) -> None:
    """Tạo bảng câu hỏi trống: sheet BangCauHoi, dòng 1 là tên cột giáo viên thấy."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = SHEET_BANG_CAU_HOI
    ws.append(list(COT_BANG_CAU_HOI))
    do_rong = DO_RONG_COT.get(SHEET_BANG_CAU_HOI, {})
    for j, nhan in enumerate(COT_BANG_CAU_HOI, start=1):
        ws.cell(row=1, column=j).font = Font(bold=True)
        ws.cell(row=1, column=j).fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = do_rong.get(nhan, 20)
    ws.freeze_panes = "A2"
    _dat_thuoc_tinh(wb, BANG_CAU_HOI_FILE)
    _luu(wb, path)


def tao_bang_ma_hoa(path: str) -> None:
    """Tạo Bảng mã hóa trống: sheet MaHoa, dòng 1 là tên cột."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = SHEET_MA_HOA
    ws.append(list(COT_MA_HOA))
    do_rong = DO_RONG_COT.get(SHEET_MA_HOA, {})
    for j, cot in enumerate(COT_MA_HOA, start=1):
        ws.cell(row=1, column=j).font = Font(bold=True)
        ws.cell(row=1, column=j).fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = do_rong.get(cot, 16)
    ws.freeze_panes = "A2"
    _dat_thuoc_tinh(wb, BANG_MA_HOA_FILE)
    _luu(wb, path)
