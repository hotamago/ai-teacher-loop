"""Tạo bài kiểm tra sau can thiệp (dữ liệu giả lập) từ file kết quả khảo sát.

Chép file kết quả, đổi một số ô S thành D cho học sinh lớp thực nghiệm, đổi ít ô cho lớp
đối chứng, rồi tính lại cột Điểm theo luật chấm mặc định (Toán THPT 2025). Đây là dữ liệu
giả lập để chạy ví dụ; không phải kết quả thật của học sinh nào.

Cách dùng:
    python vi-du/tao-bai-sau.py <file-vao> <file-ra> [--lop-thuc-nghiem 12B3] [--lop-doi-chung 12B4]

File vào là file xuất OLM (hai sheet KếtQuảThi và ketquathi_DS), đã ẩn danh hoặc còn tên.
Tìm cột theo tiêu đề, không theo vị trí.
"""

from __future__ import annotations

import argparse
import sys

import openpyxl

BANG_DIEM_PHAN_II = [0, 0.1, 0.25, 0.5, 1.0]
DIEM_PHAN_I = 0.25
DIEM_PHAN_III = 0.5

# Số câu đổi S thành D cho từng em, lặp theo thứ tự: (phần I, phần III).
# Lớp thực nghiệm: có em tiến bộ nhiều, có em chưa đổi. Lớp đối chứng: đổi ít hơn.
DOI_THUC_NGHIEM = [(1, 0), (2, 0), (0, 0), (3, 1), (1, 1), (2, 0), (4, 1), (0, 0), (2, 1), (3, 0), (1, 0), (5, 1)]
DOI_DOI_CHUNG = [(0, 0), (1, 0), (0, 0), (2, 0)]


def _chuan(s) -> str:
    return " ".join(str(s or "").strip().casefold().split())


def _tim_dong_tieu_de(ws) -> int:
    for r in range(1, min(ws.max_row, 20) + 1):
        khoa = {_chuan(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)}
        if ("họ tên" in khoa or "mã hs" in khoa) and "lớp" in khoa:
            return r
    raise SystemExit("Không thấy dòng tiêu đề có Họ tên/Mã HS và Lớp.")


def _cot_theo_tieu_de(ws, dong: int) -> dict[str, int]:
    cot = {}
    for c in range(1, ws.max_column + 1):
        k = _chuan(ws.cell(dong, c).value)
        if k in ("lớp", "điểm", "đúng", "sai", "mã đề thi", "mã đề"):
            cot.setdefault(k, c)
    return cot


def _la_phan(v) -> str | None:
    t = _chuan(v)
    if not t:
        return None
    if t.startswith(("phần", "phan")):
        t = t.replace("phần", "").replace("phan", "").strip()
    t = t.replace("ⅰ", "i").replace("ⅱ", "ii").replace("ⅲ", "iii")
    return {"i": "I", "ii": "II", "iii": "III"}.get(t)


def _cot_cau(ws, dong: int) -> dict[str, list[tuple[int, str]]]:
    """Trả {phần: [(cột, nhãn câu)]} theo tiêu đề nhóm Phần và dòng nhãn câu."""
    nhom: dict[str, list[tuple[int, str]]] = {"I": [], "II": [], "III": []}
    phan = None
    for c in range(1, ws.max_column + 1):
        p = _la_phan(ws.cell(dong, c).value)
        if p:
            phan = p
        if phan is None:
            continue
        nhan = ws.cell(dong + 1, c).value
        if nhan is None:
            continue
        nhom[phan].append((c, str(nhan).strip().casefold()))
    return nhom


def _diem(ws_ds, r: int, cot_cau: dict[str, list[tuple[int, str]]]) -> float:
    diem = 0.0
    for c, _ in cot_cau["I"]:
        if ws_ds.cell(r, c).value == "D":
            diem += DIEM_PHAN_I
    for c, _ in cot_cau["III"]:
        if ws_ds.cell(r, c).value == "D":
            diem += DIEM_PHAN_III
    cau_ii = sorted({nhan.rstrip("abcd") for _, nhan in cot_cau["II"]})
    for cau in cau_ii:
        so_y = sum(1 for c, nhan in cot_cau["II"] if nhan.rstrip("abcd") == cau and ws_ds.cell(r, c).value == "D")
        diem += BANG_DIEM_PHAN_II[so_y]
    return round(diem, 2)


def _doi_o(ws_ds, r: int, cot: list[tuple[int, str]], so_o: int) -> int:
    doi = 0
    for c, _ in cot:
        if doi >= so_o:
            break
        if ws_ds.cell(r, c).value == "S":
            ws_ds.cell(r, c).value = "D"
            doi += 1
    return doi


def tao_bai_sau(file_vao: str, file_ra: str, lop_thuc_nghiem: str, lop_doi_chung: str) -> dict:
    wb = openpyxl.load_workbook(file_vao)
    ws1 = wb["KếtQuảThi"] if "KếtQuảThi" in wb.sheetnames else wb.worksheets[0]
    ws2 = wb["ketquathi_DS"] if "ketquathi_DS" in wb.sheetnames else wb.worksheets[1]
    dong = _tim_dong_tieu_de(ws1)
    cot = _cot_theo_tieu_de(ws1, dong)
    if "lớp" not in cot or "điểm" not in cot:
        raise SystemExit("Thiếu cột Lớp hoặc Điểm trong file kết quả.")
    cot_cau = _cot_cau(ws1, dong)
    if not cot_cau["I"] or not cot_cau["III"]:
        raise SystemExit("Không thấy cột câu phần I hoặc phần III.")

    dem = {lop_thuc_nghiem: 0, lop_doi_chung: 0}
    for r in range(dong + 2, ws1.max_row + 1):
        lop = str(ws1.cell(r, cot["lớp"]).value or "").strip()
        if lop not in dem:
            continue
        if lop == lop_thuc_nghiem:
            so_i, so_iii = DOI_THUC_NGHIEM[dem[lop] % len(DOI_THUC_NGHIEM)]
        else:
            so_i, so_iii = DOI_DOI_CHUNG[dem[lop] % len(DOI_DOI_CHUNG)]
        _doi_o(ws2, r, cot_cau["I"], so_i)
        _doi_o(ws2, r, cot_cau["III"], so_iii)
        dem[lop] += 1
        ws1.cell(r, cot["điểm"]).value = _diem(ws2, r, cot_cau)
    wb.save(file_ra)
    return dem


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tạo bài kiểm tra sau can thiệp (dữ liệu giả lập).")
    parser.add_argument("file_vao", help="File kết quả khảo sát (OLM), đã ẩn danh hoặc còn tên.")
    parser.add_argument("file_ra", help="File bài sau cần ghi.")
    parser.add_argument("--lop-thuc-nghiem", default="12B3")
    parser.add_argument("--lop-doi-chung", default="12B4")
    args = parser.parse_args(argv)
    dem = tao_bai_sau(args.file_vao, args.file_ra, args.lop_thuc_nghiem, args.lop_doi_chung)
    print(f"Đã ghi {args.file_ra}")
    print(f"  Lớp thực nghiệm {args.lop_thuc_nghiem}: {dem[args.lop_thuc_nghiem]} học sinh, thêm câu đúng theo mẫu cố định.")
    print(f"  Lớp đối chứng {args.lop_doi_chung}: {dem[args.lop_doi_chung]} học sinh, thêm ít câu đúng hơn.")
    print("  Dữ liệu giả lập để chạy ví dụ, không phải kết quả thật.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
