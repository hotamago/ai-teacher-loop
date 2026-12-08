"""Đọc ghi Sổ theo dõi bằng openpyxl: không xóa dòng cũ, ghi đè đúng dòng, ghi NhatKy mỗi lần ghi."""

from __future__ import annotations

import datetime as _dt
import os

import openpyxl

from teacher_loop.errors import TeacherLoopError
from teacher_loop.schema import (
    COT,
    KHOA_SHEET,
    SHEET_NHAT_KY,
    SHEET_THONG_TIN,
    SO_THEO_DOI_FILE,
    THU_TU_SHEET,
)


def _chuan_gia_tri(v):
    """Giá trị ô khi đọc: ngày thành YYYY-MM-DD, còn lại giữ nguyên."""
    if isinstance(v, (_dt.datetime, _dt.date)):
        return v.strftime("%Y-%m-%d")
    return v


def _chuan_de_ghi(v):
    """Giá trị khi ghi: None để trống, bool thành 0/1, ngày thành chuỗi."""
    if v is None:
        return None
    if isinstance(v, bool):
        return 1 if v else 0
    if isinstance(v, (_dt.datetime, _dt.date)):
        return v.strftime("%Y-%m-%d")
    return v


def _chuoi_o(v) -> str:
    return "" if v is None else str(v).strip()


class SoTheoDoi:
    """Sổ theo dõi: mở file, đọc sheet thành dict, ghi theo khóa, ghi NhatKy."""

    def __init__(self, path: str) -> None:
        self.path = path
        if not os.path.exists(path):
            raise TeacherLoopError(
                f"Không thấy Sổ theo dõi '{path}'.",
                "Tạo sổ bằng lệnh khoi-tao hoặc so-tao, hoặc trỏ đúng thư mục dữ liệu.",
            )
        try:
            self.wb = openpyxl.load_workbook(path)
        except Exception as exc:  # noqa: BLE001
            raise TeacherLoopError(
                f"Không mở được Sổ theo dõi '{path}': {exc}",
                "Kiểm tra file có đúng định dạng .xlsx và không đang mở trong Excel.",
            )
        self._chi_muc: dict[str, dict[tuple, int]] = {}
        self._them_sheet_thieu()

    def _them_sheet_thieu(self) -> None:
        for ten in THU_TU_SHEET:
            if ten not in self.wb.sheetnames:
                ws = self.wb.create_sheet(ten)
                ws.append(list(COT[ten]))

    def _ws(self, ten: str):
        if ten not in self.wb.sheetnames:
            raise TeacherLoopError(
                f"Sổ theo dõi không có sheet '{ten}'.",
                f"Các sheet đang có: {', '.join(self.wb.sheetnames)}. Tạo lại sổ từ mẫu nếu thiếu.",
            )
        return self.wb[ten]

    def _ban_do_cot(self, ten: str) -> dict[str, int]:
        ws = self._ws(ten)
        header = [c.value for c in ws[1]]
        ban_do = {}
        for j, v in enumerate(header):
            if v is not None and str(v).strip():
                ban_do[str(v).strip()] = j
        for cot in COT[ten]:
            if cot not in ban_do:
                raise TeacherLoopError(
                    f"Sheet '{ten}' thiếu cột '{cot}'.",
                    "Dòng 1 của sheet phải là tên cột đúng như mẫu. Tạo lại sổ từ mẫu nếu thiếu.",
                )
        return ban_do

    def doc_sheet(self, ten: str) -> list[dict]:
        """Đọc một sheet thành danh sách dict theo tên cột."""
        ws = self._ws(ten)
        ban_do = self._ban_do_cot(ten)
        ket_qua = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if all(v is None or str(v).strip() == "" for v in row):
                continue
            dong = {}
            for cot, j in ban_do.items():
                dong[cot] = _chuan_gia_tri(row[j]) if j < len(row) else None
            ket_qua.append(dong)
        return ket_qua

    def doc_tat_ca(self) -> dict[str, list[dict]]:
        return {ten: self.doc_sheet(ten) for ten in THU_TU_SHEET}

    def doc_thong_tin(self) -> dict[str, str]:
        """Đọc sheet ThongTin thành dict khóa → giá trị (chuỗi)."""
        ket_qua = {}
        for dong in self.doc_sheet(SHEET_THONG_TIN):
            khoa = dong.get("khoa")
            if khoa is None or str(khoa).strip() == "":
                continue
            gia_tri = dong.get("gia_tri")
            ket_qua[str(khoa).strip()] = "" if gia_tri is None else str(gia_tri)
        return ket_qua

    def _tim_dong(self, ten: str, khoa: tuple) -> int | None:
        cot_khoa = KHOA_SHEET[ten]
        ban_do = self._ban_do_cot(ten)
        ws = self._ws(ten)
        chi_muc = self._chi_muc.get(ten)
        if chi_muc is None:
            chi_muc = {}
            for r in range(2, ws.max_row + 1):
                gia_tri = tuple(
                    _chuoi_o(ws.cell(row=r, column=ban_do[c] + 1).value) for c in cot_khoa
                )
                if any(gia_tri):
                    chi_muc[gia_tri] = r
            self._chi_muc[ten] = chi_muc
        return chi_muc.get(tuple(_chuoi_o(k) for k in khoa))

    def ghi_dong(self, ten: str, dong: dict) -> None:
        """Ghi một dòng: có khóa thì ghi đè đúng dòng, không có thì thêm dòng mới."""
        ws = self._ws(ten)
        ban_do = self._ban_do_cot(ten)
        r = None
        if ten in KHOA_SHEET:
            khoa = tuple(dong.get(c, "") for c in KHOA_SHEET[ten])
            if all(_chuoi_o(k) for k in khoa):
                r = self._tim_dong(ten, khoa)
        if r is None:
            r = ws.max_row + 1
            if ten in KHOA_SHEET:
                khoa = tuple(dong.get(c, "") for c in KHOA_SHEET[ten])
                if all(_chuoi_o(k) for k in khoa):
                    self._chi_muc.setdefault(ten, {})[tuple(_chuoi_o(k) for k in khoa)] = r
        for cot, j in ban_do.items():
            if cot in dong:
                ws.cell(row=r, column=j + 1, value=_chuan_de_ghi(dong[cot]))

    def ghi_hang_loat(self, ten: str, dong_list: list[dict]) -> int:
        """Thêm nhiều dòng mới liền nhau, nhanh. Không ghi đè."""
        if not dong_list:
            return 0
        ws = self._ws(ten)
        ban_do = self._ban_do_cot(ten)
        thu_tu_chuan = list(COT[ten])
        dung_append = all(ban_do.get(cot) == j for j, cot in enumerate(thu_tu_chuan))
        r = ws.max_row + 1
        for dong in dong_list:
            if dung_append:
                ws.append([_chuan_de_ghi(dong.get(cot)) for cot in thu_tu_chuan])
            else:
                for cot, j in ban_do.items():
                    if cot in dong:
                        ws.cell(row=r, column=j + 1, value=_chuan_de_ghi(dong[cot]))
                r += 1
        return len(dong_list)

    def ghi_nhieu(self, ten: str, dong_list: list[dict]) -> int:
        for dong in dong_list:
            self.ghi_dong(ten, dong)
        return len(dong_list)

    def cap_nhat_dong(self, ten: str, dieu_kien, dong: dict) -> int:
        """Cập nhật dòng cuối cùng thỏa điều kiện. Trả 1 nếu sửa được, 0 nếu không thấy."""
        ws = self._ws(ten)
        ban_do = self._ban_do_cot(ten)
        for r in range(ws.max_row, 1, -1):
            hien_tai = {cot: ws.cell(row=r, column=j + 1).value for cot, j in ban_do.items()}
            if dieu_kien(hien_tai):
                for cot, j in ban_do.items():
                    if cot in dong:
                        ws.cell(row=r, column=j + 1, value=_chuan_de_ghi(dong[cot]))
                return 1
        return 0

    def xoa_theo(self, ten: str, dieu_kien) -> int:
        """Xóa các dòng thỏa điều kiện. Chỉ dùng khi nhập lại cùng một bài.

        Xóa theo khối liền nhau từ dưới lên để không phải dịch dòng nhiều lần.
        """
        ws = self._ws(ten)
        ban_do = self._ban_do_cot(ten)
        so_xoa = 0
        khoi: list[tuple[int, int]] = []
        for r in range(ws.max_row, 1, -1):
            dong = {cot: ws.cell(row=r, column=j + 1).value for cot, j in ban_do.items()}
            if dieu_kien(dong):
                if khoi and khoi[-1][0] == r + 1:
                    khoi[-1] = (r, khoi[-1][1])
                else:
                    khoi.append((r, r))
        for dau, cuoi in khoi:
            ws.delete_rows(dau, cuoi - dau + 1)
            so_xoa += cuoi - dau + 1
        self._chi_muc.pop(ten, None)
        return so_xoa

    def ghi_nhat_ky(self, viec: str, chi_tiet: str, nguoi_quyet_dinh: str = "", thoi_diem: str | None = None) -> None:
        self.ghi_dong(
            SHEET_NHAT_KY,
            {
                "thoi_diem": thoi_diem or _dt.datetime.now().strftime("%Y-%m-%d"),
                "viec": viec,
                "chi_tiet": chi_tiet,
                "nguoi_quyet_dinh": nguoi_quyet_dinh,
            },
        )

    def luu(self) -> None:
        self.wb.save(self.path)


def mo_so(thu_muc_du_lieu: str, ten_file: str = SO_THEO_DOI_FILE) -> SoTheoDoi:
    """Mở Sổ theo dõi trong thư mục dữ liệu."""
    return SoTheoDoi(os.path.join(thu_muc_du_lieu, ten_file))
