"""Đọc ghi file Excel: mở workbook, đọc sheet thành danh sách dòng."""

from __future__ import annotations

import os
from contextlib import contextmanager

import openpyxl

from teacher_loop.errors import TeacherLoopError


@contextmanager
def mo_workbook(path: str):
    """Mở workbook chỉ đọc. Dùng trong `with`; tự đóng."""
    if not os.path.exists(path):
        raise TeacherLoopError(
            f"Không thấy file '{path}'.",
            "Kiểm tra lại đường dẫn. Đường dẫn tương đối tính từ thư mục dữ liệu.",
        )
    try:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:  # noqa: BLE001 - mọi lỗi mở file đều thành lỗi người dùng
        raise TeacherLoopError(
            f"Không mở được file Excel '{path}': {exc}",
            "Kiểm tra file có đúng định dạng .xlsx và không đang mở trong Excel.",
        )
    try:
        yield wb
    finally:
        wb.close()


def doc_rows(ws) -> list[list]:
    """Đọc toàn bộ sheet thành danh sách dòng (mỗi dòng là list giá trị)."""
    return [list(r) for r in ws.iter_rows(values_only=True)]


def chon_sheet(wb, ten: str | None = None):
    """Chọn sheet theo tên (khớp chính xác), không có thì sheet đầu tiên."""
    if ten:
        if ten in wb.sheetnames:
            return wb[ten]
        raise TeacherLoopError(
            f"File không có sheet tên '{ten}'. Các sheet đang có: {', '.join(wb.sheetnames)}.",
            "Ghi đúng tên sheet hoặc bỏ tham số sheet để đọc sheet đầu tiên.",
        )
    return wb.worksheets[0]


def o_gia_tri(row: list, j: int | None):
    """Giá trị ô thứ j của dòng, None nếu ngoài phạm vi."""
    if j is None or j < 0 or j >= len(row):
        return None
    return row[j]


def chuoi_gia_tri(v) -> str:
    """Đưa giá trị ô về chuỗi gọn: 1.0 → '1', 0.5 → '0.5', None → ''."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v.is_integer():
            return str(int(v))
        return repr(v)
    return str(v).strip()


def so_gia_tri(v) -> float | None:
    """Đọc ô thành số; trống hoặc không phải số thì None."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    t = str(v).strip().replace(",", ".")
    if not t:
        return None
    try:
        return float(t)
    except ValueError:
        return None
