"""Lệnh `teacher-loop` cho agent có shell. Mặc định in tiếng Việt dễ đọc; `--json` in JSON gọn."""

from __future__ import annotations

import argparse
import json
import sys

from teacher_loop.errors import TeacherLoopError
from teacher_loop.services import (
    an_danh,
    cap_nhat_bang_cau_hoi,
    chia_nhom,
    gan_ten,
    ghi_can_thiep,
    ghi_quyet_dinh,
    ghi_thoi_gian,
    kiem_bang_cau_hoi,
    nhap_bai,
    phan_tich_bai,
    so_doc,
    so_sanh_lop,
    so_tao,
    tien_bo,
    tong_hop_thoi_gian,
    xuat_bao_cao,
)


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
    sys.exit(main())
