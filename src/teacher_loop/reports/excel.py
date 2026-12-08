"""Báo cáo Excel bằng openpyxl: các bảng số của bản Word, mỗi bảng một sheet."""

from __future__ import annotations

import os

import openpyxl
from openpyxl.styles import Font, PatternFill

from teacher_loop.core.analysis import day_tra_loi
from teacher_loop.core.grouping import nhan_nhom_co_nguong
from teacher_loop.store.templates import on_dinh_zip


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
