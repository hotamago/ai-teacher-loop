"""AI – Teacher Loop: lõi tính toán và đọc ghi Sổ theo dõi trong một file.

File này để tải lên môi trường chạy mã của AI trò chuyện (ChatGPT, Gemini, Claude).
Chỉ cần thư viện chuẩn và openpyxl. Không cần mcp hay python-docx.
Sinh bằng `teacher-loop dong-goi`; không sửa tay.

Các hàm chính:
- doc_olm(path), doc_bang_tong_quat(path), doc_file_ket_qua(path): đọc file kết quả.
- doc_bang_cau_hoi(path): đọc bảng câu hỏi.
- cham_diem(ban_ghi, don_vis, luat_cham, don_vi_hop_le): chấm một học sinh; tu_kiem(kq_list): đối chiếu điểm gốc.
- an_danh_file(file_vao, file_ra, file_bang_ma_hoa, ban_ghi_list): ẩn danh file có họ tên, cấp mã, cập nhật Bảng mã hóa.
- phan_tich_ket_qua(ma_bai, ket_qua_list, don_vis, cau_hinh): phân tích một bài.
- chia_nhom_de_xuat(ket_qua_list, don_vis, cau_hinh): chia nhóm; thong_ke_chu_de_theo_hoc_sinh(...), hoc_sinh_can_chu_y(...): điểm yếu và danh sách cần chú ý.
- tinh_tien_bo(...), so_sanh_hai_nhom(...), tong_hop_thoi_gian_theo_cong_viec(...): tiến bộ, so sánh, thời gian.
- SoTheoDoi(path): đọc ghi Sổ theo dõi; tao_so_theo_doi(path), tao_bang_ma_hoa(path): tạo sổ và Bảng mã hóa đúng lược đồ.
- gan_ten_file(...): gắn tên lại để in (chạy trên máy giáo viên).

Ví dụ 5 dòng:
    import json
    from teacher_loop_bundle import doc_olm, doc_bang_cau_hoi, cham_diem, phan_tich_ket_qua, THONG_TIN_MAC_DINH
    du = doc_olm("ket-qua.xlsx"); don_vis, _ = doc_bang_cau_hoi("bang-cau-hoi.xlsx")
    luat = json.loads(THONG_TIN_MAC_DINH["luat_cham"])
    kq = [cham_diem(bg, [d for d in don_vis if d.ma_de == bg.ma_de], luat, du.don_vi_hop_le.get(bg.ma_de)) for bg in du.hoc_sinh]
    pt = phan_tich_ket_qua("bai-1", kq, don_vis, THONG_TIN_MAC_DINH)

Chạy bằng lệnh: python teacher_loop_bundle.py <lệnh> ... (xem --help).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
import unicodedata
import math
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise
import os
from contextlib import contextmanager
import openpyxl
import datetime as _dt
import zipfile
from openpyxl.styles import Font, PatternFill
import json
import shutil
import argparse
import sys

# ===== errors.py =============================================================
class TeacherLoopError(Exception):
    """Lỗi người dùng thấy được: thông điệp ngắn và gợi ý sửa.

    CLI in "Lỗi: … / Cách sửa: …" và trả mã 2. MCP trả đúng hai câu đó cho agent.
    """

    def __init__(self, thong_diep: str, cach_sua: str = "", chi_tiet: list | None = None) -> None:
        super().__init__(thong_diep)
        self.thong_diep = thong_diep
        self.cach_sua = cach_sua
        self.chi_tiet = chi_tiet or []

    def thanh_van_ban(self) -> str:
        if self.cach_sua:
            return f"Lỗi: {self.thong_diep}\nCách sửa: {self.cach_sua}"
        return f"Lỗi: {self.thong_diep}"

    def thanh_dict(self) -> dict:
        return {"loi": self.thong_diep, "cach_sua": self.cach_sua}

# ===== schema.py =============================================================
PHIEN_BAN_SO = 1

# --- Sổ theo dõi: so-theo-doi.xlsx -------------------------------------------------

SO_THEO_DOI_FILE = "so-theo-doi.xlsx"

SHEET_THONG_TIN = "ThongTin"
SHEET_HOC_SINH = "HocSinh"
SHEET_BAI_KIEM_TRA = "BaiKiemTra"
SHEET_CAU_HOI = "CauHoi"
SHEET_TRA_LOI = "TraLoi"
SHEET_KET_QUA = "KetQua"
SHEET_CHU_DE = "ChuDe"
SHEET_CAN_THIEP = "CanThiep"
SHEET_THOI_GIAN = "ThoiGian"
SHEET_NHAT_KY = "NhatKy"

COT: dict[str, tuple[str, ...]] = {
    SHEET_THONG_TIN: ("khoa", "gia_tri"),
    SHEET_HOC_SINH: ("ma_hs", "lop", "ghi_chu"),
    SHEET_BAI_KIEM_TRA: ("ma_bai", "ten", "ngay", "loai", "lop", "thang_diem", "nguon", "ghi_chu"),
    SHEET_CAU_HOI: (
        "ma_bai", "ma_de", "phan", "cau", "dap_an", "noi_dung", "chu_de", "muc_do",
        "yeu_cau_can_dat", "loai_khoi_chan_doan",
    ),
    SHEET_TRA_LOI: ("ma_bai", "ma_hs", "ma_de", "phan", "cau", "tra_loi", "dung"),
    SHEET_KET_QUA: (
        "ma_bai", "ma_hs", "lop", "ma_de", "diem", "diem_goc", "diem_phan", "so_dung", "so_sai",
        "so_trong", "nhom_de_xuat", "ly_do_nhom", "nhom_gv",
    ),
    SHEET_CHU_DE: ("ma_bai", "ma_hs", "chu_de", "so_don_vi", "so_dung", "ty_le", "la_diem_yeu"),
    SHEET_CAN_THIEP: (
        "ngay", "ma_bai_can_cu", "doi_tuong", "noi_dung", "hoc_lieu", "nguoi_thuc_hien",
        "ket_qua_sau", "ghi_chu",
    ),
    SHEET_THOI_GIAN: ("ngay", "cong_viec", "cach_lam", "so_phut", "ghi_chu"),
    SHEET_NHAT_KY: ("thoi_diem", "viec", "chi_tiet", "nguoi_quyet_dinh"),
}

THU_TU_SHEET: tuple[str, ...] = tuple(COT)

# Khóa của sheet ThongTin và giá trị mặc định (chuỗi, như khi ghi vào ô).
THONG_TIN_MAC_DINH: dict[str, str] = {
    "phien_ban_so": str(PHIEN_BAN_SO),
    "mon": "",
    "nam_hoc": "",
    "lop_thuc_nghiem": "",
    "lop_doi_chung": "",
    "cach_chia_nhom": "diem",
    "ten_nhom": "Cần hỗ trợ kiến thức cơ bản|Đáp ứng yêu cầu cơ bản|Có khả năng phát triển nâng cao",
    "nguong_diem": "4.0|5.5",
    "nguong_dat_muc": "0.5",
    "nguong_yeu": "0.5",
    "so_cau_toi_thieu": "2",
    "so_diem_yeu_toi_da": "3",
    # Đề Toán THPT cấu trúc 2025. Xem docs/DAC-TA.md mục 6.
    "luat_cham": (
        '{"I": {"kieu": "moi_cau", "diem": 0.25}, '
        '"II": {"kieu": "dung_sai_4y", "bang_diem": [0, 0.1, 0.25, 0.5, 1.0]}, '
        '"III": {"kieu": "moi_cau", "diem": 0.5}}'
    ),
}

LOAI_BAI: tuple[str, ...] = (
    "khao-sat-dau-vao", "kiem-tra-thuong-xuyen", "giua-ky", "cuoi-ky", "sau-can-thiep", "khac",
)
MUC_DO: tuple[str, ...] = ("Biết", "Hiểu", "Vận dụng")
CACH_CHIA_NHOM: tuple[str, ...] = ("diem", "muc_do")
KIEU_LUAT_CHAM: tuple[str, ...] = ("moi_cau", "dung_sai_4y")
CACH_LAM: tuple[str, ...] = ("truoc-ai", "co-ai")
XU_HUONG: tuple[str, ...] = ("tang", "giam", "on-dinh", "chua-du-du-lieu")

# --- Bảng mã hóa: bang-ma-hoa.xlsx (chỉ trên máy giáo viên) -------------------------

BANG_MA_HOA_FILE = "bang-ma-hoa.xlsx"
SHEET_MA_HOA = "MaHoa"
COT_MA_HOA: tuple[str, ...] = ("ma_hs", "ho_ten", "lop", "so_bao_danh", "ngay_sinh", "ghi_chu")
TIEN_TO_MA_HS = "HS"
SO_CHU_SO_MA_HS = 4

# --- Bảng câu hỏi giáo viên điền: bang-cau-hoi.xlsx ---------------------------------

BANG_CAU_HOI_FILE = "bang-cau-hoi.xlsx"
SHEET_BANG_CAU_HOI = "BangCauHoi"
# Tên cột giáo viên thấy -> tên cột trong sheet CauHoi của sổ.
COT_BANG_CAU_HOI: dict[str, str] = {
    "Mã đề": "ma_de",
    "Phần": "phan",
    "Câu": "cau",
    "Đáp án": "dap_an",
    "Nội dung": "noi_dung",
    "Chủ đề": "chu_de",
    "Mức độ": "muc_do",
    "Yêu cầu cần đạt": "yeu_cau_can_dat",
    "Loại khỏi chẩn đoán": "loai_khoi_chan_doan",
    "Ghi chú": "ghi_chu",
}

# --- Thư mục dữ liệu của giáo viên --------------------------------------------------

# goc/: file gốc có tên thật, chỉ trên máy giáo viên. an-danh/: file đưa cho AI được.
# ban-in/: bản có tên để in. bao-cao/: báo cáo xuất ra.
THU_MUC_GOC = "goc"
THU_MUC_AN_DANH = "an-danh"
THU_MUC_BAN_IN = "ban-in"
THU_MUC_BAO_CAO = "bao-cao"
AGENTS_THU_MUC_DU_LIEU = "AGENTS.md"

# --- Khóa chính của từng sheet (dùng để ghi đè đúng dòng) ---------------------------

KHOA_SHEET: dict[str, tuple[str, ...]] = {
    SHEET_THONG_TIN: ("khoa",),
    SHEET_HOC_SINH: ("ma_hs",),
    SHEET_BAI_KIEM_TRA: ("ma_bai",),
    SHEET_CAU_HOI: ("ma_bai", "ma_de", "phan", "cau"),
    SHEET_TRA_LOI: ("ma_bai", "ma_hs", "ma_de", "phan", "cau"),
    SHEET_KET_QUA: ("ma_bai", "ma_hs"),
    SHEET_CHU_DE: ("ma_bai", "ma_hs", "chu_de"),
}
# Sheet chỉ ghi thêm, không ghi đè.
SHEET_CHI_GHI_THEM: tuple[str, ...] = (SHEET_CAN_THIEP, SHEET_THOI_GIAN, SHEET_NHAT_KY)

# --- Độ rộng cột khi tạo file mẫu (đơn vị: ký tự) -----------------------------------

DO_RONG_COT: dict[str, dict[str, int]] = {
    SHEET_THONG_TIN: {"khoa": 22, "gia_tri": 70},
    SHEET_HOC_SINH: {"ma_hs": 10, "lop": 10, "ghi_chu": 40},
    SHEET_BAI_KIEM_TRA: {"ma_bai": 12, "ten": 40, "ngay": 12, "loai": 22, "lop": 14, "thang_diem": 10, "nguon": 30, "ghi_chu": 40},
    SHEET_CAU_HOI: {"ma_bai": 12, "ma_de": 8, "phan": 6, "cau": 6, "dap_an": 10, "noi_dung": 40, "chu_de": 30, "muc_do": 12, "yeu_cau_can_dat": 40, "loai_khoi_chan_doan": 18},
    SHEET_TRA_LOI: {"ma_bai": 12, "ma_hs": 10, "ma_de": 8, "phan": 6, "cau": 6, "tra_loi": 12, "dung": 6},
    SHEET_KET_QUA: {"ma_bai": 12, "ma_hs": 10, "lop": 10, "ma_de": 8, "diem": 8, "diem_goc": 10, "diem_phan": 30, "so_dung": 8, "so_sai": 8, "so_trong": 8, "nhom_de_xuat": 12, "ly_do_nhom": 50, "nhom_gv": 10},
    SHEET_CHU_DE: {"ma_bai": 12, "ma_hs": 10, "chu_de": 30, "so_don_vi": 10, "so_dung": 8, "ty_le": 8, "la_diem_yeu": 12},
    SHEET_CAN_THIEP: {"ngay": 12, "ma_bai_can_cu": 14, "doi_tuong": 16, "noi_dung": 50, "hoc_lieu": 30, "nguoi_thuc_hien": 18, "ket_qua_sau": 30, "ghi_chu": 30},
    SHEET_THOI_GIAN: {"ngay": 12, "cong_viec": 30, "cach_lam": 12, "so_phut": 10, "ghi_chu": 30},
    SHEET_NHAT_KY: {"thoi_diem": 20, "viec": 30, "chi_tiet": 60, "nguoi_quyet_dinh": 18},
    SHEET_MA_HOA: {"ma_hs": 10, "ho_ten": 30, "lop": 10, "so_bao_danh": 14, "ngay_sinh": 12, "ghi_chu": 30},
    SHEET_BANG_CAU_HOI: {ten: 24 for ten in COT_BANG_CAU_HOI},
}

# --- Nhãn cột bảng câu hỏi theo thứ tự hiển thị -------------------------------------

COT_BANG_CAU_HOI_THU_TU: tuple[str, ...] = tuple(COT_BANG_CAU_HOI)

# ===== core/models.py ========================================================
KhoaDonVi = tuple[str, str]  # (phần, câu), ví dụ ("I", "1") hoặc ("II", "1a")


@dataclass
class DonVi:
    """Một đơn vị trả lời của một mã đề: một câu ở phần I/III, một ý ở phần II."""

    ma_de: str
    phan: str
    cau: str
    dap_an: str = ""
    noi_dung: str = ""
    chu_de: str = ""
    muc_do: str = ""
    yeu_cau_can_dat: str = ""
    loai_khoi_chan_doan: str = ""
    ghi_chu: str = ""

    @property
    def khoa(self) -> KhoaDonVi:
        return (self.phan, self.cau)

    @property
    def cau_goc(self) -> str:
        """Câu cha: '1a' → '1'; '1' → '1'."""
        return self.cau.rstrip("abcd")


@dataclass
class BanGhiHocSinh:
    """Một dòng học sinh đọc từ file kết quả. Họ tên chỉ nằm trong tiến trình."""

    ma_hs: str = ""
    ho_ten: str = ""
    so_bao_danh: str = ""
    ngay_sinh: str = ""
    lop: str = ""
    ma_de: str = ""
    diem_goc: float | None = None
    dong: int = 0
    tra_loi: dict[KhoaDonVi, str] = field(default_factory=dict)
    dung: dict[KhoaDonVi, int | None] = field(default_factory=dict)
    diem_truc_tiep: dict[KhoaDonVi, float] = field(default_factory=dict)


@dataclass
class DuLieuDoc:
    """Kết quả đọc một file kết quả, đã tách khỏi định dạng nguồn."""

    hoc_sinh: list[BanGhiHocSinh] = field(default_factory=list)
    don_vi_hop_le: dict[str, set[KhoaDonVi]] = field(default_factory=dict)
    canh_bao: list[str] = field(default_factory=list)


@dataclass
class KetQuaCham:
    """Kết quả chấm một học sinh."""

    ma_hs: str
    lop: str
    ma_de: str
    diem: float
    diem_goc: float | None = None
    diem_phan: dict[str, float] = field(default_factory=dict)
    so_dung: int = 0
    so_sai: int = 0
    so_trong: int = 0
    tra_loi: dict[KhoaDonVi, str] = field(default_factory=dict)
    dung: dict[KhoaDonVi, int | None] = field(default_factory=dict)
    nhom_de_xuat: int | None = None
    nhom_gv: int | None = None
    ly_do_nhom: str = ""

    @property
    def nhom(self) -> int | None:
        """Nhóm cuối cùng: nhom_gv nếu có, không thì nhom_de_xuat."""
        return self.nhom_gv or self.nhom_de_xuat


@dataclass
class ThongKeNhom:
    """Một dòng thống kê theo lớp, phần, chủ đề hoặc mức độ."""

    ten: str
    so_hoc_sinh: int = 0
    so_don_vi: int = 0
    so_luot: int = 0
    so_dung: int = 0
    so_trong: int = 0
    ty_le_dung: float | None = None
    diem_trung_binh: float | None = None


@dataclass
class PhanTichBai:
    """Toàn bộ kết quả phân tích một bài, đủ cho báo cáo và CLI."""

    ma_bai: str
    tong_quan: dict = field(default_factory=dict)
    theo_lop: list[dict] = field(default_factory=list)
    theo_phan: list[dict] = field(default_factory=list)
    theo_cau: list[dict] = field(default_factory=list)
    theo_chu_de: list[dict] = field(default_factory=list)
    theo_muc_do: list[dict] = field(default_factory=list)
    diem_nghen: list[dict] = field(default_factory=list)
    phuong_an_nhieu: list[dict] = field(default_factory=list)
    diem_yeu: dict[str, list[dict]] = field(default_factory=dict)
    canh_bao: list[str] = field(default_factory=list)

# ===== core/text.py ==========================================================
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

# ===== core/stats.py =========================================================
def lam_tron(x: float, so_chu_so: int = 2) -> float:
    """Làm tròn nửa lên (không phải làm tròn ngân hàng của round)."""
    if x is None:
        return x
    don_vi = Decimal(1).scaleb(-so_chu_so)
    return float(Decimal(str(x)).quantize(don_vi, rounding=ROUND_HALF_UP))


def trung_binh(xs: list[float]) -> float | None:
    if not xs:
        return None
    return sum(xs) / len(xs)


def do_lech_chuan(xs: list[float]) -> float | None:
    """Độ lệch chuẩn mẫu (chia n−1). Ít hơn 2 giá trị thì không tính."""
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def phuong_sai(xs: list[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    m = sum(xs) / n
    return sum((x - m) ** 2 for x in xs) / (n - 1)


def _betacf(a: float, b: float, x: float) -> float:
    """Phân số liên tục cho beta không đầy đủ (Numerical Recipes, betacf)."""
    max_it = 300
    eps = 3e-14
    fpmin = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_it + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def beta_khong_day_du(a: float, b: float, x: float) -> float:
    """Beta không đầy đủ chuẩn hóa I_x(a, b), giá trị trong [0, 1]."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log1p(-x)
    )
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def phan_phoi_t_cdf(t: float, df: float) -> float:
    """P(T ≤ t) của phân phối t Student với df bậc tự do."""
    if df <= 0:
        return float("nan")
    x = df / (df + t * t)
    p = 0.5 * beta_khong_day_du(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def p_hai_phia_t(t: float, df: float) -> float:
    """p-value hai phía cho kiểm định t."""
    return 2.0 * (1.0 - phan_phoi_t_cdf(abs(t), df))


def kiem_dinh_welch(x1: list[float], x2: list[float]) -> dict | None:
    """Kiểm định t Welch cho hai mẫu độc lập. Trả t, df, p; None nếu không đủ dữ liệu."""
    n1, n2 = len(x1), len(x2)
    if n1 < 2 or n2 < 2:
        return None
    m1 = sum(x1) / n1
    m2 = sum(x2) / n2
    v1 = phuong_sai(x1)
    v2 = phuong_sai(x2)
    se2 = v1 / n1 + v2 / n2
    if se2 <= 0:
        return None
    t = (m1 - m2) / math.sqrt(se2)
    df = se2**2 / ((v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1))
    return {"t": t, "df": df, "p": p_hai_phia_t(t, df)}


def cohens_d(x1: list[float], x2: list[float]) -> float | None:
    """Cohen's d với độ lệch chuẩn gộp."""
    n1, n2 = len(x1), len(x2)
    if n1 < 2 or n2 < 2:
        return None
    v1 = phuong_sai(x1)
    v2 = phuong_sai(x2)
    pooled = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    if pooled == 0:
        return None
    return (sum(x1) / n1 - sum(x2) / n2) / pooled


def mo_ta_muc_anh_huong(d: float | None) -> str:
    """Một câu tiếng Việt cho Cohen's d."""
    if d is None:
        return "chưa đủ dữ liệu để tính mức ảnh hưởng"
    a = abs(d)
    if a < 0.2:
        muc = "không đáng kể"
    elif a < 0.5:
        muc = "nhỏ"
    elif a < 0.8:
        muc = "vừa"
    else:
        muc = "lớn"
    return f"mức ảnh hưởng {muc} (d = {lam_tron(d, 2)})"

# ===== core/scoring.py =======================================================
def _dung_cua(ban_ghi: BanGhiHocSinh, dv: DonVi) -> int | None:
    """Đúng/sai của một đơn vị: ưu tiên cột D/S của file nguồn, không có thì so đáp án."""
    if dv.khoa in ban_ghi.dung:
        return ban_ghi.dung[dv.khoa]
    khop = so_khop(ban_ghi.tra_loi.get(dv.khoa, ""), dv.dap_an, dv.phan)
    if khop is None:
        return None
    return 1 if khop else 0


def ma_hs_cua(ban_ghi: BanGhiHocSinh) -> str:
    """Mã học sinh của một dòng: cột mã, không có thì cột Họ tên khi đã ẩn danh (chứa mã HS)."""
    if ban_ghi.ma_hs:
        return ban_ghi.ma_hs.upper()
    if la_ma_hs(ban_ghi.ho_ten):
        return ban_ghi.ho_ten.upper()
    return ""


def gom_theo_phan(don_vis: list[DonVi]) -> dict[str, list[DonVi]]:
    theo_phan: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        theo_phan.setdefault(dv.phan, []).append(dv)
    return theo_phan


def cham_diem(
    ban_ghi: BanGhiHocSinh,
    don_vis: list[DonVi],
    luat_cham: dict,
    don_vi_hop_le: set[KhoaDonVi] | None = None,
) -> KetQuaCham:
    """Chấm một học sinh theo luật chấm.

    don_vi_hop_le: bỏ đơn vị không có dữ liệu của mã đề (cột dự phòng).
    Ô bỏ trống tính là chưa đạt. Tổng làm tròn 2 chữ số.
    """
    dung_map: dict[KhoaDonVi, int | None] = {}
    diem_phan: dict[str, float] = {}
    so_dung = so_sai = so_trong = 0
    for phan, ds in gom_theo_phan(don_vis).items():
        ds = [dv for dv in ds if don_vi_hop_le is None or dv.khoa in don_vi_hop_le]
        if not ds:
            continue
        luat = luat_cham.get(phan)
        if not luat:
            continue
        kieu = luat.get("kieu", "moi_cau")
        if kieu == "moi_cau":
            diem_moi_cau = float(luat.get("diem", 0))
            tong = 0.0
            for dv in ds:
                d = _dung_cua(ban_ghi, dv)
                dung_map[dv.khoa] = d
                if d == 1:
                    tong += diem_moi_cau
                    so_dung += 1
                elif d == 0:
                    so_sai += 1
                else:
                    so_trong += 1
            diem_phan[phan] = lam_tron(tong, 2)
        elif kieu == "dung_sai_4y":
            bang = [float(x) for x in luat.get("bang_diem", [])]
            if not bang:
                raise TeacherLoopError(
                    f"Luật chấm phần {phan} kiểu dung_sai_4y nhưng thiếu bang_diem.",
                    "Thêm bang_diem vào luat_cham trong sheet ThongTin, ví dụ [0, 0.1, 0.25, 0.5, 1.0].",
                )
            nhom_cau: dict[str, list[DonVi]] = {}
            for dv in ds:
                nhom_cau.setdefault(dv.cau_goc, []).append(dv)
            tong = 0.0
            for ds_cau in nhom_cau.values():
                n = 0
                for dv in ds_cau:
                    d = _dung_cua(ban_ghi, dv)
                    dung_map[dv.khoa] = d
                    if d == 1:
                        n += 1
                        so_dung += 1
                    elif d == 0:
                        so_sai += 1
                    else:
                        so_trong += 1
                tong += bang[min(n, len(bang) - 1)]
            diem_phan[phan] = lam_tron(tong, 2)
        else:
            raise TeacherLoopError(
                f"Luật chấm phần {phan} có kiểu '{kieu}' không hỗ trợ.",
                "Dùng kieu 'moi_cau' hoặc 'dung_sai_4y' trong luat_cham.",
            )
    tong = lam_tron(sum(diem_phan.values()), 2)
    return KetQuaCham(
        ma_hs=ma_hs_cua(ban_ghi),
        lop=ban_ghi.lop,
        ma_de=ban_ghi.ma_de,
        diem=tong,
        diem_goc=ban_ghi.diem_goc,
        diem_phan=diem_phan,
        so_dung=so_dung,
        so_sai=so_sai,
        so_trong=so_trong,
        tra_loi=dict(ban_ghi.tra_loi),
        dung=dung_map,
    )


def tu_kiem(ket_qua_list: list[KetQuaCham], sai_so: float = 0.01) -> list[dict]:
    """Danh sách học sinh lệch điểm gốc quá sai_so."""
    lech = []
    for kq in ket_qua_list:
        if kq.diem_goc is None:
            continue
        if abs(kq.diem - kq.diem_goc) > sai_so:
            lech.append({"ma_hs": kq.ma_hs, "diem_tinh": kq.diem, "diem_goc": kq.diem_goc})
    return lech


def suy_dap_an(ban_ghi_list: list[BanGhiHocSinh], don_vis: list[DonVi]) -> tuple[dict[KhoaDonVi, str], list[str]]:
    """Suy đáp án cho đơn vị chưa có: câu trả lời phổ biến nhất trong các bài có D.

    Xét theo từng mã đề. Không ai đúng thì để trống và cảnh báo.
    """
    canh_bao: list[str] = []
    ket_qua: dict[KhoaDonVi, str] = {}
    for dv in don_vis:
        if chuan_hoa_tra_loi(dv.dap_an, dv.phan):
            continue
        dem: dict[str, int] = {}
        for bg in ban_ghi_list:
            if bg.ma_de != dv.ma_de:
                continue
            if bg.dung.get(dv.khoa) == 1:
                tl = chuan_hoa_tra_loi(bg.tra_loi.get(dv.khoa, ""), dv.phan)
                if tl:
                    dem[tl] = dem.get(tl, 0) + 1
        if dem:
            ket_qua[dv.khoa] = min(dem.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        else:
            canh_bao.append(
                f"Không suy được đáp án cho {dv.phan}.{dv.cau} mã đề {dv.ma_de}: không có bài nào đúng đơn vị này."
            )
    return ket_qua, canh_bao


def kiem_luat_cham(don_vis: list[DonVi], luat_cham: dict) -> list[str]:
    """Cảnh báo khi luật chấm và bảng câu hỏi không khớp phần nào."""
    canh_bao: list[str] = []
    phan_co_don_vi = set(gom_theo_phan(don_vis))
    for phan in sorted(phan_co_don_vi - set(luat_cham)):
        canh_bao.append(f"Phần {phan} có câu hỏi nhưng luật chấm không có phần này; phần này không được tính điểm.")
    for phan in sorted(set(luat_cham) - phan_co_don_vi):
        canh_bao.append(f"Luật chấm có phần {phan} nhưng bảng câu hỏi không có câu nào của phần này.")
    return canh_bao


def diem_toi_da(don_vis: list[DonVi], luat_cham: dict) -> float:
    """Điểm tối đa của bài theo luật chấm, tính cho một mã đề (lấy mã đề cao nhất)."""
    theo_de: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        theo_de.setdefault(dv.ma_de, []).append(dv)
    return max((_diem_toi_da_mot_de(ds, luat_cham) for ds in theo_de.values()), default=0.0)


def _diem_toi_da_mot_de(don_vis: list[DonVi], luat_cham: dict) -> float:
    tong = 0.0
    for phan, ds in gom_theo_phan(don_vis).items():
        luat = luat_cham.get(phan)
        if not luat:
            continue
        kieu = luat.get("kieu", "moi_cau")
        if kieu == "moi_cau":
            tong += len(ds) * float(luat.get("diem", 0))
        elif kieu == "dung_sai_4y":
            bang = [float(x) for x in luat.get("bang_diem", [])]
            so_cau = len({dv.cau_goc for dv in ds})
            tong += so_cau * (max(bang) if bang else 0.0)
    return lam_tron(tong, 2)


def cham_diem_truc_tiep(
    ban_ghi: BanGhiHocSinh,
    don_vis: list[DonVi],
    don_vi_hop_le: set[KhoaDonVi] | None = None,
) -> KetQuaCham:
    """Chấm khi bảng kết quả đã ghi điểm từng câu: tổng là tổng điểm các ô."""
    diem_phan: dict[str, float] = {}
    so_dung = so_sai = so_trong = 0
    for dv in don_vis:
        if don_vi_hop_le is not None and dv.khoa not in don_vi_hop_le:
            continue
        diem = ban_ghi.diem_truc_tiep.get(dv.khoa)
        if diem is None:
            so_trong += 1
            continue
        diem_phan[dv.phan] = diem_phan.get(dv.phan, 0.0) + diem
        if diem > 0:
            so_dung += 1
        else:
            so_sai += 1
    tong = lam_tron(sum(diem_phan.values()), 2)
    return KetQuaCham(
        ma_hs=ma_hs_cua(ban_ghi),
        lop=ban_ghi.lop,
        ma_de=ban_ghi.ma_de,
        diem=tong,
        diem_goc=ban_ghi.diem_goc,
        diem_phan={k: lam_tron(v, 2) for k, v in diem_phan.items()},
        so_dung=so_dung,
        so_sai=so_sai,
        so_trong=so_trong,
        tra_loi=dict(ban_ghi.tra_loi),
        dung=dict(ban_ghi.dung),
    )

# ===== core/grouping.py ======================================================
def _so_cau_hinh(s, ten: str) -> float:
    try:
        return float(str(s).strip().replace(",", "."))
    except (TypeError, ValueError):
        raise TeacherLoopError(
            f"Giá trị '{s}' của {ten} không phải số.",
            "Sửa trong sheet ThongTin của Sổ theo dõi, ví dụ nguong_diem = 4.0|5.5.",
        )


def doc_cau_hinh_nhom(cau_hinh: dict) -> dict:
    """Đọc và kiểm cấu hình chia nhóm từ sheet ThongTin."""
    ten_nhom = [t.strip() for t in str(cau_hinh.get("ten_nhom", "")).split("|") if t.strip()]
    if len(ten_nhom) < 2:
        raise TeacherLoopError(
            "Cần ít nhất 2 tên nhóm trong ten_nhom.",
            "Sửa ten_nhom trong sheet ThongTin, các tên ngăn bằng dấu |, ví dụ: Cần hỗ trợ|Đạt cơ bản|Nâng cao.",
        )
    nguong_diem = []
    for t in str(cau_hinh.get("nguong_diem", "")).split("|"):
        if t.strip():
            nguong_diem.append(_so_cau_hinh(t, "nguong_diem"))
    if len(nguong_diem) != len(ten_nhom) - 1:
        raise TeacherLoopError(
            f"Có {len(ten_nhom)} nhóm nhưng {len(nguong_diem)} ngưỡng điểm; cần đúng {len(ten_nhom) - 1} ngưỡng.",
            "Sửa nguong_diem trong sheet ThongTin, các ngưỡng ngăn bằng dấu |, ví dụ 4.0|5.5 cho 3 nhóm.",
        )
    if any(b <= a for a, b in pairwise(nguong_diem)):
        raise TeacherLoopError(
            "Các ngưỡng điểm phải tăng dần.",
            "Sửa nguong_diem trong sheet ThongTin, ví dụ 4.0|5.5.",
        )
    return {
        "ten_nhom": ten_nhom,
        "nguong_diem": nguong_diem,
        "nguong_dat_muc": _so_cau_hinh(cau_hinh.get("nguong_dat_muc", "0.5"), "nguong_dat_muc"),
    }


def chia_nhom_diem(diem: float, nguong: list[float], so_nhom: int) -> int:
    """Nhóm theo điểm. Điểm bằng ngưỡng cuối vẫn ở nhóm N−1."""
    for k, ng in enumerate(nguong, start=1):
        if diem < ng:
            return k
    if diem == nguong[-1]:
        return so_nhom - 1
    return so_nhom


def chuan_hoa_muc_do(s) -> str:
    """Đưa mức độ về đúng tên chuẩn Biết/Hiểu/Vận dụng; không khớp thì trả nguyên văn."""
    t = chuan_hoa_chuoi(s)
    for muc in MUC_DO:
        if t.casefold() == muc.casefold():
            return muc
    return t


def ty_le_theo_muc(kq: KetQuaCham, don_vis: list[DonVi]) -> dict[str, float | None]:
    """Tỷ lệ đúng từng mức của một học sinh; None nếu mức không có đơn vị nào."""
    index = {dv.khoa: dv for dv in don_vis}
    dem: dict[str, list[int]] = {}
    for khoa, d in kq.dung.items():
        dv = index.get(khoa)
        if dv is None or chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            continue
        muc = chuan_hoa_muc_do(dv.muc_do)
        if not muc:
            continue
        g = dem.setdefault(muc, [0, 0])
        g[0] += 1
        if d == 1:
            g[1] += 1
    return {muc: (dem[muc][1] / dem[muc][0] if muc in dem else None) for muc in MUC_DO}


def chia_nhom_muc_do(ty_le: dict[str, float | None], nguong_dat_muc: float, so_nhom: int) -> tuple[int, int, int]:
    """Nhóm theo mức độ. Trả (nhóm, bậc t, số mức L)."""
    co = [m for m in ty_le if ty_le[m] is not None]
    so_muc = len(co)
    if so_muc == 0:
        raise TeacherLoopError(
            "Không có đơn vị nào được gán mức độ nên không chia nhóm theo mức độ được.",
            "Điền cột Mức độ trong bảng câu hỏi (Biết, Hiểu, Vận dụng), hoặc dùng cách chia nhóm theo điểm.",
        )
    bac = 0
    for muc in co:
        if ty_le[muc] >= nguong_dat_muc:
            bac += 1
        else:
            break
    nhom = math.floor(bac * (so_nhom - 1) / so_muc + 0.5) + 1
    return nhom, bac, so_muc


def _so_vn(v: float) -> str:
    """Số kiểu Việt Nam: dấu phẩy thập phân, ít nhất một chữ số sau dấu phẩy."""
    s = f"{v:.2f}".rstrip("0")
    if s.endswith("."):
        s += "0"
    return s.replace(".", ",")


def _ly_do_diem(diem: float, nhom: int, cfg: dict) -> str:
    ten = cfg["ten_nhom"][nhom - 1]
    nguong = cfg["nguong_diem"]
    so_nhom = len(cfg["ten_nhom"])
    if nhom == 1:
        return f"Điểm {_so_vn(diem)} dưới ngưỡng {_so_vn(nguong[0])} nên vào nhóm 1 ({ten})."
    if nhom == so_nhom:
        return f"Điểm {_so_vn(diem)} trên ngưỡng {_so_vn(nguong[-1])} nên vào nhóm {so_nhom} ({ten})."
    if diem == nguong[-1]:
        return f"Điểm {_so_vn(diem)} bằng ngưỡng {_so_vn(nguong[-1])} nên vẫn ở nhóm {nhom} ({ten})."
    return (
        f"Điểm {_so_vn(diem)} từ ngưỡng {_so_vn(nguong[nhom - 2])} đến ngưỡng {_so_vn(nguong[nhom - 1])} "
        f"nên vào nhóm {nhom} ({ten})."
    )


def _ly_do_muc_do(ty_le: dict[str, float | None], nhom: int, bac: int, so_muc: int, cfg: dict) -> str:
    ten = cfg["ten_nhom"][nhom - 1]
    phan = ", ".join(
        f"{muc} {_so_vn(ty_le[muc])}" for muc in ty_le if ty_le[muc] is not None
    )
    return f"Đạt {bac}/{so_muc} mức liên tiếp ({phan}) nên vào nhóm {nhom} ({ten})."


def chia_nhom_de_xuat(ket_qua_list: list[KetQuaCham], don_vis: list[DonVi], cau_hinh: dict) -> dict[str, dict]:
    """Chia nhóm đề xuất cho từng học sinh. Trả {ma_hs: {nhom, ly_do}}."""
    cfg = doc_cau_hinh_nhom(cau_hinh)
    cach = str(cau_hinh.get("cach_chia_nhom", "diem")).strip() or "diem"
    so_nhom = len(cfg["ten_nhom"])
    ket_qua: dict[str, dict] = {}
    for kq in ket_qua_list:
        if cach == "diem":
            nhom = chia_nhom_diem(kq.diem, cfg["nguong_diem"], so_nhom)
            ly_do = _ly_do_diem(kq.diem, nhom, cfg)
        elif cach == "muc_do":
            ty_le = ty_le_theo_muc(kq, don_vis)
            nhom, bac, so_muc = chia_nhom_muc_do(ty_le, cfg["nguong_dat_muc"], so_nhom)
            ly_do = _ly_do_muc_do(ty_le, nhom, bac, so_muc, cfg)
        else:
            raise TeacherLoopError(
                f"Cách chia nhóm '{cach}' không hỗ trợ.",
                "Đặt cach_chia_nhom trong sheet ThongTin là 'diem' hoặc 'muc_do'.",
            )
        ket_qua[kq.ma_hs] = {"nhom": nhom, "ly_do": ly_do}
    return ket_qua


def nhan_nhom_co_nguong(cau_hinh: dict, ten_nhom: list[str]) -> list[str]:
    """Nhãn nhóm kèm ngưỡng điểm, dùng nguyên văn trong báo cáo.

    Ví dụ 3 nhóm, ngưỡng 4.0|5.5: 'Dưới 4,0', 'Từ 4,0 đến 5,5', 'Trên 5,5'.
    Chia theo mức độ thì không có ngưỡng điểm, trả tên nhóm.
    """
    cach = str(cau_hinh.get("cach_chia_nhom", "diem"))
    if cach != "diem":
        return list(ten_nhom)
    nguong = [float(t.replace(",", ".")) for t in str(cau_hinh.get("nguong_diem", "")).split("|") if t.strip()]
    so_nhom = len(ten_nhom)
    if len(nguong) != so_nhom - 1:
        return list(ten_nhom)
    nhan = []
    for k in range(1, so_nhom + 1):
        if k == 1:
            nhan.append(f"Đến {_so_vn(nguong[0])}" if so_nhom == 2 else f"Dưới {_so_vn(nguong[0])}")
        elif k == so_nhom:
            nhan.append(f"Trên {_so_vn(nguong[-1])}")
        elif k == so_nhom - 1:
            nhan.append(f"Từ {_so_vn(nguong[k - 2])} đến {_so_vn(nguong[k - 1])}")
        else:
            nhan.append(f"Từ {_so_vn(nguong[k - 2])} đến dưới {_so_vn(nguong[k - 1])}")
    return nhan

# ===== core/analysis.py ======================================================
def ten_chan_doan(dv: DonVi) -> str:
    """Tên gom chẩn đoán: chủ đề, không có thì nội dung, không nữa thì phần.câu."""
    return chuan_hoa_chuoi(dv.chu_de) or chuan_hoa_chuoi(dv.noi_dung) or f"{dv.phan}.{dv.cau}"


def _thong_ke_luot(gom: dict[str, dict]) -> list[dict]:
    ket_qua = []
    for ten, g in gom.items():
        so_luot = g["so_luot"]
        ket_qua.append(
            {
                "ten": ten,
                "so_don_vi": len(g["so_don_vi"]),
                "so_hoc_sinh": len(g["hoc_sinh"]),
                "so_luot": so_luot,
                "so_dung": g["so_dung"],
                "so_trong": g["so_trong"],
                "ty_le_dung": lam_tron(g["so_dung"] / so_luot, 4) if so_luot else None,
            }
        )
    return ket_qua


def _gom_luot(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict], khoa_chon) -> dict[str, dict]:
    gom: dict[str, dict] = {}
    for kq in ket_qua_list:
        index = index_theo_de.get(kq.ma_de, {})
        for khoa, d in kq.dung.items():
            dv = index.get(khoa)
            if dv is None:
                continue
            ten = khoa_chon(dv)
            if not ten:
                continue
            g = gom.setdefault(
                ten,
                {"so_don_vi": set(), "so_luot": 0, "so_dung": 0, "so_trong": 0, "hoc_sinh": set()},
            )
            g["so_don_vi"].add((dv.ma_de, dv.phan, dv.cau))
            g["so_luot"] += 1
            g["hoc_sinh"].add(kq.ma_hs)
            if d == 1:
                g["so_dung"] += 1
            elif d is None:
                g["so_trong"] += 1
    return gom


def _tong_quan(ket_qua_list: list[KetQuaCham], nhom: dict[str, dict], ten_nhom: list[str]) -> dict:
    diem = [kq.diem for kq in ket_qua_list]
    phan_bo = {ten: 0 for ten in ten_nhom}
    for kq in ket_qua_list:
        n = nhom.get(kq.ma_hs, {}).get("nhom")
        if n and 1 <= n <= len(ten_nhom):
            phan_bo[ten_nhom[n - 1]] += 1
    return {
        "so_hoc_sinh": len(ket_qua_list),
        "trung_binh": lam_tron(trung_binh(diem), 2) if diem else None,
        "do_lech_chuan": lam_tron(do_lech_chuan(diem), 2) if len(diem) >= 2 else None,
        "thap_nhat": min(diem) if diem else None,
        "cao_nhat": max(diem) if diem else None,
        "phan_bo_nhom": phan_bo,
    }


def _theo_lop(ket_qua_list: list[KetQuaCham], nhom: dict[str, dict], ten_nhom: list[str]) -> list[dict]:
    theo_lop: dict[str, list[KetQuaCham]] = {}
    for kq in ket_qua_list:
        theo_lop.setdefault(kq.lop or "(chưa ghi lớp)", []).append(kq)
    ket_qua = []
    for lop in sorted(theo_lop):
        ds = theo_lop[lop]
        diem = [kq.diem for kq in ds]
        phan_bo = {ten: 0 for ten in ten_nhom}
        for kq in ds:
            n = nhom.get(kq.ma_hs, {}).get("nhom")
            if n and 1 <= n <= len(ten_nhom):
                phan_bo[ten_nhom[n - 1]] += 1
        ket_qua.append(
            {
                "lop": lop,
                "so_hoc_sinh": len(ds),
                "trung_binh": lam_tron(trung_binh(diem), 2),
                "do_lech_chuan": lam_tron(do_lech_chuan(diem), 2) if len(diem) >= 2 else None,
                "thap_nhat": min(diem),
                "cao_nhat": max(diem),
                "phan_bo_nhom": phan_bo,
            }
        )
    return ket_qua


def _theo_phan(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    gom = _gom_luot(ket_qua_list, index_theo_de, lambda dv: dv.phan)
    ket_qua = _thong_ke_luot(gom)
    diem_phan: dict[str, list[float]] = {}
    for kq in ket_qua_list:
        for phan, diem in kq.diem_phan.items():
            diem_phan.setdefault(phan, []).append(diem)
    for dong in ket_qua:
        ds = diem_phan.get(dong["ten"], [])
        dong["diem_trung_binh"] = lam_tron(trung_binh(ds), 2) if ds else None
    ket_qua.sort(key=lambda d: d["ten"])
    return ket_qua


def _theo_cau(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    """Gom các mã đề cùng nội dung câu (câu gốc)."""

    def khoa(dv: DonVi) -> str:
        noi_dung = chuan_hoa_chuoi(dv.noi_dung)
        return noi_dung or f"{dv.phan}.{dv.cau}"

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    ket_qua.sort(key=lambda d: (-(d["ty_le_dung"] or 0), d["ten"]))
    return ket_qua


def _theo_chu_de(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    def khoa(dv: DonVi) -> str:
        if chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            return ""
        return ten_chan_doan(dv)

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    ket_qua.sort(key=lambda d: (d["ty_le_dung"] if d["ty_le_dung"] is not None else 1, d["ten"]))
    return ket_qua


def _theo_muc_do(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    def khoa(dv: DonVi) -> str:
        if chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
            return ""
        return chuan_hoa_muc_do(dv.muc_do)

    gom = _gom_luot(ket_qua_list, index_theo_de, khoa)
    ket_qua = _thong_ke_luot(gom)
    thu_tu = {"Biết": 0, "Hiểu": 1, "Vận dụng": 2}
    ket_qua.sort(key=lambda d: (thu_tu.get(d["ten"], 9), d["ten"]))
    return ket_qua


def _phuong_an_nhieu(ket_qua_list: list[KetQuaCham], index_theo_de: dict[str, dict]) -> list[dict]:
    ket_qua = []
    for ma_de in sorted(index_theo_de):
        hs_cua_de = [kq for kq in ket_qua_list if kq.ma_de == ma_de]
        if not hs_cua_de:
            continue
        for khoa, dv in index_theo_de[ma_de].items():
            if dv.phan != "I":
                continue
            dap_an = chuan_hoa_tra_loi(dv.dap_an, "I")
            dem: dict[str, int] = {}
            for kq in hs_cua_de:
                tl = chuan_hoa_tra_loi(kq.tra_loi.get(khoa, ""), "I")
                if tl:
                    dem[tl] = dem.get(tl, 0) + 1
            sai = {a: n for a, n in dem.items() if a != dap_an}
            if not sai:
                continue
            phuong_an, so_hs = min(sai.items(), key=lambda kv: (-kv[1], kv[0]))
            ket_qua.append(
                {
                    "ma_de": ma_de,
                    "cau": dv.cau,
                    "dap_an": dap_an,
                    "phuong_an": phuong_an,
                    "so_hs": so_hs,
                    "ty_le": lam_tron(so_hs / len(hs_cua_de), 4),
                }
            )
    ket_qua.sort(key=lambda d: (-d["so_hs"], d["ma_de"], d["cau"]))
    return ket_qua


def thong_ke_chu_de_theo_hoc_sinh(
    ket_qua_list: list[KetQuaCham],
    index_theo_de: dict[str, dict],
    nguong_yeu: float,
    so_cau_toi_thieu: int,
    so_diem_yeu_toi_da: int,
) -> dict[str, list[dict]]:
    """Mỗi học sinh: mọi chủ đề chẩn đoán với tỷ lệ đúng và cờ điểm yếu, đã sắp xếp."""
    ket_qua: dict[str, list[dict]] = {}
    for kq in ket_qua_list:
        index = index_theo_de.get(kq.ma_de, {})
        theo_chu_de: dict[str, list[int]] = {}
        for khoa, d in kq.dung.items():
            dv = index.get(khoa)
            if dv is None or chuan_hoa_chuoi(dv.loai_khoi_chan_doan):
                continue
            ten = ten_chan_doan(dv)
            g = theo_chu_de.setdefault(ten, [0, 0])
            g[0] += 1
            if d == 1:
                g[1] += 1
        dong = []
        for ten, (so_don_vi, so_dung) in theo_chu_de.items():
            ty_le = so_dung / so_don_vi
            dong.append(
                {
                    "chu_de": ten,
                    "so_don_vi": so_don_vi,
                    "so_dung": so_dung,
                    "ty_le": lam_tron(ty_le, 4),
                    "la_diem_yeu": ty_le < nguong_yeu and so_don_vi >= so_cau_toi_thieu,
                }
            )
        dong.sort(key=lambda d: (d["ty_le"], -d["so_don_vi"], d["chu_de"]))
        ket_qua[kq.ma_hs] = dong
    return ket_qua


def _diem_yeu(
    ket_qua_list: list[KetQuaCham],
    index_theo_de: dict[str, dict],
    nguong_yeu: float,
    so_cau_toi_thieu: int,
    so_diem_yeu_toi_da: int,
) -> dict[str, list[dict]]:
    tat_ca = thong_ke_chu_de_theo_hoc_sinh(
        ket_qua_list, index_theo_de, nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da
    )
    return {
        ma: [d for d in dong if d["la_diem_yeu"]][:so_diem_yeu_toi_da]
        for ma, dong in tat_ca.items()
    }


def hoc_sinh_can_chu_y(
    ket_qua_list: list[KetQuaCham],
    chu_de_theo_hs: dict[str, list[dict]],
    so_diem_yeu_toi_da: int,
) -> list[dict]:
    """Học sinh nhóm 1 có điểm thuộc nhóm thấp nhất của lớp, ít nhất 3 em mỗi lớp.

    Nhóm thấp nhất của lớp là max(3, 10% số học sinh) em điểm thấp nhất; em đồng điểm ở
    ngưỡng thì lấy hết. Mỗi em kèm tối đa so_diem_yeu_toi_da điểm yếu lấy từ ChuDe của chính
    em; không có thì ghi "chưa đủ căn cứ".
    """
    theo_lop: dict[str, list[KetQuaCham]] = {}
    for kq in ket_qua_list:
        theo_lop.setdefault(kq.lop or "", []).append(kq)
    ket_qua: list[dict] = []
    for lop in sorted(theo_lop):
        hs = theo_lop[lop]
        k = max(3, math.ceil(0.1 * len(hs)))
        diem_sap = sorted(kq.diem for kq in hs)
        nguong = diem_sap[min(k, len(hs)) - 1]
        nhom_1 = sorted((kq for kq in hs if kq.nhom == 1), key=lambda kq: (kq.diem, kq.ma_hs))
        chon = [kq for kq in nhom_1 if kq.diem <= nguong]
        if len(chon) < 3:
            chon = nhom_1[:3]
        for kq in chon:
            yeu = [d["chu_de"] for d in chu_de_theo_hs.get(kq.ma_hs, []) if d["la_diem_yeu"]][
                :so_diem_yeu_toi_da
            ]
            ket_qua.append(
                {
                    "ma_hs": kq.ma_hs,
                    "lop": kq.lop,
                    "diem": kq.diem,
                    "diem_yeu": yeu,
                    "ghi_chu": "" if yeu else "chưa đủ căn cứ",
                }
            )
    return ket_qua


def phan_tich_ket_qua(
    ma_bai: str,
    ket_qua_list: list[KetQuaCham],
    don_vis: list[DonVi],
    cau_hinh: dict,
) -> PhanTichBai:
    """Phân tích một bài theo đặc tả mục 6. Trả dữ liệu thuần, không ghi file."""
    if not ket_qua_list:
        return PhanTichBai(ma_bai=ma_bai, canh_bao=["Chưa có kết quả học sinh nào cho bài này."])
    index_theo_de: dict[str, dict] = {}
    for dv in don_vis:
        index_theo_de.setdefault(dv.ma_de, {})[dv.khoa] = dv
    nhom = chia_nhom_de_xuat(ket_qua_list, don_vis, cau_hinh)
    ten_nhom = [t.strip() for t in str(cau_hinh.get("ten_nhom", "")).split("|") if t.strip()]
    nguong_yeu = float(str(cau_hinh.get("nguong_yeu", "0.5")).replace(",", "."))
    so_cau_toi_thieu = int(float(str(cau_hinh.get("so_cau_toi_thieu", "2")).replace(",", ".")))
    so_diem_yeu_toi_da = int(float(str(cau_hinh.get("so_diem_yeu_toi_da", "3")).replace(",", ".")))

    canh_bao: list[str] = []
    thieu_chu_de = sorted(
        {
            f"{dv.phan}.{dv.cau}"
            for dv in don_vis
            if not chuan_hoa_chuoi(dv.chu_de) and not chuan_hoa_chuoi(dv.noi_dung)
        }
    )
    if thieu_chu_de:
        canh_bao.append(
            "Một số đơn vị chưa có chủ đề và nội dung, tạm gom theo phần.câu: " + ", ".join(thieu_chu_de[:10])
        )
    thieu_muc_do = sorted({dv.phan for dv in don_vis if not chuan_hoa_chuoi(dv.muc_do)})
    if thieu_muc_do:
        canh_bao.append(
            "Một số đơn vị chưa gán mức độ nên không vào phân tích theo mức độ: phần " + ", ".join(thieu_muc_do)
        )

    theo_chu_de = _theo_chu_de(ket_qua_list, index_theo_de)
    diem_nghen = [d for d in theo_chu_de if d["ty_le_dung"] is not None and d["ty_le_dung"] < nguong_yeu]
    return PhanTichBai(
        ma_bai=ma_bai,
        tong_quan=_tong_quan(ket_qua_list, nhom, ten_nhom),
        theo_lop=_theo_lop(ket_qua_list, nhom, ten_nhom),
        theo_phan=_theo_phan(ket_qua_list, index_theo_de),
        theo_cau=_theo_cau(ket_qua_list, index_theo_de),
        theo_chu_de=theo_chu_de,
        theo_muc_do=_theo_muc_do(ket_qua_list, index_theo_de),
        diem_nghen=diem_nghen,
        phuong_an_nhieu=_phuong_an_nhieu(ket_qua_list, index_theo_de),
        diem_yeu=_diem_yeu(ket_qua_list, index_theo_de, nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da),
        canh_bao=canh_bao,
    )


def sap_cau(cau: str) -> tuple[int, str]:
    """Khóa sắp xếp nhãn câu: '10' sau '9', '1a' sau '1'."""
    so = "".join(ch for ch in cau if ch.isdigit())
    return (int(so) if so else 0, cau)


def day_tra_loi(kq: KetQuaCham, don_vis: list[DonVi], ma_de: str) -> list[tuple[str, str]]:
    """Theo từng phần: dãy 'câu: trả lời/đáp án', đánh dấu câu sai. Dùng cho phiếu cá nhân."""
    theo_phan: dict[str, list[DonVi]] = {}
    for dv in don_vis:
        if dv.ma_de != ma_de:
            continue
        theo_phan.setdefault(dv.phan, []).append(dv)
    ket_qua = []
    for phan in sorted(theo_phan):
        ds = sorted(theo_phan[phan], key=lambda dv: sap_cau(dv.cau))
        phan_doan = []
        for dv in ds:
            tra_loi = chuan_hoa_chuoi(kq.tra_loi.get(dv.khoa, "")) or "–"
            dap_an = chuan_hoa_chuoi(dv.dap_an) or "–"
            d = kq.dung.get(dv.khoa)
            if d == 1:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an}")
            elif d == 0:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an} ✗")
            else:
                phan_doan.append(f"{dv.cau}: {tra_loi}/{dap_an} (trống)")
        ket_qua.append((phan, ", ".join(phan_doan)))
    return ket_qua

# ===== core/progress.py ======================================================
def _bai_theo_ngay(bai_list: list[dict]) -> list[dict]:
    """Sắp bài theo ngày; bài không có ngày xuống cuối, giữ thứ tự gốc."""
    co_ngay = [b for b in bai_list if chuan_hoa_chuoi(b.get("ngay"))]
    khong_ngay = [b for b in bai_list if not chuan_hoa_chuoi(b.get("ngay"))]
    co_ngay.sort(key=lambda b: chuan_hoa_chuoi(b["ngay"]))
    return co_ngay + khong_ngay


def tinh_tien_bo(
    ket_qua_theo_bai: dict[str, list[KetQuaCham]],
    bai_list: list[dict],
    diem_yeu_theo_bai: dict[str, dict[str, list[dict]]] | None = None,
    can_thiep_list: list[dict] | None = None,
    ma_hs: str | None = None,
    lop: str | None = None,
) -> dict:
    """Tiến bộ của một em, một lớp hoặc cả sổ.

    ket_qua_theo_bai: {ma_bai: [KetQuaCham]}; bai_list: dòng BaiKiemTra.
    """
    bai_sap_xep = _bai_theo_ngay(bai_list)
    ma_bai_theo_thu_tu = [b["ma_bai"] for b in bai_sap_xep]
    diem_yeu_theo_bai = diem_yeu_theo_bai or {}
    can_thiep_list = can_thiep_list or []

    # Học sinh cần xét
    tat_ca: dict[str, dict] = {}
    for ma_bai in ma_bai_theo_thu_tu:
        for kq in ket_qua_theo_bai.get(ma_bai, []):
            if ma_hs and kq.ma_hs != ma_hs:
                continue
            if lop and kq.lop != lop:
                continue
            tat_ca.setdefault(kq.ma_hs, {"ma_hs": kq.ma_hs, "lop": kq.lop, "diem": {}, "nhom": {}})
            tat_ca[kq.ma_hs]["diem"][ma_bai] = kq.diem

    hoc_sinh = []
    for ma in sorted(tat_ca):
        hs = tat_ca[ma]
        diem = hs["diem"]
        cac_bai_co = [b for b in ma_bai_theo_thu_tu if b in diem]
        chenh_lech = []
        for truoc, sau in pairwise(cac_bai_co):
            chenh_lech.append({"tu_bai": truoc, "den_bai": sau, "chenh_lech": lam_tron(diem[sau] - diem[truoc], 2)})
        if not chenh_lech:
            xu_huong = "chua-du-du-lieu"
        else:
            cuoi = chenh_lech[-1]["chenh_lech"]
            if abs(cuoi) < 0.5:
                xu_huong = "on-dinh"
            elif cuoi > 0:
                xu_huong = "tang"
            else:
                xu_huong = "giam"
        diem_yeu_con = []
        for ma_bai in cac_bai_co:
            yeu = diem_yeu_theo_bai.get(ma_bai, {}).get(ma, [])
            diem_yeu_con.append({"ma_bai": ma_bai, "chu_de": [d["chu_de"] for d in yeu]})
        hoc_sinh.append(
            {
                "ma_hs": ma,
                "lop": hs["lop"],
                "diem_theo_bai": {b: diem[b] for b in cac_bai_co},
                "chenh_lech": chenh_lech,
                "xu_huong": xu_huong,
                "diem_yeu_con": diem_yeu_con,
            }
        )

    # Bảng chuyển nhóm giữa hai bài liên tiếp
    chuyen_nhom = []
    for truoc, sau in pairwise(ma_bai_theo_thu_tu):
        nhom_truoc = {kq.ma_hs: kq for kq in ket_qua_theo_bai.get(truoc, [])}
        nhom_sau = {kq.ma_hs: kq for kq in ket_qua_theo_bai.get(sau, [])}
        dem: dict[str, int] = {}
        for ma in nhom_truoc.keys() & nhom_sau.keys():
            if ma_hs and ma != ma_hs:
                continue
            if lop and nhom_truoc[ma].lop != lop:
                continue
            a = nhom_truoc[ma].nhom
            b = nhom_sau[ma].nhom
            if a is None or b is None:
                continue
            khoa = f"{a}->{b}"
            dem[khoa] = dem.get(khoa, 0) + 1
        chuyen_nhom.append({"tu_bai": truoc, "den_bai": sau, "so_hoc_sinh": dem})

    # Biện pháp áp dụng giữa hai bài
    bien_phap = []
    for ct in can_thiep_list:
        doi_tuong = chuan_hoa_chuoi(ct.get("doi_tuong"))
        if ma_hs and doi_tuong != ma_hs:
            continue
        if lop and ma_hs and not doi_tuong.startswith("lop:"):
            continue
        bien_phap.append(
            {
                "ngay": ct.get("ngay", ""),
                "ma_bai_can_cu": ct.get("ma_bai_can_cu", ""),
                "doi_tuong": doi_tuong,
                "noi_dung": ct.get("noi_dung", ""),
                "ket_qua_sau": ct.get("ket_qua_sau", ""),
            }
        )

    return {
        "pham_vi": {"ma_hs": ma_hs, "lop": lop},
        "thu_tu_bai": ma_bai_theo_thu_tu,
        "hoc_sinh": hoc_sinh,
        "chuyen_nhom": chuyen_nhom,
        "bien_phap": bien_phap,
    }


def so_sanh_hai_nhom(
    ket_qua_truoc: list[KetQuaCham],
    ket_qua_sau: list[KetQuaCham],
    lop_thuc_nghiem: list[str],
    lop_doi_chung: list[str],
    don_vis: list[DonVi] | None = None,
    nguong_dat: float = 5.0,
) -> dict:
    """So sánh thực nghiệm và đối chứng trên hai bài trước/sau.

    Chỉ tính học sinh có mặt cả hai bài. Kiểm định t Welch trên ΔX, Cohen's d.
    """
    truoc = {kq.ma_hs: kq for kq in ket_qua_truoc}
    sau = {kq.ma_hs: kq for kq in ket_qua_sau}
    chung = sorted(truoc.keys() & sau.keys())

    def la_nhom(lop: str, ds_lop: list[str]) -> bool:
        return lop in ds_lop

    ket_qua_nhom = {}
    for ten, ds_lop in (("thuc_nghiem", lop_thuc_nghiem), ("doi_chung", lop_doi_chung)):
        ma_list = [ma for ma in chung if la_nhom(truoc[ma].lop, ds_lop)]
        diem_truoc = [truoc[ma].diem for ma in ma_list]
        diem_sau = [sau[ma].diem for ma in ma_list]
        delta = [lam_tron(b - a, 2) for a, b in zip(diem_truoc, diem_sau)]
        so_tien_bo = sum(1 for d in delta if d > 0)
        nhom1_truoc = sum(1 for ma in ma_list if truoc[ma].nhom == 1)
        nhom1_sau = sum(1 for ma in ma_list if sau[ma].nhom == 1)
        dat_truoc = sum(1 for d in diem_truoc if d >= nguong_dat)
        dat_sau = sum(1 for d in diem_sau if d >= nguong_dat)
        n = len(ma_list)
        ket_qua_nhom[ten] = {
            "lop": ds_lop,
            "so_hoc_sinh": n,
            "trung_binh_truoc": lam_tron(trung_binh(diem_truoc), 2) if diem_truoc else None,
            "trung_binh_sau": lam_tron(trung_binh(diem_sau), 2) if diem_sau else None,
            "do_lech_chuan_truoc": lam_tron(do_lech_chuan(diem_truoc), 2) if len(diem_truoc) >= 2 else None,
            "do_lech_chuan_sau": lam_tron(do_lech_chuan(diem_sau), 2) if len(diem_sau) >= 2 else None,
            "delta_x": lam_tron(trung_binh(delta), 2) if delta else None,
            "ty_le_tien_bo": lam_tron(so_tien_bo / n, 4) if n else None,
            "ty_le_nhom1_truoc": lam_tron(nhom1_truoc / n, 4) if n else None,
            "ty_le_nhom1_sau": lam_tron(nhom1_sau / n, 4) if n else None,
            "muc_giam_nhom1": lam_tron((nhom1_truoc - nhom1_sau) / n, 4) if n else None,
            "ty_le_dat_truoc": lam_tron(dat_truoc / n, 4) if n else None,
            "ty_le_dat_sau": lam_tron(dat_sau / n, 4) if n else None,
            "delta": delta,
        }

    tn = ket_qua_nhom["thuc_nghiem"]["delta"]
    dc = ket_qua_nhom["doi_chung"]["delta"]
    kiem_dinh = kiem_dinh_welch(tn, dc)
    d = cohens_d(tn, dc)
    canh_bao = []
    if len(tn) < 5 or len(dc) < 5:
        canh_bao.append(
            f"Chỉ có {len(tn)} học sinh thực nghiệm và {len(dc)} học sinh đối chứng; quá ít để kết luận chắc chắn."
        )
    if kiem_dinh is None:
        giai_thich = "Chưa đủ dữ liệu để so sánh hai nhóm lớp."
    else:
        y_nghia = "có ý nghĩa thống kê" if kiem_dinh["p"] < 0.05 else "chưa đủ ý nghĩa thống kê"
        giai_thich = (
            f"Mức tăng trung bình của lớp thực nghiệm so với đối chứng {y_nghia} "
            f"(p = {lam_tron(kiem_dinh['p'], 3)}); {mo_ta_muc_anh_huong(d)}."
        )

    theo_chu_de = []
    if don_vis:
        index = {}
        for dv in don_vis:
            index.setdefault(dv.ma_de, {})[dv.khoa] = dv
        for ten, ds_lop in (("thuc_nghiem", lop_thuc_nghiem), ("doi_chung", lop_doi_chung)):
            ma_list = [ma for ma in chung if la_nhom(truoc[ma].lop, ds_lop)]
            for nhan, nguon in (("truoc", truoc), ("sau", sau)):
                gom: dict[str, list[int]] = {}
                for ma in ma_list:
                    kq = nguon[ma]
                    for khoa, dd in kq.dung.items():
                        dv = index.get(kq.ma_de, {}).get(khoa)
                        if dv is None:
                            continue
                        chu_de = chuan_hoa_chuoi(dv.chu_de) or chuan_hoa_chuoi(dv.noi_dung) or f"{dv.phan}.{dv.cau}"
                        g = gom.setdefault(chu_de, [0, 0])
                        g[0] += 1
                        if dd == 1:
                            g[1] += 1
                for chu_de, (so_luot, so_dung) in gom.items():
                    theo_chu_de.append(
                        {
                            "nhom_lop": ten,
                            "bai": nhan,
                            "chu_de": chu_de,
                            "ty_le_dung": lam_tron(so_dung / so_luot, 4) if so_luot else None,
                        }
                    )

    return {
        "so_hoc_sinh_chung": len(chung),
        "nhom": ket_qua_nhom,
        "kiem_dinh": {
            "t": lam_tron(kiem_dinh["t"], 3) if kiem_dinh else None,
            "df": lam_tron(kiem_dinh["df"], 2) if kiem_dinh else None,
            "p": lam_tron(kiem_dinh["p"], 4) if kiem_dinh else None,
            "cohens_d": lam_tron(d, 3) if d is not None else None,
            "giai_thich": giai_thich,
        },
        "theo_chu_de": theo_chu_de,
        "canh_bao": canh_bao,
    }


def tong_hop_thoi_gian_theo_cong_viec(dong_list: list[dict]) -> dict:
    """Gom theo cong_viec: trung bình phút trước-ai và co-ai, tỷ lệ tiết kiệm."""
    gom: dict[str, dict[str, list[float]]] = {}
    for dong in dong_list:
        cong_viec = chuan_hoa_chuoi(dong.get("cong_viec"))
        cach_lam = chuan_hoa_chuoi(dong.get("cach_lam"))
        if not cong_viec or cach_lam not in ("truoc-ai", "co-ai"):
            continue
        try:
            so_phut = float(str(dong.get("so_phut", "")).replace(",", "."))
        except ValueError:
            continue
        gom.setdefault(cong_viec, {"truoc-ai": [], "co-ai": []})[cach_lam].append(so_phut)
    ket_qua = []
    for cong_viec in sorted(gom):
        truoc = gom[cong_viec]["truoc-ai"]
        sau = gom[cong_viec]["co-ai"]
        t_truoc = trung_binh(truoc)
        t_sau = trung_binh(sau)
        if t_truoc is None or t_sau is None:
            ty_le = None
            ghi_chu = "chưa đủ dữ liệu"
        elif t_truoc == 0:
            ty_le = None
            ghi_chu = "thời gian trước AI bằng 0, không tính được tỷ lệ"
        else:
            ty_le = lam_tron((t_truoc - t_sau) / t_truoc, 4)
            ghi_chu = ""
        ket_qua.append(
            {
                "cong_viec": cong_viec,
                "so_lan_truoc_ai": len(truoc),
                "so_lan_co_ai": len(sau),
                "trung_binh_truoc_ai": lam_tron(t_truoc, 1) if t_truoc is not None else None,
                "trung_binh_co_ai": lam_tron(t_sau, 1) if t_sau is not None else None,
                "ty_le_tiet_kiem": ty_le,
                "ghi_chu": ghi_chu,
            }
        )
    return {"theo_cong_viec": ket_qua}

# ===== io/xlsx.py ============================================================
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

# ===== io/olm.py =============================================================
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

# ===== io/generic.py =========================================================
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

# ===== io/question_table.py ==================================================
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

# ===== io/registry.py ========================================================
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

# ===== store/templates.py ====================================================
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

# ===== store/workbook.py =====================================================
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

# ===== privacy.py ============================================================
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

# ===== reports/excel.py ======================================================
def _sheet(wb, ten: str, header: list[str], rows: list[list], do_rong: list[int] | None = None):
    ws = wb.create_sheet(ten[:31])
    ws.append(header)
    for j, _ in enumerate(header, start=1):
        ws.cell(row=1, column=j).font = Font(bold=True)
        ws.cell(row=1, column=j).fill = PatternFill("solid", fgColor="DDEBF7")
        ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = (do_rong[j - 1] if do_rong else 16)
    for row in rows:
        ws.append(["" if v is None else v for v in row])
    ws.freeze_panes = "A2"
    return ws


def _luu_excel(wb, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)
    on_dinh_zip(path)


def _so_excel(v):
    return "" if v is None else v


def _nhan_nhom(cau_hinh: dict, ten_nhom: list[str]) -> list[str]:
    return nhan_nhom_co_nguong(cau_hinh, ten_nhom)


def tao_bao_cao_bai_excel(path: str, du_lieu: dict) -> None:
    """Báo cáo một bài: mỗi bảng số một sheet."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    pt = du_lieu["phan_tich"]
    ten_nhom = du_lieu["ten_nhom"]
    cau_hinh = du_lieu["cau_hinh"]
    bai = du_lieu["bai"]

    _sheet(
        wb,
        "TongQuan",
        ["Chỉ số", "Giá trị"],
        [
            ["Mã bài", du_lieu["ma_bai"]],
            ["Tên bài", bai.get("ten")],
            ["Ngày kiểm tra", bai.get("ngay")],
            ["Lớp", bai.get("lop")],
            ["Nguồn", bai.get("nguon")],
            ["Điểm tối đa", bai.get("thang_diem")],
            ["Số học sinh", pt.tong_quan.get("so_hoc_sinh")],
            ["Điểm trung bình", pt.tong_quan.get("trung_binh")],
            ["Độ lệch chuẩn", pt.tong_quan.get("do_lech_chuan")],
            ["Thấp nhất", pt.tong_quan.get("thap_nhat")],
            ["Cao nhất", pt.tong_quan.get("cao_nhat")],
        ],
        [28, 40],
    )
    _sheet(
        wb,
        "TheoLop",
        ["Lớp", "Số HS", "Điểm TB", "Độ lệch chuẩn", "Thấp nhất", "Cao nhất"]
        + [f"Nhóm {k}" for k in range(1, len(ten_nhom) + 1)],
        [
            [d["lop"], d["so_hoc_sinh"], _so_excel(d["trung_binh"]), _so_excel(d["do_lech_chuan"]), d["thap_nhat"], d["cao_nhat"]]
            + [d["phan_bo_nhom"].get(ten, 0) for ten in ten_nhom]
            for d in pt.theo_lop
        ],
    )
    _sheet(
        wb,
        "TheoPhan",
        ["Phần", "Số đơn vị", "Số đúng", "Tỷ lệ đúng", "Ô bỏ trống", "Điểm TB"],
        [
            [d["ten"], d["so_don_vi"], d["so_dung"], _so_excel(d["ty_le_dung"]), d["so_trong"], _so_excel(d.get("diem_trung_binh"))]
            for d in pt.theo_phan
        ],
    )
    _sheet(
        wb,
        "TheoChuDe",
        ["Chủ đề", "Số đơn vị", "Số đúng", "Tỷ lệ đúng", "Điểm nghẽn"],
        [
            [d["ten"], d["so_don_vi"], d["so_dung"], _so_excel(d["ty_le_dung"]), "có" if d in pt.diem_nghen else ""]
            for d in pt.theo_chu_de
        ],
        [40, 12, 10, 12, 12],
    )
    _sheet(
        wb,
        "TheoMucDo",
        ["Mức độ", "Số đơn vị", "Số đúng", "Tỷ lệ đúng"],
        [[d["ten"], d["so_don_vi"], d["so_dung"], _so_excel(d["ty_le_dung"])] for d in pt.theo_muc_do],
    )
    _sheet(
        wb,
        "DiemNghen",
        ["Chủ đề", "Số đơn vị", "Số đúng", "Tỷ lệ đúng"],
        [[d["ten"], d["so_don_vi"], d["so_dung"], _so_excel(d["ty_le_dung"])] for d in pt.diem_nghen],
        [40, 12, 10, 12],
    )
    _sheet(
        wb,
        "PhuongAnNhieu",
        ["Mã đề", "Câu", "Đáp án", "Phương án sai chọn nhiều nhất", "Số HS", "Tỷ lệ"],
        [
            [d["ma_de"], d["cau"], d["dap_an"], d["phuong_an"], d["so_hs"], _so_excel(d["ty_le"])]
            for d in pt.phuong_an_nhieu
        ],
    )
    nhan = du_lieu.get("nhan_nhom") or _nhan_nhom(cau_hinh, ten_nhom)
    rows = []
    for k, ten in enumerate(ten_nhom, start=1):
        so_em = pt.tong_quan.get("phan_bo_nhom", {}).get(ten, 0)
        ty_le = so_em / pt.tong_quan["so_hoc_sinh"] if pt.tong_quan.get("so_hoc_sinh") else 0
        rows.append([k, cau_hinh.get("mon") or "–", pt.tong_quan.get("so_hoc_sinh"), f"{so_em} ({ty_le * 100:.1f}%)", nhan[k - 1]])
    _sheet(wb, "TongHopNhom", ["TT", "Môn", "Số HS", "Số em (tỷ lệ)", "Nhãn nhóm"], rows, [6, 20, 10, 18, 40])
    _sheet(
        wb,
        "HocSinhCanChuY",
        ["Mã HS", "Lớp", "Điểm", "Điểm yếu", "Ghi chú"],
        [
            [h["ma_hs"], h["lop"], h["diem"], ", ".join(h["diem_yeu"]), h["ghi_chu"]]
            for h in du_lieu.get("hoc_sinh_can_chu_y") or []
        ],
        [12, 10, 8, 50, 20],
    )
    chu_de = du_lieu["chu_de"]
    _sheet(
        wb,
        "HocSinh",
        ["Mã HS", "Lớp", "Điểm", "Nhóm", "Điểm yếu"],
        [
            [
                kq.ma_hs,
                kq.lop,
                kq.diem,
                kq.nhom,
                ", ".join(d["chu_de"] for d in chu_de.get(kq.ma_hs, []) if d["la_diem_yeu"]),
            ]
            for kq in sorted(du_lieu["ket_qua"], key=lambda k: (k.lop, k.ma_hs))
        ],
        [12, 10, 8, 8, 50],
    )
    _luu_excel(wb, path)


def tao_bao_cao_tien_bo_excel(path: str, du_lieu: dict) -> None:
    """Báo cáo tiến bộ: sheet TienBo, ChuyenNhom, BienPhap."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    tb = du_lieu["tien_bo"]
    thu_tu = tb.get("thu_tu_bai") or []
    _sheet(
        wb,
        "TienBo",
        ["Mã HS", "Lớp"] + [f"Điểm {b}" for b in thu_tu] + ["Xu hướng", "Điểm yếu còn lại"],
        [
            [hs["ma_hs"], hs.get("lop") or "–"]
            + [_so_excel((hs.get("diem_theo_bai") or {}).get(b)) for b in thu_tu]
            + [
                hs.get("xu_huong"),
                "; ".join(
                    f"{d['ma_bai']}: " + ", ".join(d["chu_de"])
                    for d in hs.get("diem_yeu_con") or []
                    if d.get("chu_de")
                )
                or "hết",
            ]
            for hs in tb.get("hoc_sinh") or []
        ],
        [12, 10] + [10] * len(thu_tu) + [14, 50],
    )
    _sheet(
        wb,
        "ChuyenNhom",
        ["Từ bài", "Đến bài", "Chuyển nhóm (số em)"],
        [
            [c["tu_bai"], c["den_bai"], ", ".join(f"{k}: {v}" for k, v in sorted(c["so_hoc_sinh"].items()))]
            for c in tb.get("chuyen_nhom") or []
        ],
        [16, 16, 50],
    )
    _sheet(
        wb,
        "BienPhap",
        ["Ngày", "Đối tượng", "Nội dung", "Kết quả sau"],
        [[b.get("ngay"), b.get("doi_tuong"), b.get("noi_dung"), b.get("ket_qua_sau")] for b in tb.get("bien_phap") or []],
        [12, 16, 50, 30],
    )
    _luu_excel(wb, path)


def tao_bao_cao_so_sanh_excel(path: str, du_lieu: dict) -> None:
    """Báo cáo so sánh: sheet ChiSo, KiemDinh, TheoChuDe."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    ss = du_lieu["so_sanh"]
    tn = ss["nhom"]["thuc_nghiem"]
    dc = ss["nhom"]["doi_chung"]
    _sheet(
        wb,
        "ChiSo",
        ["Chỉ số", "Thực nghiệm", "Đối chứng"],
        [
            ["Lớp", ", ".join(tn["lop"]), ", ".join(dc["lop"])],
            ["Số học sinh", tn["so_hoc_sinh"], dc["so_hoc_sinh"]],
            ["Trung bình trước", _so_excel(tn["trung_binh_truoc"]), _so_excel(dc["trung_binh_truoc"])],
            ["Trung bình sau", _so_excel(tn["trung_binh_sau"]), _so_excel(dc["trung_binh_sau"])],
            ["Độ lệch chuẩn trước", _so_excel(tn["do_lech_chuan_truoc"]), _so_excel(dc["do_lech_chuan_truoc"])],
            ["Độ lệch chuẩn sau", _so_excel(tn["do_lech_chuan_sau"]), _so_excel(dc["do_lech_chuan_sau"])],
            ["Mức tăng ΔX", _so_excel(tn["delta_x"]), _so_excel(dc["delta_x"])],
            ["Tỷ lệ tiến bộ", _so_excel(tn["ty_le_tien_bo"]), _so_excel(dc["ty_le_tien_bo"])],
            ["Tỷ lệ nhóm 1 trước", _so_excel(tn["ty_le_nhom1_truoc"]), _so_excel(dc["ty_le_nhom1_truoc"])],
            ["Tỷ lệ nhóm 1 sau", _so_excel(tn["ty_le_nhom1_sau"]), _so_excel(dc["ty_le_nhom1_sau"])],
            ["Mức giảm nhóm 1", _so_excel(tn["muc_giam_nhom1"]), _so_excel(dc["muc_giam_nhom1"])],
            ["Tỷ lệ đạt trước", _so_excel(tn["ty_le_dat_truoc"]), _so_excel(dc["ty_le_dat_truoc"])],
            ["Tỷ lệ đạt sau", _so_excel(tn["ty_le_dat_sau"]), _so_excel(dc["ty_le_dat_sau"])],
        ],
        [28, 20, 20],
    )
    kd = ss["kiem_dinh"]
    _sheet(
        wb,
        "KiemDinh",
        ["Chỉ số", "Giá trị"],
        [
            ["t Welch", _so_excel(kd.get("t"))],
            ["df", _so_excel(kd.get("df"))],
            ["p-value", _so_excel(kd.get("p"))],
            ["Cohen's d", _so_excel(kd.get("cohens_d"))],
            ["Giải thích", kd.get("giai_thich")],
        ],
        [20, 80],
    )
    _sheet(
        wb,
        "TheoChuDe",
        ["Nhóm lớp", "Bài", "Chủ đề", "Tỷ lệ đúng"],
        [[x["nhom_lop"], x["bai"], x["chu_de"], _so_excel(x["ty_le_dung"])] for x in ss.get("theo_chu_de") or []],
        [14, 10, 40, 12],
    )
    _luu_excel(wb, path)


def tao_phieu_ca_nhan_excel(path: str, du_lieu: dict) -> None:
    """Phiếu cá nhân một em dạng Excel: thông tin và dãy trả lời/đáp án từng phần."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    kq = du_lieu["ket_qua"]
    ten_nhom = du_lieu["ten_nhom"]
    nhom = kq.nhom
    ten = ten_nhom[nhom - 1] if nhom and 1 <= nhom <= len(ten_nhom) else "chưa chia nhóm"
    yeu = [x["chu_de"] for x in du_lieu["chu_de"].get(kq.ma_hs, []) if x["la_diem_yeu"]]
    rows = [
        ["Mã HS", kq.ma_hs],
        ["Bài", du_lieu["ma_bai"]],
        ["Lớp", kq.lop],
        ["Điểm", kq.diem],
        ["Nhóm", f"{nhom or '–'} ({ten})"],
        ["Điểm yếu", ", ".join(yeu) if yeu else "không có"],
    ]
    for phan, day in day_tra_loi(kq, du_lieu["don_vis"], kq.ma_de):
        rows.append([f"Phần {phan}", day])
    _sheet(wb, "PhieuCaNhan", ["Mục", "Nội dung"], rows, [14, 100])
    _luu_excel(wb, path)


def tao_bao_cao_thoi_gian_excel(path: str, du_lieu: dict) -> None:
    """Báo cáo thời gian dạng Excel: một sheet ThoiGian."""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    thoi_gian = du_lieu["thoi_gian"]
    _sheet(
        wb,
        "ThoiGian",
        ["Công việc", "Trước AI (phút)", "Có AI (phút)", "Tỷ lệ tiết kiệm", "Ghi chú"],
        [
            [
                dong["cong_viec"],
                _so_excel(dong["trung_binh_truoc_ai"]),
                _so_excel(dong["trung_binh_co_ai"]),
                _so_excel(dong["ty_le_tiet_kiem"]),
                dong["ghi_chu"],
            ]
            for dong in thoi_gian.get("theo_cong_viec") or []
        ],
        [30, 16, 14, 14, 30],
    )
    _luu_excel(wb, path)

# ===== services.py ===========================================================
# --- Đường dẫn -----------------------------------------------------------------------


def _duong_dan(thu_muc_du_lieu: str, p: str | None) -> str | None:
    """Đường dẫn tuyệt đối giữ nguyên; tương đối tính từ thư mục dữ liệu."""
    if p is None:
        return None
    if os.path.isabs(p):
        return p
    return os.path.join(thu_muc_du_lieu, p)


def _so_path(thu_muc_du_lieu: str) -> str:
    return os.path.join(thu_muc_du_lieu, SO_THEO_DOI_FILE)


def _bmd_path(thu_muc_du_lieu: str) -> str:
    return os.path.join(thu_muc_du_lieu, BANG_MA_HOA_FILE)


def _bao_cao_dir(thu_muc_du_lieu: str) -> str:
    return os.path.join(thu_muc_du_lieu, THU_MUC_BAO_CAO)


def _chuoi(v) -> str:
    return "" if v is None else str(v).strip()


def _so(v) -> float | None:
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


def _so_nguyen(v) -> int | None:
    s = _so(v)
    return int(s) if s is not None else None


def _mo_so(thu_muc_du_lieu: str) -> SoTheoDoi:
    return SoTheoDoi(_so_path(thu_muc_du_lieu))


# --- Đọc sổ thành dữ liệu lõi --------------------------------------------------------


def _doc_cau_hinh(so: SoTheoDoi) -> dict[str, str]:
    cau_hinh = dict(THONG_TIN_MAC_DINH)
    cau_hinh.update(so.doc_thong_tin())
    return cau_hinh


def _doc_luat_cham(cau_hinh: dict) -> dict:
    try:
        return json.loads(cau_hinh.get("luat_cham") or "{}")
    except json.JSONDecodeError as exc:
        raise TeacherLoopError(
            f"luat_cham trong sheet ThongTin không phải JSON hợp lệ: {exc}",
            "Sửa luat_cham thành JSON đúng, ví dụ "
            '{"I": {"kieu": "moi_cau", "diem": 0.25}, "II": {"kieu": "dung_sai_4y", "bang_diem": [0, 0.1, 0.25, 0.5, 1.0]}}.',
        )


def _doc_don_vis(so: SoTheoDoi, ma_bai: str | None = None) -> list[DonVi]:
    don_vis = []
    for d in so.doc_sheet(SHEET_CAU_HOI):
        if ma_bai is not None and _chuoi(d.get("ma_bai")) != ma_bai:
            continue
        don_vis.append(
            DonVi(
                ma_de=_chuoi(d.get("ma_de")),
                phan=chuan_hoa_phan(d.get("phan")),
                cau=chuan_hoa_cau(d.get("cau")),
                dap_an=_chuoi(d.get("dap_an")),
                noi_dung=_chuoi(d.get("noi_dung")),
                chu_de=_chuoi(d.get("chu_de")),
                muc_do=_chuoi(d.get("muc_do")),
                yeu_cau_can_dat=_chuoi(d.get("yeu_cau_can_dat")),
                loai_khoi_chan_doan=_chuoi(d.get("loai_khoi_chan_doan")),
            )
        )
    return don_vis


def _doc_ket_qua(so: SoTheoDoi, ma_bai: str) -> list[KetQuaCham]:
    tra_loi: dict[str, dict] = {}
    dung: dict[str, dict] = {}
    for d in so.doc_sheet(SHEET_TRA_LOI):
        if _chuoi(d.get("ma_bai")) != ma_bai:
            continue
        ma = _chuoi(d.get("ma_hs"))
        khoa = (chuan_hoa_phan(d.get("phan")), chuan_hoa_cau(d.get("cau")))
        tra_loi.setdefault(ma, {})[khoa] = _chuoi(d.get("tra_loi"))
        dung.setdefault(ma, {})[khoa] = _so_nguyen(d.get("dung"))
    ket_qua = []
    for d in so.doc_sheet(SHEET_KET_QUA):
        if _chuoi(d.get("ma_bai")) != ma_bai:
            continue
        ma = _chuoi(d.get("ma_hs"))
        diem_phan = {}
        if d.get("diem_phan"):
            try:
                diem_phan = json.loads(str(d["diem_phan"]))
            except json.JSONDecodeError:
                diem_phan = {}
        ket_qua.append(
            KetQuaCham(
                ma_hs=ma,
                lop=_chuoi(d.get("lop")),
                ma_de=_chuoi(d.get("ma_de")),
                diem=_so(d.get("diem")) or 0.0,
                diem_goc=_so(d.get("diem_goc")),
                diem_phan=diem_phan,
                so_dung=_so_nguyen(d.get("so_dung")) or 0,
                so_sai=_so_nguyen(d.get("so_sai")) or 0,
                so_trong=_so_nguyen(d.get("so_trong")) or 0,
                tra_loi=tra_loi.get(ma, {}),
                dung=dung.get(ma, {}),
                nhom_de_xuat=_so_nguyen(d.get("nhom_de_xuat")),
                nhom_gv=_so_nguyen(d.get("nhom_gv")),
                ly_do_nhom=_chuoi(d.get("ly_do_nhom")),
            )
        )
    return ket_qua


def _doc_ket_qua_theo_bai(so: SoTheoDoi) -> dict[str, list[KetQuaCham]]:
    """Đọc sheet TraLoi và KetQua một lần, gom theo mã bài."""
    tra_loi: dict[tuple[str, str], dict] = {}
    dung: dict[tuple[str, str], dict] = {}
    for d in so.doc_sheet(SHEET_TRA_LOI):
        ma_bai = _chuoi(d.get("ma_bai"))
        ma = _chuoi(d.get("ma_hs"))
        khoa = (chuan_hoa_phan(d.get("phan")), chuan_hoa_cau(d.get("cau")))
        tra_loi.setdefault((ma_bai, ma), {})[khoa] = _chuoi(d.get("tra_loi"))
        dung.setdefault((ma_bai, ma), {})[khoa] = _so_nguyen(d.get("dung"))
    ket_qua: dict[str, list[KetQuaCham]] = {}
    for d in so.doc_sheet(SHEET_KET_QUA):
        ma_bai = _chuoi(d.get("ma_bai"))
        ma = _chuoi(d.get("ma_hs"))
        diem_phan = {}
        if d.get("diem_phan"):
            try:
                diem_phan = json.loads(str(d["diem_phan"]))
            except json.JSONDecodeError:
                diem_phan = {}
        ket_qua.setdefault(ma_bai, []).append(
            KetQuaCham(
                ma_hs=ma,
                lop=_chuoi(d.get("lop")),
                ma_de=_chuoi(d.get("ma_de")),
                diem=_so(d.get("diem")) or 0.0,
                diem_goc=_so(d.get("diem_goc")),
                diem_phan=diem_phan,
                so_dung=_so_nguyen(d.get("so_dung")) or 0,
                so_sai=_so_nguyen(d.get("so_sai")) or 0,
                so_trong=_so_nguyen(d.get("so_trong")) or 0,
                tra_loi=tra_loi.get((ma_bai, ma), {}),
                dung=dung.get((ma_bai, ma), {}),
                nhom_de_xuat=_so_nguyen(d.get("nhom_de_xuat")),
                nhom_gv=_so_nguyen(d.get("nhom_gv")),
                ly_do_nhom=_chuoi(d.get("ly_do_nhom")),
            )
        )
    return ket_qua


def _doc_bai(so: SoTheoDoi, ma_bai: str) -> dict:
    for d in so.doc_sheet(SHEET_BAI_KIEM_TRA):
        if _chuoi(d.get("ma_bai")) == ma_bai:
            return d
    raise TeacherLoopError(
        f"Sổ chưa có bài '{ma_bai}'.",
        "Nhập bài trước bằng nhap_bai, hoặc xem danh sách bài bằng so_doc.",
    )


def _doc_chu_de(so: SoTheoDoi, ma_bai: str) -> dict[str, list[dict]]:
    ket_qua: dict[str, list[dict]] = {}
    for d in so.doc_sheet(SHEET_CHU_DE):
        if _chuoi(d.get("ma_bai")) != ma_bai:
            continue
        ket_qua.setdefault(_chuoi(d.get("ma_hs")), []).append(
            {
                "chu_de": _chuoi(d.get("chu_de")),
                "so_don_vi": _so_nguyen(d.get("so_don_vi")) or 0,
                "so_dung": _so_nguyen(d.get("so_dung")) or 0,
                "ty_le": _so(d.get("ty_le")),
                "la_diem_yeu": _so_nguyen(d.get("la_diem_yeu")) == 1,
            }
        )
    return ket_qua


def _ten_nhom(cau_hinh: dict) -> list[str]:
    return [t.strip() for t in str(cau_hinh.get("ten_nhom", "")).split("|") if t.strip()]


# --- Tạo sổ, đọc sổ ----------------------------------------------------------------


def so_tao(
    thu_muc_du_lieu: str,
    cau_hinh: dict | None = None,
    ghi_de: bool = False,
) -> dict:
    """Tạo Sổ theo dõi mới từ mẫu, với cấu hình (môn, năm học, lớp thực nghiệm, lớp đối chứng...)."""
    path = _so_path(thu_muc_du_lieu)
    if os.path.exists(path) and not ghi_de:
        raise TeacherLoopError(
            f"Đã có Sổ theo dõi '{path}'.",
            "Dùng so_doc để xem sổ cũ, hoặc đặt ghi_de=true nếu thật sự muốn tạo lại (mất dữ liệu cũ).",
        )
    os.makedirs(thu_muc_du_lieu, exist_ok=True)
    tao_so_theo_doi(path, cau_hinh)
    so = SoTheoDoi(path)
    so.ghi_nhat_ky("so_tao", "Tạo Sổ theo dõi mới từ mẫu")
    so.luu()
    return {
        "so_theo_doi": path,
        "cau_hinh": _doc_cau_hinh(so),
        "canh_bao": ["Điền môn, năm học, lớp thực nghiệm, lớp đối chứng trong sheet ThongTin trước khi phân tích."],
    }


def so_doc(
    thu_muc_du_lieu: str,
    sheet: str | None = None,
    loc: dict | None = None,
) -> dict:
    """Tóm tắt sổ (cấu hình, các bài, số học sinh, việc còn dở) hoặc đọc một sheet có lọc."""
    so = _mo_so(thu_muc_du_lieu)
    if sheet:
        if sheet not in COT:
            raise TeacherLoopError(
                f"Sổ không có sheet '{sheet}'.",
                "Dùng một trong: " + ", ".join(COT) + ".",
            )
        dong = so.doc_sheet(sheet)
        if loc:
            dong = [
                d
                for d in dong
                if all(_chuoi(d.get(k)) == _chuoi(v) for k, v in loc.items())
            ]
        return {"sheet": sheet, "so_dong": len(dong), "dong": dong}

    cau_hinh = _doc_cau_hinh(so)
    bai_list = so.doc_sheet(SHEET_BAI_KIEM_TRA)
    ket_qua = so.doc_sheet(SHEET_KET_QUA)
    chu_de = so.doc_sheet(SHEET_CHU_DE)
    cau_hoi = so.doc_sheet(SHEET_CAU_HOI)
    can_thiep = so.doc_sheet(SHEET_CAN_THIEP)
    cac_bai = []
    for b in bai_list:
        ma_bai = _chuoi(b.get("ma_bai"))
        so_hs = len({_chuoi(d.get("ma_hs")) for d in ket_qua if _chuoi(d.get("ma_bai")) == ma_bai})
        da_phan_tich = any(_chuoi(d.get("ma_bai")) == ma_bai for d in chu_de)
        cac_bai.append(
            {
                "ma_bai": ma_bai,
                "ten": _chuoi(b.get("ten")),
                "ngay": _chuoi(b.get("ngay")),
                "loai": _chuoi(b.get("loai")),
                "lop": _chuoi(b.get("lop")),
                "so_hoc_sinh": so_hs,
                "da_phan_tich": da_phan_tich,
            }
        )
    viec_con_do = []
    for b in cac_bai:
        if b["so_hoc_sinh"] and not b["da_phan_tich"]:
            viec_con_do.append(f"Bài {b['ma_bai']} đã nhập nhưng chưa phân tích (chạy phan_tich_bai).")
    thieu_chu_de = sum(1 for d in cau_hoi if not _chuoi(d.get("chu_de")))
    thieu_muc_do = sum(1 for d in cau_hoi if not _chuoi(d.get("muc_do")))
    thieu_dap_an = sum(1 for d in cau_hoi if not _chuoi(d.get("dap_an")))
    if thieu_chu_de:
        viec_con_do.append(f"{thieu_chu_de} câu hỏi chưa có chủ đề.")
    if thieu_muc_do:
        viec_con_do.append(f"{thieu_muc_do} câu hỏi chưa có mức độ.")
    if thieu_dap_an:
        viec_con_do.append(f"{thieu_dap_an} câu hỏi chưa có đáp án.")
    chua_nhom = sum(1 for d in ket_qua if not _so_nguyen(d.get("nhom_de_xuat")) and not _so_nguyen(d.get("nhom_gv")))
    if chua_nhom:
        viec_con_do.append(f"{chua_nhom} dòng kết quả chưa có nhóm (chạy phan_tich_bai hoặc chia_nhom).")
    chua_ket_qua = sum(1 for d in can_thiep if not _chuoi(d.get("ket_qua_sau")))
    if chua_ket_qua:
        viec_con_do.append(f"{chua_ket_qua} can thiệp chưa ghi kết quả sau.")
    return {
        "so_theo_doi": _so_path(thu_muc_du_lieu),
        "cau_hinh": {
            k: cau_hinh.get(k)
            for k in (
                "mon",
                "nam_hoc",
                "lop_thuc_nghiem",
                "lop_doi_chung",
                "cach_chia_nhom",
                "ten_nhom",
                "nguong_diem",
                "nguong_dat_muc",
                "nguong_yeu",
            )
        },
        "so_hoc_sinh": len({_chuoi(d.get("ma_hs")) for d in so.doc_sheet(SHEET_HOC_SINH)}),
        "cac_bai": cac_bai,
        "so_cau_hoi": len(cau_hoi),
        "so_can_thiep": len(can_thiep),
        "so_dong_nhat_ky": len(so.doc_sheet(SHEET_NHAT_KY)),
        "viec_con_do": viec_con_do,
    }


# --- Ẩn danh, gắn tên ---------------------------------------------------------------


def _duong_dan_mac_dinh(thu_muc_du_lieu: str, file_vao: str, hau_to: str, thu_muc_con: str) -> str:
    """Mặc định ghi vào thư mục con của thư mục dữ liệu, không ghi cạnh file gốc."""
    goc, duoi = os.path.splitext(os.path.basename(file_vao))
    return os.path.join(thu_muc_du_lieu, thu_muc_con, f"{goc}-{hau_to}{duoi}")


def _trong_thu_muc(path: str, thu_muc: str) -> bool:
    try:
        return os.path.commonpath([os.path.abspath(path), os.path.abspath(thu_muc)]) == os.path.abspath(thu_muc)
    except ValueError:
        return False


def _chep_file_goc(thu_muc_du_lieu: str, vao: str) -> tuple[str, list[str]]:
    """Chép file gốc có tên thật vào goc/ nếu nó đang nằm chỗ khác. Không ghi đè."""
    goc_dir = os.path.join(thu_muc_du_lieu, THU_MUC_GOC)
    if _trong_thu_muc(vao, goc_dir):
        return vao, []
    dich = os.path.join(goc_dir, os.path.basename(vao))
    if os.path.exists(dich):
        return dich, [f"Đã có file cùng tên trong goc/: {dich}. Không chép đè; kiểm tra đó có phải file gốc không."]
    os.makedirs(goc_dir, exist_ok=True)
    shutil.copyfile(vao, dich)
    return dich, []


def an_danh(
    thu_muc_du_lieu: str,
    file_vao: str,
    file_ra: str | None = None,
    file_bang_ma_hoa: str | None = None,
    ten_sheet: str | None = None,
) -> dict:
    """Ẩn danh file kết quả có họ tên: cấp mã HSxxxx, cập nhật Bảng mã hóa, ghi bản đã ẩn danh.

    Chạy trên máy giáo viên. File gốc có tên thật được chép vào goc/; bản đã ẩn danh ghi ra
    an-danh/. Chỉ trả về số đếm, đường dẫn file và cảnh báo.
    """
    vao = _duong_dan(thu_muc_du_lieu, file_vao)
    ra = _duong_dan(thu_muc_du_lieu, file_ra) or _duong_dan_mac_dinh(thu_muc_du_lieu, vao, "an-danh", THU_MUC_AN_DANH)
    bmd = _duong_dan(thu_muc_du_lieu, file_bang_ma_hoa) or _bmd_path(thu_muc_du_lieu)
    du = doc_file_ket_qua(vao, ten_sheet=ten_sheet)
    file_goc, canh_bao = _chep_file_goc(thu_muc_du_lieu, vao)
    ket_qua = an_danh_file(vao, ra, bmd, du.hoc_sinh, ten_sheet=ten_sheet)
    ket_qua["file_goc"] = file_goc
    ket_qua["canh_bao"] = canh_bao + ket_qua.get("canh_bao", [])
    return ket_qua


def gan_ten(
    thu_muc_du_lieu: str,
    file_vao: str,
    file_ra: str | None = None,
    file_bang_ma_hoa: str | None = None,
) -> dict:
    """Thay mã bằng họ tên trong một báo cáo Word hoặc Excel, ghi ra bản để in.

    Chạy trên máy giáo viên. Chỉ trả về số lần thay, đường dẫn file và cảnh báo.
    """
    vao = _duong_dan(thu_muc_du_lieu, file_vao)
    ra = _duong_dan(thu_muc_du_lieu, file_ra) or _duong_dan_mac_dinh(thu_muc_du_lieu, vao, "co-ten", THU_MUC_BAN_IN)
    bmd = _duong_dan(thu_muc_du_lieu, file_bang_ma_hoa) or _bmd_path(thu_muc_du_lieu)
    return gan_ten_file(vao, ra, bmd)


# --- Nhập bài -----------------------------------------------------------------------


def _gan_ma_hs(du, thu_muc_du_lieu: str, file_bang_ma_hoa: str | None) -> None:
    """Điền mã học sinh cho từng dòng: file đã ẩn danh dùng thẳng mã, file có tên thì tra Bảng mã hóa."""
    loai = phan_loai_danh_tinh([bg.ho_ten or bg.ma_hs for bg in du.hoc_sinh])
    if loai == "hon-hop":
        dong_ma = [str(bg.dong) for bg in du.hoc_sinh if la_ma_hs(bg.ho_ten or bg.ma_hs)]
        dong_ten = [str(bg.dong) for bg in du.hoc_sinh if not la_ma_hs(bg.ho_ten or bg.ma_hs)]
        raise TeacherLoopError(
            "File lẫn lộn giữa mã học sinh và họ tên: dòng "
            + ", ".join(dong_ma[:5])
            + " là mã, dòng "
            + ", ".join(dong_ten[:5])
            + " là tên.",
            "Ẩn danh toàn bộ file trước bằng an_danh, hoặc để nguyên họ tên rồi chạy an_danh.",
        )
    if loai == "ma":
        for bg in du.hoc_sinh:
            bg.ma_hs = (bg.ho_ten or bg.ma_hs).upper()
        return
    bmd = _duong_dan(thu_muc_du_lieu, file_bang_ma_hoa) or _bmd_path(thu_muc_du_lieu)
    rows = doc_bang_ma_hoa(bmd)
    if not rows:
        raise TeacherLoopError(
            "File kết quả có họ tên nhưng chưa có Bảng mã hóa.",
            "Chạy an_danh trên file này trước, rồi nhập bản đã ẩn danh.",
        )
    ghep = ghep_hoc_sinh(rows, du.hoc_sinh)
    mo_ho = [str(g["dong"]) for g in ghep if g["mo_ho"]]
    if mo_ho:
        raise TeacherLoopError(
            "Có dòng mơ hồ, không biết ghép với mã nào: dòng " + ", ".join(mo_ho[:20]) + ".",
            "Thêm số báo danh cho các dòng đó trong file hoặc trong Bảng mã hóa, rồi chạy lại.",
        )
    thieu = [str(g["dong"]) for g in ghep if not g["ma_hs"]]
    if thieu:
        raise TeacherLoopError(
            "Có học sinh chưa có mã trong Bảng mã hóa: dòng " + ", ".join(thieu[:20]) + ".",
            "Chạy an_danh trên file này để cấp mã, rồi nhập bản đã ẩn danh.",
        )
    for bg, g in zip(du.hoc_sinh, ghep):
        bg.ma_hs = g["ma_hs"]


def nhap_bai(
    thu_muc_du_lieu: str,
    file_ket_qua: str,
    ma_bai: str | None = None,
    ten_bai: str | None = None,
    ngay: str | None = None,
    loai: str | None = None,
    lop: str | None = None,
    file_bang_cau_hoi: str | None = None,
    file_bang_ma_hoa: str | None = None,
    nguon: str | None = None,
    ten_sheet: str | None = None,
    kieu_gia_tri: str = "tu_dong",
) -> dict:
    """Nhập một bài vào sổ: đọc file kết quả, chấm điểm, tự kiểm với điểm gốc, suy đáp án.

    File kết quả đã ẩn danh (mã HSxxxx) hoặc có họ tên kèm Bảng mã hóa.
    """
    so = _mo_so(thu_muc_du_lieu)
    cau_hinh = _doc_cau_hinh(so)
    luat_cham = _doc_luat_cham(cau_hinh)
    vao = _duong_dan(thu_muc_du_lieu, file_ket_qua)
    ma_bai = ma_bai or os.path.splitext(os.path.basename(vao))[0]
    canh_bao: list[str] = []

    don_vis: list[DonVi] = []
    if file_bang_cau_hoi:
        don_vis, cb = doc_bang_cau_hoi(_duong_dan(thu_muc_du_lieu, file_bang_cau_hoi))
        canh_bao += cb
    else:
        don_vis = _doc_don_vis(so, ma_bai)

    du = doc_file_ket_qua(
        vao, ten_sheet=ten_sheet, don_vis_tham_khao=don_vis or None, kieu_gia_tri=kieu_gia_tri
    )
    canh_bao += du.canh_bao
    _gan_ma_hs(du, thu_muc_du_lieu, file_bang_ma_hoa)

    # Bổ sung đơn vị có trong file kết quả mà bảng câu hỏi chưa có.
    co = {(dv.ma_de, dv.phan, dv.cau) for dv in don_vis}
    for bg in du.hoc_sinh:
        for khoa in du.don_vi_hop_le.get(bg.ma_de, set()):
            if (bg.ma_de, khoa[0], khoa[1]) not in co:
                don_vis.append(DonVi(ma_de=bg.ma_de, phan=khoa[0], cau=khoa[1]))
                co.add((bg.ma_de, khoa[0], khoa[1]))
    if not don_vis:
        raise TeacherLoopError(
            "Không có câu hỏi nào để chấm.",
            "Đưa bảng câu hỏi, hoặc dùng file kết quả có cột câu.",
        )

    dap_an_suy, cb = suy_dap_an(du.hoc_sinh, don_vis)
    for dv in don_vis:
        if dv.khoa in dap_an_suy and not dv.dap_an:
            dv.dap_an = dap_an_suy[dv.khoa]
    canh_bao += cb

    kq_list: list[KetQuaCham] = []
    for bg in du.hoc_sinh:
        dv = [d for d in don_vis if d.ma_de == bg.ma_de]
        if not dv:
            raise TeacherLoopError(
                f"Học sinh mã đề '{bg.ma_de}' nhưng không có câu hỏi nào của mã đề này.",
                "Bổ sung mã đề đó vào bảng câu hỏi, hoặc kiểm tra cột Mã đề trong file kết quả.",
            )
        hop_le = du.don_vi_hop_le.get(bg.ma_de)
        if bg.diem_truc_tiep:
            kq = cham_diem_truc_tiep(bg, dv, hop_le)
        else:
            kq = cham_diem(bg, dv, luat_cham, hop_le)
        kq_list.append(kq)

    lech = tu_kiem(kq_list)
    if lech:
        raise TeacherLoopError(
            f"Chấm lại lệch điểm gốc ở {len(lech)} học sinh: "
            + ", ".join(f"{d['ma_hs']} ({d['diem_tinh']} so với {d['diem_goc']})" for d in lech[:10])
            + ".",
            "Kiểm tra luật chấm trong sheet ThongTin có đúng đề không, hoặc dữ liệu có sai không. "
            "Không tự sửa điểm gốc.",
        )

    # Ghi sổ
    lop_list = sorted({bg.lop for bg in du.hoc_sinh if bg.lop})
    if any(bg.diem_truc_tiep for bg in du.hoc_sinh):
        thang_diem = max((bg.diem_goc or 0) for bg in du.hoc_sinh) or max(kq.diem for kq in kq_list)
    else:
        thang_diem = diem_toi_da(don_vis, luat_cham)
    so.ghi_dong(
        SHEET_BAI_KIEM_TRA,
        {
            "ma_bai": ma_bai,
            "ten": ten_bai or ma_bai,
            "ngay": ngay or "",
            "loai": loai or "khac",
            "lop": lop or ", ".join(lop_list),
            "thang_diem": thang_diem,
            "nguon": nguon or os.path.basename(vao),
            "ghi_chu": "",
        },
    )
    so.ghi_nhieu(
        SHEET_HOC_SINH,
        [{"ma_hs": bg.ma_hs, "lop": bg.lop, "ghi_chu": ""} for bg in du.hoc_sinh],
    )

    if file_bang_cau_hoi:
        so.xoa_theo(SHEET_CAU_HOI, lambda d: _chuoi(d.get("ma_bai")) == ma_bai)
    so.ghi_nhieu(
        SHEET_CAU_HOI,
        [
            {
                "ma_bai": ma_bai,
                "ma_de": dv.ma_de,
                "phan": dv.phan,
                "cau": dv.cau,
                "dap_an": dv.dap_an,
                "noi_dung": dv.noi_dung,
                "chu_de": dv.chu_de,
                "muc_do": dv.muc_do,
                "yeu_cau_can_dat": dv.yeu_cau_can_dat,
                "loai_khoi_chan_doan": dv.loai_khoi_chan_doan,
            }
            for dv in don_vis
        ],
    )

    so.xoa_theo(SHEET_TRA_LOI, lambda d: _chuoi(d.get("ma_bai")) == ma_bai)
    dong_tra_loi = []
    for bg, kq in zip(du.hoc_sinh, kq_list):
        hop_le = du.don_vi_hop_le.get(bg.ma_de, set())
        for dv in don_vis:
            if dv.ma_de != bg.ma_de or dv.khoa not in hop_le:
                continue
            dong_tra_loi.append(
                {
                    "ma_bai": ma_bai,
                    "ma_hs": bg.ma_hs,
                    "ma_de": bg.ma_de,
                    "phan": dv.phan,
                    "cau": dv.cau,
                    "tra_loi": kq.tra_loi.get(dv.khoa, ""),
                    "dung": kq.dung.get(dv.khoa),
                }
            )
    so.ghi_hang_loat(SHEET_TRA_LOI, dong_tra_loi)

    nhom_gv_cu = {
        _chuoi(d.get("ma_hs")): d.get("nhom_gv")
        for d in so.doc_sheet(SHEET_KET_QUA)
        if _chuoi(d.get("ma_bai")) == ma_bai and _so_nguyen(d.get("nhom_gv"))
    }
    so.xoa_theo(SHEET_KET_QUA, lambda d: _chuoi(d.get("ma_bai")) == ma_bai)
    so.ghi_hang_loat(
        SHEET_KET_QUA,
        [
            {
                "ma_bai": ma_bai,
                "ma_hs": kq.ma_hs,
                "lop": kq.lop,
                "ma_de": kq.ma_de,
                "diem": kq.diem,
                "diem_goc": kq.diem_goc,
                "diem_phan": json.dumps(kq.diem_phan, ensure_ascii=False, sort_keys=True),
                "so_dung": kq.so_dung,
                "so_sai": kq.so_sai,
                "so_trong": kq.so_trong,
                "nhom_de_xuat": None,
                "ly_do_nhom": "",
                "nhom_gv": nhom_gv_cu.get(kq.ma_hs),
            }
            for kq in kq_list
        ],
    )
    so.xoa_theo(SHEET_CHU_DE, lambda d: _chuoi(d.get("ma_bai")) == ma_bai)
    so.ghi_nhat_ky(
        "nhap_bai",
        f"Bài {ma_bai}: {len(kq_list)} học sinh, {len(don_vis)} đơn vị, "
        f"{len(dap_an_suy)} đáp án suy được, khớp điểm gốc {len(kq_list)}/{len(kq_list)}",
    )
    so.luu()
    return {
        "ma_bai": ma_bai,
        "so_hoc_sinh": len(kq_list),
        "so_don_vi": len(don_vis),
        "so_dap_an_suy": len(dap_an_suy),
        "khop_diem_goc": f"{len(kq_list)}/{len(kq_list)}",
        "diem_trung_binh": round(sum(kq.diem for kq in kq_list) / len(kq_list), 2),
        "thang_diem": thang_diem,
        "canh_bao": canh_bao,
    }


def kiem_bang_cau_hoi(thu_muc_du_lieu: str, ma_bai: str | None = None) -> dict:
    """Liệt kê câu còn thiếu nội dung, chủ đề, mức độ, đáp án."""
    so = _mo_so(thu_muc_du_lieu)
    thieu = []
    for d in so.doc_sheet(SHEET_CAU_HOI):
        if ma_bai is not None and _chuoi(d.get("ma_bai")) != ma_bai:
            continue
        thieu_o = [
            ten
            for ten, cot in (("nội dung", "noi_dung"), ("chủ đề", "chu_de"), ("mức độ", "muc_do"), ("đáp án", "dap_an"))
            if not _chuoi(d.get(cot))
        ]
        if thieu_o:
            thieu.append(
                {
                    "ma_bai": _chuoi(d.get("ma_bai")),
                    "ma_de": _chuoi(d.get("ma_de")),
                    "phan": _chuoi(d.get("phan")),
                    "cau": _chuoi(d.get("cau")),
                    "thieu": thieu_o,
                }
            )
    return {
        "so_cau_thieu": len(thieu),
        "cau_thieu": thieu[:200],
        "canh_bao": ["Điền vào bảng câu hỏi rồi chạy cap_nhat_bang_cau_hoi."] if thieu else [],
    }


def cap_nhat_bang_cau_hoi(
    thu_muc_du_lieu: str,
    file_bang_cau_hoi: str,
    ma_bai: str | None = None,
) -> dict:
    """Ghi bảng câu hỏi đã điền vào sổ (sheet CauHoi)."""
    so = _mo_so(thu_muc_du_lieu)
    if ma_bai is None:
        bai_list = so.doc_sheet(SHEET_BAI_KIEM_TRA)
        if len(bai_list) != 1:
            raise TeacherLoopError(
                "Cần chỉ rõ ma_bai vì sổ có " + str(len(bai_list)) + " bài.",
                "Thêm tham số ma_bai, hoặc nhập bài trước bằng nhap_bai.",
            )
        ma_bai = _chuoi(bai_list[0].get("ma_bai"))
    don_vis, canh_bao = doc_bang_cau_hoi(_duong_dan(thu_muc_du_lieu, file_bang_cau_hoi))
    so.ghi_nhieu(
        SHEET_CAU_HOI,
        [
            {
                "ma_bai": ma_bai,
                "ma_de": dv.ma_de,
                "phan": dv.phan,
                "cau": dv.cau,
                "dap_an": dv.dap_an,
                "noi_dung": dv.noi_dung,
                "chu_de": dv.chu_de,
                "muc_do": dv.muc_do,
                "yeu_cau_can_dat": dv.yeu_cau_can_dat,
                "loai_khoi_chan_doan": dv.loai_khoi_chan_doan,
            }
            for dv in don_vis
        ],
    )
    so.ghi_nhat_ky("cap_nhat_bang_cau_hoi", f"Bài {ma_bai}: cập nhật {len(don_vis)} câu hỏi")
    so.luu()
    return {"ma_bai": ma_bai, "so_cau": len(don_vis), "canh_bao": canh_bao}


# --- Phân tích, chia nhóm -----------------------------------------------------------


def _index_theo_de(don_vis: list[DonVi]) -> dict[str, dict]:
    index: dict[str, dict] = {}
    for dv in don_vis:
        index.setdefault(dv.ma_de, {})[dv.khoa] = dv
    return index


def _tham_so_phan_tich(cau_hinh: dict) -> tuple[float, int, int]:
    return (
        float(str(cau_hinh.get("nguong_yeu", "0.5")).replace(",", ".")),
        int(float(str(cau_hinh.get("so_cau_toi_thieu", "2")).replace(",", "."))),
        int(float(str(cau_hinh.get("so_diem_yeu_toi_da", "3")).replace(",", "."))),
    )


def _tom_tat_phan_tich(
    pt,
    kq_list: list[KetQuaCham],
    chu_de: dict[str, list[dict]],
    nhan_nhom: list[str],
    can_chu_y: list[dict],
) -> dict:
    hoc_sinh = []
    for kq in kq_list:
        yeu = [d["chu_de"] for d in chu_de.get(kq.ma_hs, []) if d["la_diem_yeu"]]
        hoc_sinh.append(
            {
                "ma_hs": kq.ma_hs,
                "lop": kq.lop,
                "diem": kq.diem,
                "nhom": kq.nhom,
                "diem_yeu": yeu,
            }
        )
    return {
        "ma_bai": pt.ma_bai,
        "tong_quan": pt.tong_quan,
        "theo_lop": pt.theo_lop,
        "theo_phan": pt.theo_phan,
        "theo_chu_de": pt.theo_chu_de,
        "theo_muc_do": pt.theo_muc_do,
        "diem_nghen": pt.diem_nghen,
        "phuong_an_nhieu": pt.phuong_an_nhieu[:20],
        "nhan_nhom": nhan_nhom,
        "hoc_sinh_can_chu_y": can_chu_y,
        "hoc_sinh": hoc_sinh,
        "canh_bao": pt.canh_bao,
    }


def phan_tich_bai(thu_muc_du_lieu: str, ma_bai: str) -> dict:
    """Phân tích một bài: tổng quan, theo lớp/phần/câu/chủ đề/mức độ, điểm nghẽn, điểm yếu.

    Ghi ChuDe và các cột nhóm của KetQua (nhom_de_xuat, ly_do_nhom).
    """
    so = _mo_so(thu_muc_du_lieu)
    cau_hinh = _doc_cau_hinh(so)
    don_vis = _doc_don_vis(so, ma_bai)
    if not don_vis:
        raise TeacherLoopError(
            f"Bài '{ma_bai}' chưa có câu hỏi trong sổ.",
            "Nhập bài bằng nhap_bai kèm bảng câu hỏi, hoặc chạy cap_nhat_bang_cau_hoi.",
        )
    kq_list = _doc_ket_qua(so, ma_bai)
    if not kq_list:
        raise TeacherLoopError(
            f"Bài '{ma_bai}' chưa có kết quả học sinh trong sổ.",
            "Nhập bài bằng nhap_bai trước.",
        )
    pt = phan_tich_ket_qua(ma_bai, kq_list, don_vis, cau_hinh)
    nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da = _tham_so_phan_tich(cau_hinh)
    chu_de = thong_ke_chu_de_theo_hoc_sinh(
        kq_list, _index_theo_de(don_vis), nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da
    )
    so.xoa_theo(SHEET_CHU_DE, lambda d: _chuoi(d.get("ma_bai")) == ma_bai)
    so.ghi_hang_loat(
        SHEET_CHU_DE,
        [
            {
                "ma_bai": ma_bai,
                "ma_hs": ma,
                "chu_de": d["chu_de"],
                "so_don_vi": d["so_don_vi"],
                "so_dung": d["so_dung"],
                "ty_le": d["ty_le"],
                "la_diem_yeu": 1 if d["la_diem_yeu"] else 0,
            }
            for ma, dong in chu_de.items()
            for d in dong
        ],
    )
    nhom = chia_nhom_de_xuat(kq_list, don_vis, cau_hinh)
    for ma, g in nhom.items():
        so.ghi_dong(
            SHEET_KET_QUA,
            {"ma_bai": ma_bai, "ma_hs": ma, "nhom_de_xuat": g["nhom"], "ly_do_nhom": g["ly_do"]},
        )
    for kq in kq_list:
        kq.nhom_de_xuat = nhom.get(kq.ma_hs, {}).get("nhom")
    nhan_nhom = nhan_nhom_co_nguong(cau_hinh, _ten_nhom(cau_hinh))
    can_chu_y = hoc_sinh_can_chu_y(kq_list, chu_de, so_diem_yeu_toi_da)
    so.ghi_nhat_ky(
        "phan_tich_bai",
        f"Bài {ma_bai}: {len(kq_list)} học sinh, {len(pt.diem_nghen)} chủ đề điểm nghẽn, chia {len(_ten_nhom(cau_hinh))} nhóm",
    )
    so.luu()
    return _tom_tat_phan_tich(pt, kq_list, chu_de, nhan_nhom, can_chu_y)


def chia_nhom(thu_muc_du_lieu: str, ma_bai: str) -> dict:
    """Chia nhóm một bài theo cấu hình hiện tại; không xóa nhom_gv đã có."""
    so = _mo_so(thu_muc_du_lieu)
    cau_hinh = _doc_cau_hinh(so)
    don_vis = _doc_don_vis(so, ma_bai)
    kq_list = _doc_ket_qua(so, ma_bai)
    if not kq_list:
        raise TeacherLoopError(
            f"Bài '{ma_bai}' chưa có kết quả học sinh trong sổ.",
            "Nhập bài bằng nhap_bai trước.",
        )
    nhom = chia_nhom_de_xuat(kq_list, don_vis, cau_hinh)
    for ma, g in nhom.items():
        so.ghi_dong(
            SHEET_KET_QUA,
            {"ma_bai": ma_bai, "ma_hs": ma, "nhom_de_xuat": g["nhom"], "ly_do_nhom": g["ly_do"]},
        )
    ten_nhom = _ten_nhom(cau_hinh)
    phan_bo = {ten: 0 for ten in ten_nhom}
    for g in nhom.values():
        if 1 <= g["nhom"] <= len(ten_nhom):
            phan_bo[ten_nhom[g["nhom"] - 1]] += 1
    so.ghi_nhat_ky("chia_nhom", f"Bài {ma_bai}: chia lại {len(nhom)} học sinh theo cách {cau_hinh.get('cach_chia_nhom')}")
    so.luu()
    return {
        "ma_bai": ma_bai,
        "cach_chia_nhom": cau_hinh.get("cach_chia_nhom"),
        "ten_nhom": ten_nhom,
        "nhan_nhom": nhan_nhom_co_nguong(cau_hinh, ten_nhom),
        "phan_bo_nhom": phan_bo,
        "so_hoc_sinh": len(nhom),
    }


# --- Quyết định, can thiệp ----------------------------------------------------------


def ghi_quyet_dinh(
    thu_muc_du_lieu: str,
    ma_bai: str | None = None,
    ma_hs: str | None = None,
    nhom_gv: int | None = None,
    noi_dung: str | None = None,
    doi_tuong: str | None = None,
    hoc_lieu: str | None = None,
    ngay: str | None = None,
    nguoi_quyet_dinh: str | None = None,
    ghi_chu: str | None = None,
) -> dict:
    """Ghi quyết định của giáo viên: nhóm cho học sinh, biện pháp, ghi chú; thêm NhatKy."""
    so = _mo_so(thu_muc_du_lieu)
    so_dong = 0
    if nhom_gv is not None:
        if not ma_bai or not ma_hs:
            raise TeacherLoopError(
                "Ghi nhóm cho giáo viên cần cả ma_bai và ma_hs.",
                "Thêm ma_bai và ma_hs (nhiều mã ngăn bằng dấu phẩy).",
            )
        ma_list = [m.strip().upper() for m in ma_hs.split(",") if m.strip()]
        for ma in ma_list:
            so.ghi_dong(SHEET_KET_QUA, {"ma_bai": ma_bai, "ma_hs": ma, "nhom_gv": nhom_gv})
            so_dong += 1
    if noi_dung:
        so.ghi_dong(
            SHEET_CAN_THIEP,
            {
                "ngay": ngay or "",
                "ma_bai_can_cu": ma_bai or "",
                "doi_tuong": doi_tuong or ma_hs or "",
                "noi_dung": noi_dung,
                "hoc_lieu": hoc_lieu or "",
                "nguoi_thuc_hien": nguoi_quyet_dinh or "",
                "ket_qua_sau": "",
                "ghi_chu": ghi_chu or "",
            },
        )
        so_dong += 1
    if so_dong == 0:
        raise TeacherLoopError(
            "Chưa có quyết định nào để ghi.",
            "Đưa nhom_gv (kèm ma_bai, ma_hs) hoặc noi_dung biện pháp.",
        )
    chi_tiet = f"Bài {ma_bai or '-'}: {so_dong} quyết định" + (
        f", nhóm {nhom_gv}" if nhom_gv is not None else ""
    )
    if ghi_chu:
        chi_tiet += f". Ghi chú: {ghi_chu}"
    so.ghi_nhat_ky("ghi_quyet_dinh", chi_tiet, nguoi_quyet_dinh or "")
    so.luu()
    return {"so_dong_da_ghi": so_dong, "ma_bai": ma_bai, "nhom_gv": nhom_gv}


def ghi_can_thiep(
    thu_muc_du_lieu: str,
    doi_tuong: str,
    noi_dung: str = "",
    ngay: str | None = None,
    ma_bai_can_cu: str | None = None,
    hoc_lieu: str | None = None,
    nguoi_thuc_hien: str | None = None,
    ket_qua_sau: str | None = None,
    ghi_chu: str | None = None,
    cap_nhat: bool = False,
) -> dict:
    """Thêm một dòng CanThiep, hoặc cập nhật kết quả sau của dòng gần nhất khi cap_nhat=true."""
    if not cap_nhat and not noi_dung:
        raise TeacherLoopError(
            "Chưa có nội dung biện pháp.",
            "Thêm noi_dung, hoặc dùng cap_nhat để chỉ cập nhật kết quả sau.",
        )
    so = _mo_so(thu_muc_du_lieu)
    if cap_nhat:
        so_dong = so.cap_nhat_dong(
            SHEET_CAN_THIEP,
            lambda d: _chuoi(d.get("doi_tuong")) == doi_tuong
            and (not ma_bai_can_cu or _chuoi(d.get("ma_bai_can_cu")) == ma_bai_can_cu),
            {"ket_qua_sau": ket_qua_sau or "", "ghi_chu": ghi_chu} if ghi_chu else {"ket_qua_sau": ket_qua_sau or ""},
        )
        if not so_dong:
            raise TeacherLoopError(
                f"Không thấy dòng CanThiep nào của đối tượng '{doi_tuong}' để cập nhật.",
                "Kiểm tra doi_tuong trong sheet CanThiep bằng so_doc, hoặc bỏ cap_nhat để thêm dòng mới.",
            )
        so.ghi_nhat_ky("ghi_can_thiep", f"Cập nhật kết quả sau cho {doi_tuong}: {ket_qua_sau or ''}")
        so.luu()
        return {"doi_tuong": doi_tuong, "so_can_thiep": len(so.doc_sheet(SHEET_CAN_THIEP)), "cap_nhat": True}
    so.ghi_dong(
        SHEET_CAN_THIEP,
        {
            "ngay": ngay or "",
            "ma_bai_can_cu": ma_bai_can_cu or "",
            "doi_tuong": doi_tuong,
            "noi_dung": noi_dung,
            "hoc_lieu": hoc_lieu or "",
            "nguoi_thuc_hien": nguoi_thuc_hien or "",
            "ket_qua_sau": ket_qua_sau or "",
            "ghi_chu": ghi_chu or "",
        },
    )
    so.ghi_nhat_ky("ghi_can_thiep", f"Can thiệp cho {doi_tuong}: {noi_dung[:80]}")
    so.luu()
    return {"doi_tuong": doi_tuong, "so_can_thiep": len(so.doc_sheet(SHEET_CAN_THIEP))}


# --- Tiến bộ, so sánh, thời gian ----------------------------------------------------


def _diem_yeu_theo_bai(so: SoTheoDoi) -> dict[str, dict[str, list[dict]]]:
    ket_qua: dict[str, dict[str, list[dict]]] = {}
    for d in so.doc_sheet(SHEET_CHU_DE):
        if _so_nguyen(d.get("la_diem_yeu")) != 1:
            continue
        ket_qua.setdefault(_chuoi(d.get("ma_bai")), {}).setdefault(_chuoi(d.get("ma_hs")), []).append(
            {"chu_de": _chuoi(d.get("chu_de")), "ty_le": _so(d.get("ty_le"))}
        )
    return ket_qua


def _tinh_tien_bo(so: SoTheoDoi, ma_hs: str | None = None, lop: str | None = None) -> dict:
    bai_list = so.doc_sheet(SHEET_BAI_KIEM_TRA)
    return tien_bo_core(
        _doc_ket_qua_theo_bai(so),
        bai_list,
        diem_yeu_theo_bai=_diem_yeu_theo_bai(so),
        can_thiep_list=so.doc_sheet(SHEET_CAN_THIEP),
        ma_hs=ma_hs.upper() if ma_hs else None,
        lop=lop,
    )


def tien_bo(thu_muc_du_lieu: str, ma_hs: str | None = None, lop: str | None = None) -> dict:
    """Tiến bộ của một học sinh, một lớp, hoặc cả sổ: chênh lệch điểm, nhóm, điểm yếu còn lại."""
    so = _mo_so(thu_muc_du_lieu)
    ket_qua = _tinh_tien_bo(so, ma_hs=ma_hs, lop=lop)
    so.ghi_nhat_ky("tien_bo", f"Xem tiến bộ: {ma_hs or lop or 'cả sổ'}")
    so.luu()
    return ket_qua


def _tinh_so_sanh(so: SoTheoDoi, ma_bai_truoc: str, ma_bai_sau: str, cau_hinh: dict) -> dict:
    lop_tn = [t.strip() for t in str(cau_hinh.get("lop_thuc_nghiem", "")).split(",") if t.strip()]
    lop_dc = [t.strip() for t in str(cau_hinh.get("lop_doi_chung", "")).split(",") if t.strip()]
    if not lop_tn or not lop_dc:
        raise TeacherLoopError(
            "Chưa khai báo lớp thực nghiệm và lớp đối chứng trong sheet ThongTin.",
            "Điền lop_thuc_nghiem và lop_doi_chung, nhiều lớp ngăn bằng dấu phẩy.",
        )
    theo_bai = _doc_ket_qua_theo_bai(so)
    kq_truoc = theo_bai.get(ma_bai_truoc, [])
    kq_sau = theo_bai.get(ma_bai_sau, [])
    if not kq_truoc or not kq_sau:
        raise TeacherLoopError(
            "Một trong hai bài chưa có kết quả trong sổ.",
            "Nhập cả hai bài bằng nhap_bai trước khi so sánh.",
        )
    don_vis = _doc_don_vis(so, ma_bai_truoc)
    if not don_vis:
        don_vis = _doc_don_vis(so, ma_bai_sau)
    return so_sanh_hai_nhom(kq_truoc, kq_sau, lop_tn, lop_dc, don_vis=don_vis)


def so_sanh_lop(
    thu_muc_du_lieu: str,
    ma_bai_truoc: str,
    ma_bai_sau: str,
) -> dict:
    """So sánh lớp thực nghiệm và đối chứng trên hai bài trước/sau: ΔX, kiểm định t Welch, Cohen's d."""
    so = _mo_so(thu_muc_du_lieu)
    ket_qua = _tinh_so_sanh(so, ma_bai_truoc, ma_bai_sau, _doc_cau_hinh(so))
    so.ghi_nhat_ky("so_sanh_lop", f"So sánh {ma_bai_truoc} và {ma_bai_sau}: {ket_qua['so_hoc_sinh_chung']} học sinh chung")
    so.luu()
    return ket_qua


def ghi_thoi_gian(
    thu_muc_du_lieu: str,
    cong_viec: str,
    cach_lam: str,
    so_phut: float,
    ngay: str | None = None,
    ghi_chu: str | None = None,
) -> dict:
    """Ghi một dòng ThoiGian: công việc làm trước khi có AI hay khi có AI, mất bao nhiêu phút."""
    if cach_lam not in ("truoc-ai", "co-ai"):
        raise TeacherLoopError(
            f"cach_lam '{cach_lam}' không hợp lệ.",
            "Dùng 'truoc-ai' hoặc 'co-ai'.",
        )
    so = _mo_so(thu_muc_du_lieu)
    so.ghi_dong(
        SHEET_THOI_GIAN,
        {"ngay": ngay or "", "cong_viec": cong_viec, "cach_lam": cach_lam, "so_phut": so_phut, "ghi_chu": ghi_chu or ""},
    )
    so.ghi_nhat_ky("ghi_thoi_gian", f"{cong_viec}: {cach_lam} {so_phut} phút")
    so.luu()
    return {"cong_viec": cong_viec, "cach_lam": cach_lam, "so_phut": so_phut}


def tong_hop_thoi_gian(thu_muc_du_lieu: str) -> dict:
    """Tổng hợp thời gian theo công việc: trung bình trước-ai, co-ai, tỷ lệ tiết kiệm."""
    so = _mo_so(thu_muc_du_lieu)
    return tong_hop_thoi_gian_theo_cong_viec(so.doc_sheet(SHEET_THOI_GIAN))


# --- Xuất báo cáo -------------------------------------------------------------------


def _bao_cao_word():
    """Nạp module báo cáo Word; bản bundle một file không có python-docx nên báo lỗi rõ."""
    try:
        raise ImportError("Bản bundle một file không có python-docx")
    except ImportError as exc:
        raise TeacherLoopError(
            "Bản bundle một file không xuất được Word (thiếu python-docx).",
            "Dùng định dạng excel, hoặc chạy lệnh teacher-loop trong repo có python-docx.",
        ) from exc
    return word


def _du_lieu_bao_cao_bai(so: SoTheoDoi, ma_bai: str, cau_hinh: dict, van_ban: dict | None) -> dict:
    don_vis = _doc_don_vis(so, ma_bai)
    kq_list = _doc_ket_qua(so, ma_bai)
    if not don_vis or not kq_list:
        raise TeacherLoopError(
            f"Bài '{ma_bai}' chưa đủ dữ liệu để xuất báo cáo.",
            "Nhập bài bằng nhap_bai và chạy phan_tich_bai trước.",
        )
    pt = phan_tich_ket_qua(ma_bai, kq_list, don_vis, cau_hinh)
    nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da = _tham_so_phan_tich(cau_hinh)
    chu_de = thong_ke_chu_de_theo_hoc_sinh(
        kq_list, _index_theo_de(don_vis), nguong_yeu, so_cau_toi_thieu, so_diem_yeu_toi_da
    )
    lech = tu_kiem(kq_list)
    return {
        "ma_bai": ma_bai,
        "bai": _doc_bai(so, ma_bai),
        "cau_hinh": cau_hinh,
        "ten_nhom": _ten_nhom(cau_hinh),
        "nhan_nhom": nhan_nhom_co_nguong(cau_hinh, _ten_nhom(cau_hinh)),
        "hoc_sinh_can_chu_y": hoc_sinh_can_chu_y(kq_list, chu_de, so_diem_yeu_toi_da),
        "phan_tich": pt,
        "ket_qua": kq_list,
        "don_vis": don_vis,
        "chu_de": chu_de,
        "van_ban": van_ban or {},
        "khop_diem_goc": f"{len(kq_list) - len(lech)}/{len(kq_list)}",
    }


def _duong_dan_bao_cao(
    thu_muc_du_lieu: str, loai: str, ten: str, dinh_dang: str, duong_dan_ra: str | None
) -> str:
    if duong_dan_ra:
        return _duong_dan(thu_muc_du_lieu, duong_dan_ra)
    import datetime as _dt

    duoi = ".docx" if dinh_dang == "word" else ".xlsx"
    ten_file = f"{loai}-{ten}-{_dt.datetime.now().strftime('%Y-%m-%d')}{duoi}"
    return os.path.join(_bao_cao_dir(thu_muc_du_lieu), ten_file)


def xuat_bao_cao(
    thu_muc_du_lieu: str,
    loai: str = "bai",
    ma_bai: str | None = None,
    ma_hs: str | None = None,
    ma_bai_truoc: str | None = None,
    ma_bai_sau: str | None = None,
    dinh_dang: str = "word",
    duong_dan_ra: str | None = None,
    van_ban: dict | None = None,
) -> dict:
    """Xuất báo cáo Word hoặc Excel: một bài, tiến bộ, so sánh, phiếu cá nhân.

    van_ban: {"ket_luan": ..., "nhan_xet": ..., "de_xuat": ...} do agent viết; không có thì để trống kèm dòng nhắc.
    """
    if dinh_dang not in ("word", "excel"):
        raise TeacherLoopError(
            f"Định dạng '{dinh_dang}' không hỗ trợ.",
            "Dùng 'word' hoặc 'excel'.",
        )
    if loai not in ("bai", "tien_bo", "so_sanh", "phieu_ca_nhan", "thoi_gian"):
        raise TeacherLoopError(
            f"Loại báo cáo '{loai}' không hỗ trợ.",
            "Dùng một trong: bai, tien_bo, so_sanh, phieu_ca_nhan, thoi_gian.",
        )
    so = _mo_so(thu_muc_du_lieu)
    cau_hinh = _doc_cau_hinh(so)
    ten_nhom = _ten_nhom(cau_hinh)

    if loai == "bai":
        if not ma_bai:
            raise TeacherLoopError("Báo cáo một bài cần ma_bai.", "Thêm tham số ma_bai.")
        du_lieu = _du_lieu_bao_cao_bai(so, ma_bai, cau_hinh, van_ban)
        path = _duong_dan_bao_cao(thu_muc_du_lieu, "bao-cao-bai", ma_bai, dinh_dang, duong_dan_ra)
        if dinh_dang == "word":
            _bao_cao_word().tao_bao_cao_bai(path, du_lieu)
        else:
            tao_bao_cao_bai_excel(path, du_lieu)
        tom_tat = {
            "so_hoc_sinh": du_lieu["phan_tich"].tong_quan.get("so_hoc_sinh"),
            "diem_trung_binh": du_lieu["phan_tich"].tong_quan.get("trung_binh"),
            "phan_bo_nhom": du_lieu["phan_tich"].tong_quan.get("phan_bo_nhom"),
            "diem_nghen_3_thap_nhat": [d["ten"] for d in du_lieu["phan_tich"].diem_nghen[:3]],
            "so_chu_de_diem_nghen": len(du_lieu["phan_tich"].diem_nghen),
        }
    elif loai == "phieu_ca_nhan":
        if not ma_bai or not ma_hs:
            raise TeacherLoopError(
                "Phiếu cá nhân cần ma_bai và ma_hs.",
                "Thêm tham số ma_bai và ma_hs.",
            )
        du_lieu = _du_lieu_bao_cao_bai(so, ma_bai, cau_hinh, van_ban)
        kq = next((k for k in du_lieu["ket_qua"] if k.ma_hs == ma_hs.upper()), None)
        if kq is None:
            raise TeacherLoopError(
                f"Bài '{ma_bai}' không có học sinh '{ma_hs}'.",
                "Kiểm tra mã học sinh trong sổ bằng so_doc với sheet KetQua.",
            )
        du_lieu["ket_qua"] = kq
        path = _duong_dan_bao_cao(thu_muc_du_lieu, "phieu-ca-nhan", f"{ma_bai}-{kq.ma_hs}", dinh_dang, duong_dan_ra)
        if dinh_dang == "word":
            _bao_cao_word().tao_phieu_ca_nhan(path, du_lieu)
        else:
            tao_phieu_ca_nhan_excel(path, du_lieu)
        tom_tat = {"ma_hs": kq.ma_hs, "diem": kq.diem, "nhom": kq.nhom}
    elif loai == "tien_bo":
        tb = _tinh_tien_bo(so, ma_hs=ma_hs)
        du_lieu = {"tien_bo": tb, "ten_nhom": ten_nhom, "van_ban": van_ban or {}}
        path = _duong_dan_bao_cao(thu_muc_du_lieu, "tien-bo", ma_hs or "ca-so", dinh_dang, duong_dan_ra)
        if dinh_dang == "word":
            _bao_cao_word().tao_bao_cao_tien_bo(path, du_lieu)
        else:
            tao_bao_cao_tien_bo_excel(path, du_lieu)
        tom_tat = {"so_hoc_sinh": len(tb.get("hoc_sinh") or [])}
    elif loai == "thoi_gian":
        tg = tong_hop_thoi_gian_theo_cong_viec(so.doc_sheet(SHEET_THOI_GIAN))
        du_lieu = {"thoi_gian": tg, "van_ban": van_ban or {}}
        path = _duong_dan_bao_cao(thu_muc_du_lieu, "thoi-gian", "ca-so", dinh_dang, duong_dan_ra)
        if dinh_dang == "word":
            _bao_cao_word().tao_bao_cao_thoi_gian(path, du_lieu)
        else:
            from teacher_loop.reports.excel import tao_bao_cao_thoi_gian_excel

            tao_bao_cao_thoi_gian_excel(path, du_lieu)
        tom_tat = {"so_cong_viec": len(tg.get("theo_cong_viec") or [])}
    else:  # so_sanh
        if not ma_bai_truoc or not ma_bai_sau:
            raise TeacherLoopError(
                "Báo cáo so sánh cần ma_bai_truoc và ma_bai_sau.",
                "Thêm hai tham số mã bài trước và sau.",
            )
        ss = _tinh_so_sanh(so, ma_bai_truoc, ma_bai_sau, cau_hinh)
        du_lieu = {
            "so_sanh": ss,
            "ma_bai_truoc": ma_bai_truoc,
            "ma_bai_sau": ma_bai_sau,
            "van_ban": van_ban or {},
        }
        path = _duong_dan_bao_cao(
            thu_muc_du_lieu, "so-sanh", f"{ma_bai_truoc}-{ma_bai_sau}", dinh_dang, duong_dan_ra
        )
        if dinh_dang == "word":
            _bao_cao_word().tao_bao_cao_so_sanh(path, du_lieu)
        else:
            tao_bao_cao_so_sanh_excel(path, du_lieu)
        tom_tat = {"so_hoc_sinh_chung": ss.get("so_hoc_sinh_chung"), "kiem_dinh": ss.get("kiem_dinh")}

    so.ghi_nhat_ky("xuat_bao_cao", f"Xuất báo cáo {loai} ({dinh_dang}): {os.path.basename(path)}")
    so.luu()
    return {"file": path, "loai": loai, "dinh_dang": dinh_dang, "tom_tat": tom_tat}

# ===== cli.py ================================================================
def _them_thu_muc(p: argparse.ArgumentParser, mac_dinh=".") -> None:
    p.add_argument(
        "-d",
        "--thu-muc-du-lieu",
        default=mac_dinh,
        help="Thư mục dữ liệu của giáo viên (mặc định: thư mục hiện tại).",
    )


def _tao_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="teacher-loop",
        description="AI – Teacher Loop: công cụ tính số liệu, đọc ghi Sổ theo dõi, xuất báo cáo.",
    )
    parser.add_argument("--json", action="store_true", help="In kết quả dạng JSON gọn.")
    _them_thu_muc(parser)
    sub = parser.add_subparsers(dest="lenh", required=True)
    _them_thu_muc_moi_lenh = _them_thu_muc

    p = sub.add_parser("khoi-tao", help="Tạo thư mục dữ liệu cho giáo viên: Sổ theo dõi, Bảng mã hóa, goc/, an-danh/, ban-in/, bao-cao/, AGENTS.md.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("thu_muc", help="Thư mục dữ liệu cần tạo.")
    p.add_argument("--mon", default="", help="Môn học, ví dụ Toán.")
    p.add_argument("--nam-hoc", default="", help="Năm học, ví dụ 2025-2026.")
    p.add_argument("--lop-thuc-nghiem", default="", help="Lớp thực nghiệm, nhiều lớp ngăn bằng dấu phẩy.")
    p.add_argument("--lop-doi-chung", default="", help="Lớp đối chứng, nhiều lớp ngăn bằng dấu phẩy.")

    p = sub.add_parser("cai-skill", help="Chép skill vào thư mục skill cấp người dùng của các agent có trên máy.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--dich", default=None, help="Chỉ chép vào thư mục này thay vì mọi thư mục agent.")

    p = sub.add_parser("dong-goi", help="Sinh lại mọi file tự động: mau/, cong-cu/teacher_loop_bundle.py, llms-full.txt.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--thu-muc-repo", default=None, help="Thư mục repo (mặc định: repo chứa lệnh này).")

    p = sub.add_parser("so-tao", help="Tạo Sổ theo dõi mới từ mẫu, với cấu hình.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--mon", default=None)
    p.add_argument("--nam-hoc", default=None)
    p.add_argument("--lop-thuc-nghiem", default=None)
    p.add_argument("--lop-doi-chung", default=None)
    p.add_argument("--ten-nhom", default=None, help="Các tên nhóm ngăn bằng dấu |.")
    p.add_argument("--nguong-diem", default=None, help="Các ngưỡng điểm ngăn bằng dấu |, ví dụ 4.0|5.5.")
    p.add_argument("--cach-chia-nhom", default=None, choices=["diem", "muc_do"])
    p.add_argument("--ghi-de", action="store_true", help="Tạo lại dù đã có sổ (mất dữ liệu cũ).")

    p = sub.add_parser("so-doc", help="Tóm tắt sổ, hoặc đọc một sheet có lọc.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--sheet", default=None, help="Tên sheet cần đọc, ví dụ KetQua.")
    p.add_argument("--loc", action="append", default=None, metavar="COT=GIA_TRI", help="Lọc theo cột, dùng được nhiều lần.")

    p = sub.add_parser("an-danh", help="Ẩn danh file kết quả có họ tên, cập nhật Bảng mã hóa. Chạy trên máy giáo viên.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("file_vao")
    p.add_argument("--ra", default=None, help="File đã ẩn danh cần ghi (mặc định: an-danh/<tên>-an-danh.xlsx).")
    p.add_argument("--bang-ma-hoa", default=None)
    p.add_argument("--sheet", default=None)

    p = sub.add_parser("gan-ten", help="Thay mã bằng họ tên trong báo cáo Word hoặc Excel. Chạy trên máy giáo viên.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("file_vao")
    p.add_argument("--ra", default=None, help="File để in cần ghi (mặc định: ban-in/<tên>-co-ten).")
    p.add_argument("--bang-ma-hoa", default=None)

    p = sub.add_parser("nhap-bai", help="Nhập một bài vào sổ: đọc file kết quả, chấm điểm, tự kiểm, suy đáp án.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("file_ket_qua")
    p.add_argument("--ma-bai", default=None)
    p.add_argument("--ten", default=None)
    p.add_argument("--ngay", default=None, help="Ngày kiểm tra dạng YYYY-MM-DD.")
    p.add_argument("--loai", default=None, help="khao-sat-dau-vao, kiem-tra-thuong-xuyen, giua-ky, cuoi-ky, sau-can-thiep, khac.")
    p.add_argument("--lop", default=None)
    p.add_argument("--bang-cau-hoi", default=None)
    p.add_argument("--bang-ma-hoa", default=None)
    p.add_argument("--nguon", default=None)
    p.add_argument("--sheet", default=None)
    p.add_argument("--kieu-gia-tri", default="tu_dong", choices=["tu_dong", "dung_sai", "diem", "tra_loi"])

    p = sub.add_parser("kiem-bang-cau-hoi", help="Liệt kê câu còn thiếu nội dung, chủ đề, mức độ, đáp án.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--ma-bai", default=None)

    p = sub.add_parser("cap-nhat-bang-cau-hoi", help="Ghi bảng câu hỏi đã điền vào sổ.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("file_bang_cau_hoi")
    p.add_argument("--ma-bai", default=None)

    p = sub.add_parser("phan-tich-bai", help="Phân tích một bài: điểm nghẽn, điểm yếu, chia nhóm đề xuất.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("ma_bai")

    p = sub.add_parser("chia-nhom", help="Chia nhóm một bài theo cấu hình hiện tại; không xóa nhom_gv.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("ma_bai")

    p = sub.add_parser("ghi-quyet-dinh", help="Ghi quyết định của giáo viên: nhóm, biện pháp, ghi chú.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--ma-bai", default=None)
    p.add_argument("--ma-hs", default=None, help="Một mã hoặc nhiều mã ngăn bằng dấu phẩy.")
    p.add_argument("--nhom-gv", type=int, default=None)
    p.add_argument("--noi-dung", default=None, help="Nội dung biện pháp; có thì thêm một dòng CanThiep.")
    p.add_argument("--doi-tuong", default=None)
    p.add_argument("--hoc-lieu", default=None)
    p.add_argument("--ngay", default=None)
    p.add_argument("--nguoi-quyet-dinh", default=None)
    p.add_argument("--ghi-chu", default=None)

    p = sub.add_parser("ghi-can-thiep", help="Thêm một dòng CanThiep.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--noi-dung", default=None, help="Nội dung biện pháp; bỏ trống khi chỉ cập nhật kết quả sau.")
    p.add_argument("--doi-tuong", required=True, help="Mã học sinh, tên nhóm, hoặc lop:12B3.")
    p.add_argument("--ngay", default=None)
    p.add_argument("--ma-bai-can-cu", default=None)
    p.add_argument("--hoc-lieu", default=None)
    p.add_argument("--nguoi-thuc-hien", default=None)
    p.add_argument("--ket-qua-sau", default=None)
    p.add_argument("--ghi-chu", default=None)
    p.add_argument("--cap-nhat", action="store_true", help="Cập nhật kết quả sau của dòng CanThiep gần nhất thay vì thêm dòng mới.")

    p = sub.add_parser("tien-bo", help="Tiến bộ của một học sinh, một lớp, hoặc cả sổ.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--ma-hs", default=None)
    p.add_argument("--lop", default=None)

    p = sub.add_parser("so-sanh-lop", help="So sánh lớp thực nghiệm và đối chứng trên hai bài trước/sau.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("ma_bai_truoc")
    p.add_argument("ma_bai_sau")

    p = sub.add_parser("ghi-thoi-gian", help="Ghi một dòng ThoiGian: công việc, cách làm, số phút.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--cong-viec", required=True)
    p.add_argument("--cach-lam", required=True, choices=["truoc-ai", "co-ai"])
    p.add_argument("--so-phut", required=True, type=float)
    p.add_argument("--ngay", default=None)
    p.add_argument("--ghi-chu", default=None)

    sub.add_parser("tong-hop-thoi-gian", help="Tổng hợp thời gian theo công việc và tỷ lệ tiết kiệm.")

    p = sub.add_parser("xuat-bao-cao", help="Xuất báo cáo Word hoặc Excel: một bài, tiến bộ, so sánh, phiếu cá nhân.")
    _them_thu_muc(p, argparse.SUPPRESS)
    p.add_argument("--loai", default="bai", choices=["bai", "tien_bo", "so_sanh", "phieu_ca_nhan", "thoi_gian"])
    p.add_argument("--ma-bai", default=None)
    p.add_argument("--ma-hs", default=None)
    p.add_argument("--ma-bai-truoc", default=None)
    p.add_argument("--ma-bai-sau", default=None)
    p.add_argument("--dinh-dang", default="word", choices=["word", "excel"])
    p.add_argument("--ra", default=None, help="Đường dẫn file cần ghi.")
    p.add_argument("--ket-luan", default=None, help="Văn bản kết luận do agent viết.")
    p.add_argument("--de-xuat", default=None, help="Văn bản đề xuất hỗ trợ do agent viết.")
    return parser


def _loc_tu_chuoi(ds: list[str] | None) -> dict | None:
    if not ds:
        return None
    ket_qua = {}
    for item in ds:
        if "=" not in item:
            raise TeacherLoopError(
                f"Bộ lọc '{item}' không đúng dạng COT=GIA_TRI.",
                "Ví dụ: --loc ma_bai=giua-ky-1.",
            )
        k, v = item.split("=", 1)
        ket_qua[k.strip()] = v.strip()
    return ket_qua


def _chay(args) -> dict:
    d = args.thu_muc_du_lieu
    lenh = args.lenh
    if lenh == "khoi-tao":
        from teacher_loop import packaging

        return packaging.khoi_tao(
            args.thu_muc,
            mon=args.mon,
            nam_hoc=args.nam_hoc,
            lop_thuc_nghiem=args.lop_thuc_nghiem,
            lop_doi_chung=args.lop_doi_chung,
        )
    if lenh == "cai-skill":
        from teacher_loop import packaging

        return packaging.cai_skill(dich=args.dich)
    if lenh == "dong-goi":
        from teacher_loop import packaging

        return packaging.dong_goi(thu_muc_repo=args.thu_muc_repo)
    if lenh == "so-tao":
        cau_hinh = {
            k: v
            for k, v in {
                "mon": args.mon,
                "nam_hoc": args.nam_hoc,
                "lop_thuc_nghiem": args.lop_thuc_nghiem,
                "lop_doi_chung": args.lop_doi_chung,
                "ten_nhom": args.ten_nhom,
                "nguong_diem": args.nguong_diem,
                "cach_chia_nhom": args.cach_chia_nhom,
            }.items()
            if v is not None
        }
        return so_tao(d, cau_hinh=cau_hinh, ghi_de=args.ghi_de)
    if lenh == "so-doc":
        return so_doc(d, sheet=args.sheet, loc=_loc_tu_chuoi(args.loc))
    if lenh == "an-danh":
        return an_danh(d, args.file_vao, file_ra=args.ra, file_bang_ma_hoa=args.bang_ma_hoa, ten_sheet=args.sheet)
    if lenh == "gan-ten":
        return gan_ten(d, args.file_vao, file_ra=args.ra, file_bang_ma_hoa=args.bang_ma_hoa)
    if lenh == "nhap-bai":
        return nhap_bai(
            d,
            args.file_ket_qua,
            ma_bai=args.ma_bai,
            ten_bai=args.ten,
            ngay=args.ngay,
            loai=args.loai,
            lop=args.lop,
            file_bang_cau_hoi=args.bang_cau_hoi,
            file_bang_ma_hoa=args.bang_ma_hoa,
            nguon=args.nguon,
            ten_sheet=args.sheet,
            kieu_gia_tri=args.kieu_gia_tri,
        )
    if lenh == "kiem-bang-cau-hoi":
        return kiem_bang_cau_hoi(d, ma_bai=args.ma_bai)
    if lenh == "cap-nhat-bang-cau-hoi":
        return cap_nhat_bang_cau_hoi(d, args.file_bang_cau_hoi, ma_bai=args.ma_bai)
    if lenh == "phan-tich-bai":
        return phan_tich_bai(d, args.ma_bai)
    if lenh == "chia-nhom":
        return chia_nhom(d, args.ma_bai)
    if lenh == "ghi-quyet-dinh":
        return ghi_quyet_dinh(
            d,
            ma_bai=args.ma_bai,
            ma_hs=args.ma_hs,
            nhom_gv=args.nhom_gv,
            noi_dung=args.noi_dung,
            doi_tuong=args.doi_tuong,
            hoc_lieu=args.hoc_lieu,
            ngay=args.ngay,
            nguoi_quyet_dinh=args.nguoi_quyet_dinh,
            ghi_chu=args.ghi_chu,
        )
    if lenh == "ghi-can-thiep":
        return ghi_can_thiep(
            d,
            doi_tuong=args.doi_tuong,
            noi_dung=args.noi_dung or "",
            ngay=args.ngay,
            ma_bai_can_cu=args.ma_bai_can_cu,
            hoc_lieu=args.hoc_lieu,
            nguoi_thuc_hien=args.nguoi_thuc_hien,
            ket_qua_sau=args.ket_qua_sau,
            ghi_chu=args.ghi_chu,
            cap_nhat=args.cap_nhat,
        )
    if lenh == "tien-bo":
        return tien_bo(d, ma_hs=args.ma_hs, lop=args.lop)
    if lenh == "so-sanh-lop":
        return so_sanh_lop(d, args.ma_bai_truoc, args.ma_bai_sau)
    if lenh == "ghi-thoi-gian":
        return ghi_thoi_gian(d, args.cong_viec, args.cach_lam, args.so_phut, ngay=args.ngay, ghi_chu=args.ghi_chu)
    if lenh == "tong-hop-thoi-gian":
        return tong_hop_thoi_gian(d)
    if lenh == "xuat-bao-cao":
        van_ban = {}
        if args.ket_luan:
            van_ban["ket_luan"] = args.ket_luan
        if args.de_xuat:
            van_ban["de_xuat"] = args.de_xuat
        return xuat_bao_cao(
            d,
            loai=args.loai,
            ma_bai=args.ma_bai,
            ma_hs=args.ma_hs,
            ma_bai_truoc=args.ma_bai_truoc,
            ma_bai_sau=args.ma_bai_sau,
            dinh_dang=args.dinh_dang,
            duong_dan_ra=args.ra,
            van_ban=van_ban or None,
        )
    raise TeacherLoopError(f"Lệnh '{lenh}' chưa hỗ trợ.", "Chạy teacher-loop --help để xem danh sách lệnh.")


def _in_gia_tri(kq, thut_le: int = 0) -> None:
    pad = "  " * thut_le
    if isinstance(kq, dict):
        for k, v in kq.items():
            if isinstance(v, (dict, list)):
                print(f"{pad}{k}:")
                _in_gia_tri(v, thut_le + 1)
            else:
                print(f"{pad}{k}: {v}")
    elif isinstance(kq, list):
        for v in kq:
            if isinstance(v, dict):
                print(pad + "- " + ", ".join(f"{k}={x}" for k, x in v.items()))
            else:
                print(f"{pad}- {v}")
    else:
        print(f"{pad}{kq}")


def _in_bang(header: list[str], rows: list[list]) -> None:
    print("  ".join(str(h) for h in header))
    for row in rows:
        print("  ".join("" if v is None else str(v) for v in row))


def _in_dep(lenh: str, kq: dict) -> None:
    if lenh == "so-doc" and "cac_bai" in kq:
        print(f"Sổ theo dõi: {kq['so_theo_doi']}")
        ch = kq.get("cau_hinh") or {}
        print(f"Môn: {ch.get('mon') or '–'} | Năm học: {ch.get('nam_hoc') or '–'} | Số học sinh: {kq.get('so_hoc_sinh')}")
        print(f"Lớp thực nghiệm: {ch.get('lop_thuc_nghiem') or '–'} | Lớp đối chứng: {ch.get('lop_doi_chung') or '–'}")
        print(f"Cách chia nhóm: {ch.get('cach_chia_nhom')} | Nhóm: {ch.get('ten_nhom')} | Ngưỡng điểm: {ch.get('nguong_diem')}")
        print("Các bài:")
        for b in kq["cac_bai"]:
            print(
                f"  - {b['ma_bai']} ({b['ten']}, {b['ngay'] or 'chưa có ngày'}, {b['loai']}): "
                f"{b['so_hoc_sinh']} học sinh, {'đã phân tích' if b['da_phan_tich'] else 'chưa phân tích'}"
            )
        if kq.get("viec_con_do"):
            print("Việc còn dở:")
            for v in kq["viec_con_do"]:
                print(f"  - {v}")
        return
    if lenh == "phan-tich-bai":
        tq = kq.get("tong_quan") or {}
        print(f"Bài {kq.get('ma_bai')}: {tq.get('so_hoc_sinh')} học sinh, điểm trung bình {tq.get('trung_binh')}, "
              f"độ lệch chuẩn {tq.get('do_lech_chuan')}, thấp nhất {tq.get('thap_nhat')}, cao nhất {tq.get('cao_nhat')}")
        print("Phân bố nhóm: " + ", ".join(f"{k}: {v}" for k, v in (tq.get("phan_bo_nhom") or {}).items()))
        print("Theo lớp:")
        _in_bang(["Lớp", "Số HS", "Điểm TB", "Độ lệch chuẩn"], [
            [d["lop"], d["so_hoc_sinh"], d["trung_binh"], d["do_lech_chuan"]] for d in kq.get("theo_lop") or []
        ])
        print("Theo phần:")
        _in_bang(["Phần", "Đơn vị", "Đúng", "Tỷ lệ đúng", "Bỏ trống"], [
            [d["ten"], d["so_don_vi"], d["so_dung"], d["ty_le_dung"], d["so_trong"]] for d in kq.get("theo_phan") or []
        ])
        print("Điểm nghẽn:")
        _in_bang(["Chủ đề", "Đơn vị", "Đúng", "Tỷ lệ đúng"], [
            [d["ten"], d["so_don_vi"], d["so_dung"], d["ty_le_dung"]] for d in kq.get("diem_nghen") or []
        ])
        so_yeu = sum(1 for h in kq.get("hoc_sinh") or [] if h.get("diem_yeu"))
        print(f"Học sinh có điểm yếu: {so_yeu}/{len(kq.get('hoc_sinh') or [])}")
        print("Học sinh cần chú ý (nhóm 1, điểm thuộc nhóm thấp nhất của lớp):")
        _in_bang(["Mã HS", "Lớp", "Điểm", "Điểm yếu"], [
            [h["ma_hs"], h["lop"], h["diem"], ", ".join(h["diem_yeu"]) or h["ghi_chu"]]
            for h in kq.get("hoc_sinh_can_chu_y") or []
        ])
        for cb in kq.get("canh_bao") or []:
            print(f"Cảnh báo: {cb}")
        return
    if lenh == "so-sanh-lop":
        tn = kq["nhom"]["thuc_nghiem"]
        dc = kq["nhom"]["doi_chung"]
        _in_bang(["Chỉ số", "Thực nghiệm", "Đối chứng"], [
            ["Số học sinh", tn["so_hoc_sinh"], dc["so_hoc_sinh"]],
            ["Trung bình trước", tn["trung_binh_truoc"], dc["trung_binh_truoc"]],
            ["Trung bình sau", tn["trung_binh_sau"], dc["trung_binh_sau"]],
            ["Mức tăng ΔX", tn["delta_x"], dc["delta_x"]],
            ["Tỷ lệ tiến bộ", tn["ty_le_tien_bo"], dc["ty_le_tien_bo"]],
            ["Tỷ lệ nhóm 1 trước", tn["ty_le_nhom1_truoc"], dc["ty_le_nhom1_truoc"]],
            ["Tỷ lệ nhóm 1 sau", tn["ty_le_nhom1_sau"], dc["ty_le_nhom1_sau"]],
        ])
        kd = kq["kiem_dinh"]
        print(f"Kiểm định Welch: t = {kd.get('t')}, df = {kd.get('df')}, p = {kd.get('p')}, Cohen's d = {kd.get('cohens_d')}")
        print(kd.get("giai_thich"))
        for cb in kq.get("canh_bao") or []:
            print(f"Cảnh báo: {cb}")
        return
    if lenh == "tien-bo":
        print("Thứ tự bài: " + ", ".join(kq.get("thu_tu_bai") or []))
        _in_bang(["Mã HS", "Lớp", "Điểm theo bài", "Xu hướng"], [
            [h["ma_hs"], h.get("lop"), ", ".join(f"{b}: {d}" for b, d in (h.get("diem_theo_bai") or {}).items()), h.get("xu_huong")]
            for h in kq.get("hoc_sinh") or []
        ])
        return
    if lenh == "tong-hop-thoi-gian":
        _in_bang(["Công việc", "Trước AI (phút)", "Có AI (phút)", "Tỷ lệ tiết kiệm", "Ghi chú"], [
            [d["cong_viec"], d["trung_binh_truoc_ai"], d["trung_binh_co_ai"], d["ty_le_tiet_kiem"], d["ghi_chu"]]
            for d in kq.get("theo_cong_viec") or []
        ])
        return
    if lenh == "kiem-bang-cau-hoi":
        print(f"Số câu còn thiếu: {kq.get('so_cau_thieu')}")
        for d in (kq.get("cau_thieu") or [])[:20]:
            print(f"  - {d['ma_bai']} mã đề {d['ma_de']} phần {d['phan']} câu {d['cau']}: thiếu {', '.join(d['thieu'])}")
        return
    _in_gia_tri(kq)


def dat_utf8() -> None:
    """Đặt stdout/stderr về UTF-8 để in tiếng Việt trên console Windows (cp1252) không lỗi."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    dat_utf8()
    parser = _tao_parser()
    args = parser.parse_args(argv)
    if getattr(args, "thu_muc_du_lieu", None) is None:
        args.thu_muc_du_lieu = "."
    try:
        kq = _chay(args)
    except TeacherLoopError as exc:
        print(exc.thanh_van_ban(), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(kq, ensure_ascii=False, separators=(",", ":"), default=str))
    else:
        _in_dep(args.lenh, kq)
    return 0

if __name__ == "__main__":
    import sys

    sys.exit(main())
