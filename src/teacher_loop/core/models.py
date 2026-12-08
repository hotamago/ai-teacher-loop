"""Kiểu dữ liệu thuần của lõi: dataclass, không đọc ghi file, không thư viện ngoài."""

from __future__ import annotations

from dataclasses import dataclass, field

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
