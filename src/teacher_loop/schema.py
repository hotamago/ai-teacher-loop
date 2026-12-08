"""Tên sheet, tên cột và giá trị hợp lệ của Sổ theo dõi và Bảng mã hóa.

Đây là hợp đồng giữa mã nguồn, mẫu Excel, skill và tài liệu (docs/DAC-TA.md mục 4).
Mã nguồn chỉ dùng hằng số ở đây, không gõ lại tên cột ở nơi khác.
"""

from __future__ import annotations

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
