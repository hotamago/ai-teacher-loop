"""Bảng mã hóa và ẩn danh: cấp mã tăng dần, không dùng lại; gắn tên lại để in.

Chỉ chạy trên máy giáo viên. Hàm ở đây chỉ trả về số đếm, đường dẫn file và cảnh báo,
không bao giờ trả họ tên, ngày sinh hay số báo danh.
"""

from __future__ import annotations

import os

import openpyxl

from teacher_loop.core.models import BanGhiHocSinh
from teacher_loop.core.text import chuan_hoa_chuoi, khoa_tieu_de, la_ma_hs, phan_loai_danh_tinh
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.xlsx import chuoi_gia_tri, doc_rows, mo_workbook, o_gia_tri
from teacher_loop.schema import (
    COT_MA_HOA,
    SHEET_MA_HOA,
    SO_CHU_SO_MA_HS,
    TIEN_TO_MA_HS,
)
from teacher_loop.store.templates import tao_bang_ma_hoa

COT_NHAY_CAM = ("so_bao_danh", "ngay_sinh", "ghi_chu")


def _khoa_cot_ma_hoa(v) -> str | None:
    key = khoa_tieu_de(v)
    for cot in COT_MA_HOA:
        if key == khoa_tieu_de(cot):
            return cot
    return None


def doc_bang_ma_hoa(path: str) -> list[dict]:
    """Đọc Bảng mã hóa. File chưa có thì trả danh sách rỗng."""
    if not os.path.exists(path):
        return []
    with mo_workbook(path) as wb:
        ws = wb[SHEET_MA_HOA] if SHEET_MA_HOA in wb.sheetnames else wb.worksheets[0]
        rows = doc_rows(ws)
    if not rows:
        return []
    ban_do: dict[str, int] = {}
    for j, v in enumerate(rows[0]):
        cot = _khoa_cot_ma_hoa(v)
        if cot:
            ban_do[cot] = j
    ket_qua = []
    for r in rows[1:]:
        dong = {cot: chuoi_gia_tri(o_gia_tri(r, j)) for cot, j in ban_do.items()}
        if dong.get("ma_hs"):
            ket_qua.append(dong)
    return ket_qua


def ghi_bang_ma_hoa(path: str, dong_moi: list[dict]) -> None:
    """Thêm dòng mới vào Bảng mã hóa; file chưa có thì tạo từ mẫu."""
    if not os.path.exists(path):
        tao_bang_ma_hoa(path)
    wb = openpyxl.load_workbook(path)
    ws = wb[SHEET_MA_HOA] if SHEET_MA_HOA in wb.sheetnames else wb.worksheets[0]
    header = [c.value for c in ws[1]]
    ban_do = {}
    for j, v in enumerate(header):
        cot = _khoa_cot_ma_hoa(v)
        if cot:
            ban_do[cot] = j
    for dong in dong_moi:
        r = ws.max_row + 1
        for cot, j in ban_do.items():
            ws.cell(row=r, column=j + 1, value=dong.get(cot) or None)
    wb.save(path)


def so_ma_tiep_theo(rows: list[dict]) -> int:
    """Số thứ tự mã tiếp theo: lớn nhất đã cấp cộng 1, không dùng lại."""
    lon_nhat = 0
    for dong in rows:
        ma = chuan_hoa_chuoi(dong.get("ma_hs")).upper()
        if ma.startswith(TIEN_TO_MA_HS) and ma[len(TIEN_TO_MA_HS) :].isdigit():
            lon_nhat = max(lon_nhat, int(ma[len(TIEN_TO_MA_HS) :]))
    return lon_nhat + 1


def tao_ma(so: int) -> str:
    return f"{TIEN_TO_MA_HS}{so:0{SO_CHU_SO_MA_HS}d}"


def _khoa_ten(ten: str, lop: str) -> tuple[str, str]:
    return (chuan_hoa_chuoi(ten).casefold(), chuan_hoa_chuoi(lop))


def ghep_hoc_sinh(rows: list[dict], ban_ghi_list: list[BanGhiHocSinh]) -> list[dict]:
    """Ghép từng dòng học sinh với mã đã có.

    Trùng số báo danh và lớp thì là một người. Không có số báo danh thì so họ tên
    đã chuẩn hóa cộng lớp. Mơ hồ thì đánh dấu để giáo viên quyết, không đoán.
    """
    theo_sbd: dict[tuple[str, str], list[dict]] = {}
    theo_ten: dict[tuple[str, str], list[dict]] = {}
    for dong in rows:
        sbd = chuan_hoa_chuoi(dong.get("so_bao_danh"))
        lop = chuan_hoa_chuoi(dong.get("lop"))
        if sbd:
            theo_sbd.setdefault((sbd, lop), []).append(dong)
        ten = chuan_hoa_chuoi(dong.get("ho_ten"))
        if ten:
            theo_ten.setdefault(_khoa_ten(ten, lop), []).append(dong)
    ket_qua = []
    for bg in ban_ghi_list:
        sbd = chuan_hoa_chuoi(bg.so_bao_danh)
        lop = chuan_hoa_chuoi(bg.lop)
        ung_vien = theo_sbd.get((sbd, lop), []) if sbd else []
        if not ung_vien and bg.ho_ten:
            ung_vien = theo_ten.get(_khoa_ten(bg.ho_ten, lop), [])
        if len(ung_vien) == 1:
            ket_qua.append({"ma_hs": ung_vien[0]["ma_hs"], "mo_ho": False, "dong": bg.dong})
        elif len(ung_vien) > 1:
            ket_qua.append({"ma_hs": None, "mo_ho": True, "dong": bg.dong})
        else:
            ket_qua.append({"ma_hs": None, "mo_ho": False, "dong": bg.dong})
    return ket_qua


def _kiem_danh_tinh(ban_ghi_list: list[BanGhiHocSinh]) -> str:
    """'ma' nếu file đã ẩn danh tay; 'ten' nếu còn tên thật; lẫn lộn thì báo lỗi."""
    gia_tri = [bg.ho_ten or bg.ma_hs for bg in ban_ghi_list]
    loai = phan_loai_danh_tinh(gia_tri)
    if loai == "hon-hop":
        dong_ma = [str(bg.dong) for bg in ban_ghi_list if la_ma_hs(bg.ho_ten or bg.ma_hs)]
        dong_ten = [str(bg.dong) for bg in ban_ghi_list if not la_ma_hs(bg.ho_ten or bg.ma_hs)]
        raise TeacherLoopError(
            "File lẫn lộn giữa mã học sinh và họ tên: dòng "
            + ", ".join(dong_ma[:5])
            + " là mã, dòng "
            + ", ".join(dong_ten[:5])
            + " là tên.",
            "Ẩn danh toàn bộ file trước: thay mọi họ tên bằng mã HSxxxx, hoặc để nguyên họ tên rồi chạy an_danh.",
        )
    return loai


def _ban_do_ma(ban_ghi_list: list[BanGhiHocSinh], ghep: list[dict]) -> dict[str, dict]:
    """Các bảng tra mã theo khóa khác nhau; khóa không duy nhất thì bỏ để không gán sai."""
    dem: dict[str, dict[tuple, set[str]]] = {"sbd_ten_lop": {}, "sbd_ten": {}, "ten_lop": {}, "ten": {}}
    for bg, g in zip(ban_ghi_list, ghep):
        if not g["ma_hs"]:
            continue
        sbd = chuan_hoa_chuoi(bg.so_bao_danh)
        ten = chuan_hoa_chuoi(bg.ho_ten).casefold()
        lop = chuan_hoa_chuoi(bg.lop)
        khoa = {
            "sbd_ten_lop": (sbd, ten, lop),
            "sbd_ten": (sbd, ten) if sbd else None,
            "ten_lop": (ten, lop) if ten else None,
            "ten": (ten,) if ten else None,
        }
        for k, key in khoa.items():
            if key is not None:
                dem[k].setdefault(key, set()).add(g["ma_hs"])
    return {k: {key: next(iter(v)) for key, v in d.items() if len(v) == 1} for k, d in dem.items()}


def _tra_ma(ban_do: dict[str, dict], ten: str, sbd: str, lop: str) -> str | None:
    ten_n = chuan_hoa_chuoi(ten).casefold()
    sbd_n = chuan_hoa_chuoi(sbd)
    lop_n = chuan_hoa_chuoi(lop)
    for k, key in (
        ("sbd_ten_lop", (sbd_n, ten_n, lop_n)),
        ("sbd_ten", (sbd_n, ten_n)),
        ("ten_lop", (ten_n, lop_n)),
        ("ten", (ten_n,)),
    ):
        if key in ban_do[k]:
            return ban_do[k][key]
    return None


def _tim_dong_tieu_de(rows: list[list]) -> int | None:
    """Dòng tiêu đề của sheet kết quả: có cột họ tên hoặc mã HS và cột lớp."""
    for i, row in enumerate(rows[:20]):
        keys = {khoa_tieu_de(v) for v in row if chuan_hoa_chuoi(v)}
        if ("ho ten" in keys or "ma hs" in keys) and "lop" in keys:
            return i
    return None


def _kiem_con_ten(ws, cot_ten: int, tu_dong: int) -> list[str]:
    """Dòng còn giá trị không phải mã học sinh ở cột họ tên, từ dòng dữ liệu."""
    con = []
    for row in ws.iter_rows(min_row=tu_dong, values_only=False):
        o = row[cot_ten] if cot_ten < len(row) else None
        if o is None:
            continue
        v = chuoi_gia_tri(o.value)
        if v and not la_ma_hs(v):
            con.append(str(o.row))
    return con


def _thay_trong_sheet(ws, ban_do: dict, dem: dict, cot_truoc: dict | None = None) -> dict | None:
    """Thay họ tên bằng mã, xóa số báo danh, ngày sinh và ghi chú trong một sheet.

    Sheet không có dòng tiêu đề (như ketquathi_DS) thì dùng bố cục cột của sheet trước.
    """
    rows = doc_rows(ws)
    if not rows:
        return cot_truoc
    h = _tim_dong_tieu_de(rows)
    if h is None:
        if cot_truoc is None:
            return None
        cot = cot_truoc
        h = 0
    else:
        cot = {}
        for j, v in enumerate(rows[h]):
            key = khoa_tieu_de(v)
            if key in ("ho ten", "ma hs"):
                cot.setdefault("ho_ten", j)
            elif key == "so bao danh":
                cot["so_bao_danh"] = j
            elif key == "ngay sinh":
                cot["ngay_sinh"] = j
            elif key == "ghi chu":
                cot["ghi_chu"] = j
            elif key == "lop":
                cot["lop"] = j
        if "ho_ten" not in cot:
            return cot_truoc
    for idx in range(h + 1, len(rows)):
        r = idx + 1
        ten = chuoi_gia_tri(o_gia_tri(rows[idx], cot["ho_ten"]))
        sbd = chuoi_gia_tri(o_gia_tri(rows[idx], cot.get("so_bao_danh")))
        lop = chuoi_gia_tri(o_gia_tri(rows[idx], cot.get("lop")))
        ma = _tra_ma(ban_do, ten, sbd, lop)
        if ma is None:
            continue
        ws.cell(row=r, column=cot["ho_ten"] + 1, value=ma)
        dem["thay_ten"] += 1
        for cot_xoa in COT_NHAY_CAM:
            if cot_xoa in cot:
                o = ws.cell(row=r, column=cot[cot_xoa] + 1)
                if o.value not in (None, ""):
                    o.value = None
                    dem["xoa_nhay_cam"] += 1
    cot["_tu_dong"] = h + 2
    return cot


def an_danh_file(
    file_vao: str,
    file_ra: str,
    file_bang_ma_hoa: str,
    ban_ghi_list: list[BanGhiHocSinh],
    ten_sheet: str | None = None,
) -> dict:
    """Ẩn danh một file kết quả: cấp mã, cập nhật Bảng mã hóa, ghi bản đã ẩn danh."""
    loai = _kiem_danh_tinh(ban_ghi_list)
    if loai == "ma":
        raise TeacherLoopError(
            "File này đã ẩn danh rồi: cột họ tên toàn mã HSxxxx.",
            "Dùng thẳng file này cho nhap_bai, không cần chạy an_danh.",
        )
    rows = doc_bang_ma_hoa(file_bang_ma_hoa)
    ghep = ghep_hoc_sinh(rows, ban_ghi_list)
    mo_ho = [g["dong"] for g in ghep if g["mo_ho"]]
    if mo_ho:
        raise TeacherLoopError(
            "Có dòng mơ hồ, không biết ghép với mã nào: dòng " + ", ".join(str(d) for d in mo_ho[:20]) + ".",
            "Thêm số báo danh cho các dòng đó trong file kết quả hoặc trong Bảng mã hóa, rồi chạy lại. "
            "Không đoán để tránh gán sai người.",
        )
    so_tiep = so_ma_tiep_theo(rows)
    dong_moi = []
    for bg, g in zip(ban_ghi_list, ghep):
        if g["ma_hs"]:
            continue
        g["ma_hs"] = tao_ma(so_tiep)
        so_tiep += 1
        dong_moi.append(
            {
                "ma_hs": g["ma_hs"],
                "ho_ten": bg.ho_ten,
                "lop": bg.lop,
                "so_bao_danh": bg.so_bao_danh,
                "ngay_sinh": bg.ngay_sinh,
                "ghi_chu": "",
            }
        )
    if dong_moi:
        ghi_bang_ma_hoa(file_bang_ma_hoa, dong_moi)

    ban_do = _ban_do_ma(ban_ghi_list, ghep)

    wb = openpyxl.load_workbook(file_vao)
    dem = {"thay_ten": 0, "xoa_nhay_cam": 0}
    if ten_sheet and ten_sheet in wb.sheetnames:
        sheets = [wb[ten_sheet]]
    else:
        sheets = wb.worksheets
    cot_truoc = None
    con_ten: list[str] = []
    for ws in sheets:
        cot_truoc = _thay_trong_sheet(ws, ban_do, dem, cot_truoc)
        if cot_truoc and "ho_ten" in cot_truoc:
            con_ten.extend(_kiem_con_ten(ws, cot_truoc["ho_ten"], cot_truoc.get("_tu_dong", 2)))
    if con_ten:
        raise TeacherLoopError(
            "Còn họ tên chưa thay được ở dòng " + ", ".join(con_ten[:20]) + ".",
            "Các dòng này không khớp duy nhất với Bảng mã hóa. Thêm số báo danh cho chúng rồi chạy lại.",
        )
    os.makedirs(os.path.dirname(os.path.abspath(file_ra)), exist_ok=True)
    wb.save(file_ra)
    return {
        "so_hoc_sinh": len(ban_ghi_list),
        "so_ma_moi": len(dong_moi),
        "so_khop": len(ban_ghi_list) - len(dong_moi),
        "file_an_danh": file_ra,
        "bang_ma_hoa": file_bang_ma_hoa,
        "canh_bao": [
            "Kiểm tra tiêu đề và tên sheet: không để họ tên ở đó.",
            "Bản đã ẩn danh chỉ có mã; Bảng mã hóa giữ trên máy giáo viên, không đưa cho AI trò chuyện trừ khi giáo viên gửi kèm để giữ mã cũ hoặc in bảng có tên.",
        ],
    }


def _thay_trong_doan(paragraph, ban_do: dict[str, str]) -> int:
    so = 0
    for run in paragraph.runs:
        for ma, ten in ban_do.items():
            if ma in run.text:
                so += run.text.count(ma)
                run.text = run.text.replace(ma, ten)
    con = [ma for ma in ban_do if ma in paragraph.text]
    if con and paragraph.runs:
        text = paragraph.text
        for ma in con:
            so += text.count(ma)
            text = text.replace(ma, ban_do[ma])
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    return so


def _thay_trong_bang(table, ban_do: dict[str, str]) -> int:
    so = 0
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                so += _thay_trong_doan(p, ban_do)
            for t in cell.tables:
                so += _thay_trong_bang(t, ban_do)
    return so


def gan_ten_file(file_vao: str, file_ra: str, file_bang_ma_hoa: str) -> dict:
    """Thay mã bằng họ tên trong một báo cáo Word hoặc Excel, ghi ra bản để in."""
    rows = doc_bang_ma_hoa(file_bang_ma_hoa)
    if not rows:
        raise TeacherLoopError(
            f"Không thấy Bảng mã hóa '{file_bang_ma_hoa}' hoặc bảng đang trống.",
            "Chạy an_danh trước để tạo Bảng mã hóa, hoặc trỏ đúng file Bảng mã hóa.",
        )
    ban_do = {chuan_hoa_chuoi(d["ma_hs"]).upper(): d.get("ho_ten", "") for d in rows if d.get("ma_hs")}
    duoi = os.path.splitext(file_vao)[1].lower()
    if duoi == ".docx":
        import docx

        d = docx.Document(file_vao)
        so = 0
        for p in d.paragraphs:
            so += _thay_trong_doan(p, ban_do)
        for t in d.tables:
            so += _thay_trong_bang(t, ban_do)
        for section in d.sections:
            for p in section.header.paragraphs:
                so += _thay_trong_doan(p, ban_do)
            for p in section.footer.paragraphs:
                so += _thay_trong_doan(p, ban_do)
        os.makedirs(os.path.dirname(os.path.abspath(file_ra)), exist_ok=True)
        d.save(file_ra)
    elif duoi in (".xlsx", ".xlsm"):
        wb = openpyxl.load_workbook(file_vao)
        so = 0
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str):
                        for ma, ten in ban_do.items():
                            if ma in cell.value:
                                so += cell.value.count(ma)
                                cell.value = cell.value.replace(ma, ten)
        os.makedirs(os.path.dirname(os.path.abspath(file_ra)), exist_ok=True)
        wb.save(file_ra)
    else:
        raise TeacherLoopError(
            f"Không gắn tên được cho file '{file_vao}': chỉ hỗ trợ .docx và .xlsx.",
            "Xuất báo cáo bằng xuat_bao_cao (Word hoặc Excel) rồi chạy gan_ten trên file đó.",
        )
    return {
        "so_lan_thay": so,
        "file_gan_ten": file_ra,
        "canh_bao": ["Bản có tên chỉ để in trên máy giáo viên; không đưa lại cho AI."],
    }
