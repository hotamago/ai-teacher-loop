"""Chuẩn hóa chuỗi: phần La Mã, câu, câu trả lời, đáp án, mã học sinh."""

from __future__ import annotations

import re
import unicodedata

_LA_MA = {
    "Ⅰ": "I", "Ⅱ": "II", "Ⅲ": "III", "Ⅳ": "IV", "Ⅴ": "V",
    "ⅰ": "I", "ⅱ": "II", "ⅲ": "III", "ⅳ": "IV", "ⅴ": "V",
}

_MA_HS = re.compile(r"HS\d{4,}")


def chuan_hoa_chuoi(s) -> str:
    """NFC, gộp khoảng trắng thừa, bỏ khoảng trắng đầu cuối."""
    if s is None:
        return ""
    return " ".join(unicodedata.normalize("NFC", str(s)).split())


def chuan_hoa_phan(s) -> str:
    """'Phần Ⅰ', 'phần i', 'I' → 'I'; 'II' → 'II'."""
    t = chuan_hoa_chuoi(s)
    t = "".join(_LA_MA.get(ch, ch) for ch in t)
    t = t.upper()
    t = re.sub(r"^PHẦN\s*", "", t)
    return t.strip(" .:-_")


def chuan_hoa_cau(s) -> str:
    """'Câu 1a', '1A', ' 1a ' → '1a'."""
    t = chuan_hoa_chuoi(s).casefold()
    t = re.sub(r"^câu\s*", "", t)
    return t.strip(" .:-_")


def chuan_hoa_tra_loi(gia_tri, phan: str) -> str:
    """Chuẩn hóa câu trả lời để so với đáp án. Trả '' khi trống."""
    s = chuan_hoa_chuoi(gia_tri)
    if not s:
        return ""
    if phan == "II":
        t = s.casefold()
        if t in ("đ", "d", "1", "true", "t", "đúng", "dung"):
            return "Đ"
        if t in ("s", "0", "false", "f", "sai"):
            return "S"
        return s.upper()
    if phan == "I":
        return s.upper()
    return s


def _thanh_so(s: str) -> float | None:
    t = s.replace(",", ".").replace(" ", "")
    try:
        return float(t)
    except ValueError:
        return None


def so_khop(tra_loi, dap_an, phan: str) -> bool | None:
    """True/False khi so được; None khi thiếu đáp án hoặc câu trả lời trống."""
    if dap_an is None or chuan_hoa_chuoi(dap_an) == "":
        return None
    a = chuan_hoa_tra_loi(tra_loi, phan)
    b = chuan_hoa_tra_loi(dap_an, phan)
    if a == "":
        return None
    if phan == "III":
        x, y = _thanh_so(a), _thanh_so(b)
        if x is not None and y is not None:
            return abs(x - y) < 1e-9
        return a.casefold() == b.casefold()
    return a == b


def la_ma_hs(s) -> bool:
    """Chuỗi có phải mã học sinh HS + 4 chữ số trở lên."""
    return bool(_MA_HS.fullmatch(chuan_hoa_chuoi(s).upper()))


def bo_dau(s) -> str:
    """Bỏ dấu tiếng Việt: 'Họ tên' → 'Ho ten'."""
    t = chuan_hoa_chuoi(s).replace("đ", "d").replace("Đ", "D")
    t = unicodedata.normalize("NFD", t)
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


def khoa_tieu_de(s) -> str:
    """Khóa so khớp tiêu đề cột: bỏ dấu, chữ thường, gộp khoảng trắng, bỏ dấu câu."""
    t = bo_dau(s).casefold()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def phan_loai_danh_tinh(gia_tri_list: list[str]) -> str:
    """'ma' nếu mọi giá trị là mã HS; 'ten' nếu không giá trị nào là mã; 'hon-hop' nếu lẫn."""
    co = [v for v in gia_tri_list if chuan_hoa_chuoi(v)]
    if not co:
        return "ten"
    so_ma = sum(1 for v in co if la_ma_hs(v))
    if so_ma == len(co):
        return "ma"
    if so_ma == 0:
        return "ten"
    return "hon-hop"
