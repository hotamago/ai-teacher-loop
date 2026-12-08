"""Đọc file kết quả: chọn lớp đọc theo định dạng. Thêm định dạng mới chỉ thêm một lớp đọc."""

from __future__ import annotations

from teacher_loop.core.models import DonVi, DuLieuDoc
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.generic import doc_bang_tong_quat, la_bang_tong_quat
from teacher_loop.io.olm import doc_olm, la_olm
from teacher_loop.io.xlsx import doc_rows, mo_workbook


def doc_file_ket_qua(
    path: str,
    ten_sheet: str | None = None,
    don_vis_tham_khao: list[DonVi] | None = None,
    kieu_gia_tri: str = "tu_dong",
) -> DuLieuDoc:
    """Đọc file kết quả, tự nhận định dạng OLM hoặc bảng tổng quát."""
    with mo_workbook(path) as wb:
        ws = wb[ten_sheet] if ten_sheet and ten_sheet in wb.sheetnames else wb.worksheets[0]
        rows = doc_rows(ws)
    if la_olm(rows):
        return doc_olm(path, ten_sheet=ten_sheet)
    if la_bang_tong_quat(rows):
        return doc_bang_tong_quat(
            path, ten_sheet=ten_sheet, don_vis_tham_khao=don_vis_tham_khao, kieu_gia_tri=kieu_gia_tri
        )
    raise TeacherLoopError(
        f"Không nhận ra định dạng file kết quả '{path}'.",
        "Dùng file xuất OLM (sheet KếtQuảThi) hoặc bảng tổng quát: dòng tiêu đề có cột định danh "
        "(Họ tên, Mã HS hoặc Số báo danh), cột Lớp, rồi mỗi câu một cột ghi đúng/sai hoặc điểm.",
    )
