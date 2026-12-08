"""Báo cáo Word bằng python-docx: một bài, tiến bộ, so sánh, phiếu cá nhân."""

from __future__ import annotations

import os

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from teacher_loop.core.analysis import day_tra_loi
from teacher_loop.core.grouping import nhan_nhom_co_nguong


def _moi(path: str) -> docx.Document:
    d = docx.Document()
    style = d.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    return d


def _luu(d: docx.Document, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    d.save(path)


def _tieu_de(d: docx.Document, text: str, cap: int = 1) -> None:
    d.add_heading(text, level=cap)


def _doan(d: docx.Document, text: str, dam: bool = False, nghieng: bool = False) -> None:
    p = d.add_paragraph()
    run = p.add_run(text)
    run.bold = dam
    run.italic = nghieng


def _nhac(d: docx.Document, text: str) -> None:
    p = d.add_paragraph()
    run = p.add_run(text)
    run.italic = True


def _bang(d: docx.Document, header: list[str], rows: list[list], do_rong: list[float] | None = None) -> None:
    t = d.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for j, ten in enumerate(header):
        cell = t.rows[0].cells[j]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(ten))
        run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = "" if v is None else str(v)
    if do_rong:
        for j, w in enumerate(do_rong):
            for row in t.rows:
                row.cells[j].width = docx.shared.Cm(w)


def _so(v, mac_dinh: str = "–") -> str:
    if v is None:
        return mac_dinh
    if isinstance(v, float):
        return f"{v:.2f}".rstrip("0").rstrip(".") if v != int(v) else str(int(v))
    return str(v)


def _ty_le(v) -> str:
    if v is None:
        return "–"
    return f"{v * 100:.1f}%".replace(".", ",")


def _nhan_nhom(cau_hinh: dict, ten_nhom: list[str]) -> list[str]:
    return nhan_nhom_co_nguong(cau_hinh, ten_nhom)


def _mo_ta_luat_cham(cau_hinh: dict) -> str:
    import json

    try:
        luat = json.loads(cau_hinh.get("luat_cham") or "{}")
    except json.JSONDecodeError:
        return "luật chấm trong ThongTin không đọc được"
    phan = []
    for ten, l in luat.items():
        if l.get("kieu") == "moi_cau":
            phan.append(f"phần {ten} {_so(l.get('diem'))} điểm mỗi câu")
        elif l.get("kieu") == "dung_sai_4y":
            phan.append(f"phần {ten} đúng 0/1/2/3/4 ý được " + "/".join(_so(x) for x in l.get("bang_diem", [])))
    return "; ".join(phan) if phan else "chưa khai báo"


def tao_bao_cao_bai(path: str, du_lieu: dict) -> None:
    """Báo cáo một bài theo cấu trúc giáo viên đang dùng, 8 mục."""
    d = _moi(path)
    bai = du_lieu["bai"]
    cau_hinh = du_lieu["cau_hinh"]
    pt = du_lieu["phan_tich"]
    ten_nhom = du_lieu["ten_nhom"]
    van_ban = du_lieu.get("van_ban") or {}
    kq_list = du_lieu["ket_qua"]
    don_vis = du_lieu["don_vis"]
    chu_de = du_lieu["chu_de"]

    tieu_de = d.add_heading(f"Báo cáo phân tích bài kiểm tra: {bai.get('ten') or du_lieu['ma_bai']}", level=0)
    tieu_de.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _doan(
        d,
        f"Môn: {cau_hinh.get('mon') or '–'}  |  Năm học: {cau_hinh.get('nam_hoc') or '–'}  |  "
        f"Mã bài: {du_lieu['ma_bai']}  |  Ngày kiểm tra: {bai.get('ngay') or '–'}  |  "
        f"Lớp: {bai.get('lop') or '–'}  |  Số học sinh: {pt.tong_quan.get('so_hoc_sinh')}",
    )

    _tieu_de(d, "1. Kết luận từ dữ liệu")
    if van_ban.get("ket_luan"):
        _doan(d, van_ban["ket_luan"])
    else:
        _nhac(d, "[Giáo viên điền kết luận, hoặc nhờ AI viết từ số liệu trong báo cáo này.]")

    _tieu_de(d, "2. Nguồn dữ liệu và nguyên tắc đánh giá")
    _doan(d, f"Nguồn dữ liệu: {bai.get('nguon') or '–'}.")
    _doan(d, f"Luật chấm: {_mo_ta_luat_cham(cau_hinh)}. Ô bỏ trống tính là chưa đạt; tổng làm tròn 2 chữ số.")
    _doan(
        d,
        f"Tự kiểm: chấm lại khớp điểm gốc {du_lieu.get('khop_diem_goc', '–')}. "
        f"Điểm tối đa: {_so(bai.get('thang_diem'))}.",
    )
    _doan(
        d,
        f"Ngưỡng: điểm yếu dưới {cau_hinh.get('nguong_yeu')}; "
        f"chia nhóm theo {cau_hinh.get('cach_chia_nhom')}; "
        f"ngưỡng nhóm {cau_hinh.get('nguong_diem')}; ngưỡng đạt mức {cau_hinh.get('nguong_dat_muc')}.",
    )

    _tieu_de(d, "3. Tổng hợp theo lớp và theo phần")
    header = ["Lớp", "Số HS", "Điểm TB", "Độ lệch chuẩn", "Thấp nhất", "Cao nhất"] + [
        f"Nhóm {k}" for k in range(1, len(ten_nhom) + 1)
    ]
    rows = []
    for dong in pt.theo_lop:
        rows.append(
            [dong["lop"], dong["so_hoc_sinh"], _so(dong["trung_binh"]), _so(dong["do_lech_chuan"]),
             _so(dong["thap_nhat"]), _so(dong["cao_nhat"])]
            + [dong["phan_bo_nhom"].get(ten, 0) for ten in ten_nhom]
        )
    _bang(d, header, rows)
    _doan(d, "")
    header = ["Phần", "Số đơn vị", "Số đúng", "Tỷ lệ đúng", "Ô bỏ trống", "Điểm TB"]
    rows = [
        [dong["ten"], dong["so_don_vi"], dong["so_dung"], _ty_le(dong["ty_le_dung"]), dong["so_trong"],
         _so(dong.get("diem_trung_binh"))]
        for dong in pt.theo_phan
    ]
    _bang(d, header, rows)

    _tieu_de(d, "4. Theo chủ đề và mức độ, điểm nghẽn")
    header = ["Chủ đề", "Số đơn vị", "Số đúng", "Tỷ lệ đúng", "Điểm nghẽn"]
    rows = [
        [dong["ten"], dong["so_don_vi"], dong["so_dung"], _ty_le(dong["ty_le_dung"]),
         "có" if dong in pt.diem_nghen else ""]
        for dong in pt.theo_chu_de
    ]
    _bang(d, header, rows)
    _doan(d, "")
    header = ["Mức độ", "Số đơn vị", "Số đúng", "Tỷ lệ đúng"]
    rows = [[dong["ten"], dong["so_don_vi"], dong["so_dung"], _ty_le(dong["ty_le_dung"])] for dong in pt.theo_muc_do]
    _bang(d, header, rows)

    _tieu_de(d, "5. Bảng tổng hợp theo mẫu của trường")
    nhan = du_lieu.get("nhan_nhom") or _nhan_nhom(cau_hinh, ten_nhom)
    header = ["TT", "Môn", "Số HS"] + [f"Nhóm {k + 1}" for k in range(len(ten_nhom))]
    rows = []
    for k, ten in enumerate(ten_nhom, start=1):
        so_em = pt.tong_quan.get("phan_bo_nhom", {}).get(ten, 0)
        ty_le = so_em / pt.tong_quan["so_hoc_sinh"] if pt.tong_quan.get("so_hoc_sinh") else 0
        rows.append([k, cau_hinh.get("mon") or "–", pt.tong_quan.get("so_hoc_sinh"), f"{so_em} ({_ty_le(ty_le)})"])
    _bang(d, header, rows)
    _nhac(d, "Nhãn nhóm: " + "; ".join(f"Nhóm {k + 1}: {nhan[k]}" for k in range(len(nhan))) + ".")

    _tieu_de(d, "6. Phương án sai nhiều nhất theo mã đề và số học sinh")
    if pt.phuong_an_nhieu:
        header = ["Mã đề", "Câu", "Đáp án", "Phương án sai chọn nhiều nhất", "Số HS", "Tỷ lệ"]
        rows = [
            [dong["ma_de"], dong["cau"], dong["dap_an"], dong["phuong_an"], dong["so_hs"], _ty_le(dong["ty_le"])]
            for dong in pt.phuong_an_nhieu
        ]
        _bang(d, header, rows)
    else:
        _nhac(d, "Dữ liệu không có phương án học sinh đã chọn nên không phân tích được phương án nhiễu.")

    _tieu_de(d, "7. Học sinh cần chú ý")
    can_chu_y = du_lieu.get("hoc_sinh_can_chu_y") or []
    if can_chu_y:
        _nhac(
            d,
            "Nhóm 1 có điểm thuộc nhóm thấp nhất của lớp: mỗi lớp lấy 10% số học sinh, ít nhất 3 em. "
            "Điểm yếu lấy từ ChuDe của chính em đó.",
        )
        _bang(
            d,
            ["Mã HS", "Lớp", "Điểm", "Điểm yếu"],
            [[h["ma_hs"], h["lop"], _so(h["diem"]), ", ".join(h["diem_yeu"]) or h["ghi_chu"]] for h in can_chu_y],
        )
    else:
        _nhac(d, "Không có học sinh nào thuộc nhóm 1 ở nhóm điểm thấp nhất của lớp.")

    _tieu_de(d, "8. Đề xuất hỗ trợ theo nhóm")
    if van_ban.get("de_xuat"):
        _doan(d, van_ban["de_xuat"])
    else:
        _nhac(d, "[Giáo viên điền đề xuất hỗ trợ theo nhóm, hoặc nhờ AI viết từ điểm nghẽn và điểm yếu trong báo cáo này.]")

    _tieu_de(d, "9. Phiếu cá nhân từng em")
    _nhac(d, "Ký hiệu: trả lời/đáp án; ✗ là câu sai; (trống) là bỏ trống.")
    for kq in sorted(kq_list, key=lambda k: (k.lop, k.ma_hs)):
        nhom = kq.nhom
        ten = ten_nhom[nhom - 1] if nhom and 1 <= nhom <= len(ten_nhom) else "chưa chia nhóm"
        _tieu_de(d, f"{kq.ma_hs} — Lớp {kq.lop or '–'} — Điểm {_so(kq.diem)} — Nhóm {nhom or '–'} ({ten})", cap=2)
        yeu = [d["chu_de"] for d in chu_de.get(kq.ma_hs, []) if d["la_diem_yeu"]]
        _doan(d, "Điểm yếu: " + (", ".join(yeu) if yeu else "không có chủ đề nào dưới ngưỡng yếu."))
        for phan, day in day_tra_loi(kq, don_vis, kq.ma_de):
            _doan(d, f"Phần {phan}: {day}")

    _luu(d, path)


def tao_bao_cao_tien_bo(path: str, du_lieu: dict) -> None:
    """Báo cáo tiến bộ ngắn: bảng chênh lệch điểm, nhóm qua các bài, điểm yếu còn lại."""
    d = _moi(path)
    tb = du_lieu["tien_bo"]
    ten_nhom = du_lieu["ten_nhom"]
    van_ban = du_lieu.get("van_ban") or {}
    pham_vi = tb.get("pham_vi") or {}
    d.add_heading(
        "Báo cáo tiến bộ: " + (pham_vi.get("ma_hs") or pham_vi.get("lop") or "cả sổ"), level=0
    )
    _doan(d, "Thứ tự bài: " + ", ".join(tb.get("thu_tu_bai") or []) + ".")
    if van_ban.get("ket_luan"):
        _doan(d, van_ban["ket_luan"])
    header = ["Mã HS", "Lớp"] + [f"Điểm {b}" for b in tb.get("thu_tu_bai") or []] + ["Xu hướng", "Điểm yếu còn lại"]
    rows = []
    for hs in tb.get("hoc_sinh") or []:
        diem = hs.get("diem_theo_bai") or {}
        yeu = []
        for dong in hs.get("diem_yeu_con") or []:
            if dong.get("chu_de"):
                yeu.append(f"{dong['ma_bai']}: " + ", ".join(dong["chu_de"]))
        rows.append(
            [hs["ma_hs"], hs.get("lop") or "–"]
            + [_so(diem.get(b)) for b in tb.get("thu_tu_bai") or []]
            + [hs.get("xu_huong"), "; ".join(yeu) if yeu else "hết"]
        )
    _bang(d, header, rows)
    if tb.get("chuyen_nhom"):
        _doan(d, "")
        _doan(d, "Chuyển nhóm giữa hai bài:", dam=True)
        header = ["Từ bài", "Đến bài", "Chuyển nhóm (số em)"]
        rows = [
            [c["tu_bai"], c["den_bai"], ", ".join(f"{k}: {v}" for k, v in sorted(c["so_hoc_sinh"].items()))]
            for c in tb["chuyen_nhom"]
        ]
        _bang(d, header, rows)
    if tb.get("bien_phap"):
        _doan(d, "")
        _doan(d, "Biện pháp áp dụng:", dam=True)
        header = ["Ngày", "Đối tượng", "Nội dung", "Kết quả sau"]
        rows = [[b.get("ngay"), b.get("doi_tuong"), b.get("noi_dung"), b.get("ket_qua_sau")] for b in tb["bien_phap"]]
        _bang(d, header, rows)
    _nhac(d, "Nhóm: " + "; ".join(f"{k + 1}. {t}" for k, t in enumerate(ten_nhom)) + ".")
    _luu(d, path)


def tao_bao_cao_so_sanh(path: str, du_lieu: dict) -> None:
    """Báo cáo so sánh thực nghiệm và đối chứng: bảng chỉ số, kiểm định, giải thích."""
    d = _moi(path)
    ss = du_lieu["so_sanh"]
    van_ban = du_lieu.get("van_ban") or {}
    d.add_heading("Báo cáo so sánh lớp thực nghiệm và đối chứng", level=0)
    _doan(
        d,
        f"Bài trước: {du_lieu.get('ma_bai_truoc')}  |  Bài sau: {du_lieu.get('ma_bai_sau')}  |  "
        f"Học sinh có mặt cả hai bài: {ss.get('so_hoc_sinh_chung')}",
    )
    if van_ban.get("ket_luan"):
        _doan(d, van_ban["ket_luan"])
    header = ["Chỉ số", "Thực nghiệm", "Đối chứng"]
    tn = ss["nhom"]["thuc_nghiem"]
    dc = ss["nhom"]["doi_chung"]
    rows = [
        ["Lớp", ", ".join(tn["lop"]), ", ".join(dc["lop"])],
        ["Số học sinh", tn["so_hoc_sinh"], dc["so_hoc_sinh"]],
        ["Trung bình trước", _so(tn["trung_binh_truoc"]), _so(dc["trung_binh_truoc"])],
        ["Trung bình sau", _so(tn["trung_binh_sau"]), _so(dc["trung_binh_sau"])],
        ["Độ lệch chuẩn trước", _so(tn["do_lech_chuan_truoc"]), _so(dc["do_lech_chuan_truoc"])],
        ["Độ lệch chuẩn sau", _so(tn["do_lech_chuan_sau"]), _so(dc["do_lech_chuan_sau"])],
        ["Mức tăng ΔX", _so(tn["delta_x"]), _so(dc["delta_x"])],
        ["Tỷ lệ tiến bộ", _ty_le(tn["ty_le_tien_bo"]), _ty_le(dc["ty_le_tien_bo"])],
        ["Tỷ lệ nhóm 1 trước", _ty_le(tn["ty_le_nhom1_truoc"]), _ty_le(dc["ty_le_nhom1_truoc"])],
        ["Tỷ lệ nhóm 1 sau", _ty_le(tn["ty_le_nhom1_sau"]), _ty_le(dc["ty_le_nhom1_sau"])],
        ["Mức giảm nhóm 1", _ty_le(tn["muc_giam_nhom1"]), _ty_le(dc["muc_giam_nhom1"])],
        ["Tỷ lệ đạt trước", _ty_le(tn["ty_le_dat_truoc"]), _ty_le(dc["ty_le_dat_truoc"])],
        ["Tỷ lệ đạt sau", _ty_le(tn["ty_le_dat_sau"]), _ty_le(dc["ty_le_dat_sau"])],
    ]
    _bang(d, header, rows)
    kd = ss["kiem_dinh"]
    _doan(d, "")
    _doan(d, "Kiểm định t Welch trên mức tăng ΔX:", dam=True)
    _doan(
        d,
        f"t = {_so(kd.get('t'))}; df = {_so(kd.get('df'))}; p = {_so(kd.get('p'))}; "
        f"Cohen's d = {_so(kd.get('cohens_d'))}.",
    )
    _doan(d, kd.get("giai_thich") or "")
    for cb in ss.get("canh_bao") or []:
        _nhac(d, cb)
    if ss.get("theo_chu_de"):
        _doan(d, "")
        _doan(d, "Tỷ lệ đúng theo chủ đề:", dam=True)
        header = ["Nhóm lớp", "Bài", "Chủ đề", "Tỷ lệ đúng"]
        rows = [[x["nhom_lop"], x["bai"], x["chu_de"], _ty_le(x["ty_le_dung"])] for x in ss["theo_chu_de"]]
        _bang(d, header, rows)
    _luu(d, path)


def tao_phieu_ca_nhan(path: str, du_lieu: dict) -> None:
    """Phiếu cá nhân một em: mã, lớp, điểm, nhóm, điểm yếu, dãy trả lời/đáp án từng phần."""
    d = _moi(path)
    kq = du_lieu["ket_qua"]
    ten_nhom = du_lieu["ten_nhom"]
    chu_de = du_lieu["chu_de"]
    nhom = kq.nhom
    ten = ten_nhom[nhom - 1] if nhom and 1 <= nhom <= len(ten_nhom) else "chưa chia nhóm"
    d.add_heading(f"Phiếu cá nhân: {kq.ma_hs}", level=0)
    _doan(d, f"Bài: {du_lieu['ma_bai']}  |  Lớp: {kq.lop or '–'}  |  Điểm: {_so(kq.diem)}  |  Nhóm {nhom or '–'} ({ten})")
    yeu = [x["chu_de"] for x in chu_de.get(kq.ma_hs, []) if x["la_diem_yeu"]]
    _doan(d, "Điểm yếu: " + (", ".join(yeu) if yeu else "không có chủ đề nào dưới ngưỡng yếu."))
    _nhac(d, "Ký hiệu: trả lời/đáp án; ✗ là câu sai; (trống) là bỏ trống.")
    for phan, day in day_tra_loi(kq, du_lieu["don_vis"], kq.ma_de):
        _doan(d, f"Phần {phan}: {day}")
    _luu(d, path)


def tao_bao_cao_thoi_gian(path: str, du_lieu: dict) -> None:
    """Báo cáo thời gian ngắn: bảng trung bình phút trước-ai, co-ai, tỷ lệ tiết kiệm theo công việc."""
    d = _moi(path)
    thoi_gian = du_lieu["thoi_gian"]
    van_ban = du_lieu.get("van_ban") or {}
    d.add_heading("Báo cáo thời gian tiết kiệm khi dùng AI", level=0)
    if van_ban.get("ket_luan"):
        _doan(d, van_ban["ket_luan"])
    header = ["Công việc", "Trước AI (phút)", "Có AI (phút)", "Tỷ lệ tiết kiệm", "Ghi chú"]
    rows = [
        [
            dong["cong_viec"],
            _so(dong["trung_binh_truoc_ai"]),
            _so(dong["trung_binh_co_ai"]),
            _ty_le(dong["ty_le_tiet_kiem"]),
            dong["ghi_chu"],
        ]
        for dong in thoi_gian.get("theo_cong_viec") or []
    ]
    _bang(d, header, rows)
    _nhac(d, "Tỷ lệ tiết kiệm = (thời gian trước AI − thời gian có AI) / thời gian trước AI.")
    _luu(d, path)
