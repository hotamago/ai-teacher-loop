"""Dịch vụ dùng chung cho lệnh `teacher-loop` và server `teacher-loop-mcp`.

Mỗi hàm nhận thư mục dữ liệu và đường dẫn (tuyệt đối hoặc tương đối với thư mục dữ liệu),
trả về dict gọn để in JSON hoặc tóm tắt tiếng Việt. Không hàm nào trả họ tên, ngày sinh,
số báo danh cho agent.
"""

from __future__ import annotations

import json
import os
import shutil

from teacher_loop.core.analysis import hoc_sinh_can_chu_y
from teacher_loop.core.analysis import phan_tich_ket_qua
from teacher_loop.core.analysis import thong_ke_chu_de_theo_hoc_sinh
from teacher_loop.core.grouping import chia_nhom_de_xuat
from teacher_loop.core.grouping import doc_cau_hinh_nhom
from teacher_loop.core.grouping import nhan_nhom_co_nguong
from teacher_loop.core.models import DonVi, KetQuaCham
from teacher_loop.core.progress import so_sanh_hai_nhom
from teacher_loop.core.progress import tinh_tien_bo as tien_bo_core
from teacher_loop.core.progress import tong_hop_thoi_gian_theo_cong_viec
from teacher_loop.core.scoring import cham_diem, cham_diem_truc_tiep, diem_toi_da, suy_dap_an, tu_kiem
from teacher_loop.core.text import chuan_hoa_cau, chuan_hoa_phan, la_ma_hs, phan_loai_danh_tinh
from teacher_loop.errors import TeacherLoopError
from teacher_loop.io.question_table import doc_bang_cau_hoi
from teacher_loop.io.registry import doc_file_ket_qua
from teacher_loop.privacy import an_danh_file, doc_bang_ma_hoa, gan_ten_file, ghep_hoc_sinh
from teacher_loop.reports.excel import (
    tao_bao_cao_bai_excel,
    tao_bao_cao_so_sanh_excel,
    tao_bao_cao_tien_bo_excel,
    tao_phieu_ca_nhan_excel,
)
from teacher_loop.schema import (
    BANG_MA_HOA_FILE,
    COT,
    SHEET_BAI_KIEM_TRA,
    SHEET_CAN_THIEP,
    SHEET_CAU_HOI,
    SHEET_CHU_DE,
    SHEET_HOC_SINH,
    SHEET_KET_QUA,
    SHEET_NHAT_KY,
    SHEET_THOI_GIAN,
    SHEET_TRA_LOI,
    SO_THEO_DOI_FILE,
    THONG_TIN_MAC_DINH,
    THU_MUC_AN_DANH,
    THU_MUC_BAO_CAO,
    THU_MUC_BAN_IN,
    THU_MUC_GOC,
)
from teacher_loop.store.templates import tao_so_theo_doi
from teacher_loop.store.workbook import SoTheoDoi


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
        from teacher_loop.reports import word  # bundle: thay bằng ImportError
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
