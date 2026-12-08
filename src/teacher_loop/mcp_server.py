"""Server MCP `teacher-loop-mcp` (stdio): mỗi tool gọi cùng một hàm dịch vụ với lệnh CLI.

Tool trả JSON gọn. Lỗi trả câu tiếng Việt kèm cách sửa. Không tool nào trả họ tên,
ngày sinh hay số báo danh cho agent.
"""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from teacher_loop import services
from teacher_loop.cli import dat_utf8
from teacher_loop.errors import TeacherLoopError

mcp = MCPServer(
    "teacher-loop-mcp",
    version="0.1.0",
    instructions=(
        "Công cụ tính số liệu và đọc ghi Sổ theo dõi của AI – Teacher Loop. "
        "Mọi tham số đường dẫn nhận đường dẫn tuyệt đối hoặc tương đối với thư mục dữ liệu. "
        "Chỉ làm việc với mã học sinh HSxxxx; ẩn danh trước khi phân tích."
    ),
)


def _goi(ham, *args, **kwargs) -> dict:
    try:
        return ham(*args, **kwargs)
    except TeacherLoopError as exc:
        return {"loi": exc.thong_diep, "cach_sua": exc.cach_sua}


@mcp.tool()
def so_tao(
    thu_muc_du_lieu: str,
    mon: str | None = None,
    nam_hoc: str | None = None,
    lop_thuc_nghiem: str | None = None,
    lop_doi_chung: str | None = None,
    ten_nhom: str | None = None,
    nguong_diem: str | None = None,
    cach_chia_nhom: str | None = None,
    ghi_de: bool = False,
) -> dict:
    """Tạo Sổ theo dõi mới từ mẫu, với cấu hình.

    Dùng khi giáo viên chưa có sổ, hoặc muốn tạo sổ mới cho một lớp/môn khác.
    ten_nhom: các tên nhóm ngăn bằng dấu |. nguong_diem: các ngưỡng ngăn bằng dấu |, ví dụ 4.0|5.5.
    cach_chia_nhom: 'diem' hoặc 'muc_do'. ghi_de=true mới ghi đè sổ đã có.
    """
    cau_hinh = {
        k: v
        for k, v in {
            "mon": mon,
            "nam_hoc": nam_hoc,
            "lop_thuc_nghiem": lop_thuc_nghiem,
            "lop_doi_chung": lop_doi_chung,
            "ten_nhom": ten_nhom,
            "nguong_diem": nguong_diem,
            "cach_chia_nhom": cach_chia_nhom,
        }.items()
        if v is not None
    }
    return _goi(services.so_tao, thu_muc_du_lieu, cau_hinh=cau_hinh, ghi_de=ghi_de)


@mcp.tool()
def so_doc(
    thu_muc_du_lieu: str,
    sheet: str | None = None,
    loc: dict | None = None,
) -> dict:
    """Tóm tắt sổ (cấu hình, các bài, số học sinh, việc còn dở) hoặc đọc một sheet có lọc.

    Dùng đầu phiên để biết sổ đang có gì. sheet: tên sheet như KetQua, CauHoi, NhatKy.
    loc: lọc theo cột, ví dụ {"ma_bai": "giua-ky-1"}.
    """
    return _goi(services.so_doc, thu_muc_du_lieu, sheet=sheet, loc=loc)


@mcp.tool()
def an_danh(
    thu_muc_du_lieu: str,
    file_vao: str,
    file_ra: str | None = None,
    file_bang_ma_hoa: str | None = None,
    ten_sheet: str | None = None,
) -> dict:
    """Ẩn danh file kết quả có họ tên: cấp mã HSxxxx, cập nhật Bảng mã hóa, ghi bản đã ẩn danh ra an-danh/.

    Dùng khi giáo viên đưa file có họ tên, ngày sinh, số báo danh. Chạy trên máy giáo viên.
    File gốc có tên thật được chép vào goc/. Chỉ trả về số đếm, đường dẫn file và cảnh báo; không trả họ tên.
    """
    return _goi(
        services.an_danh,
        thu_muc_du_lieu,
        file_vao,
        file_ra=file_ra,
        file_bang_ma_hoa=file_bang_ma_hoa,
        ten_sheet=ten_sheet,
    )


@mcp.tool()
def gan_ten(
    thu_muc_du_lieu: str,
    file_vao: str,
    file_ra: str | None = None,
    file_bang_ma_hoa: str | None = None,
) -> dict:
    """Thay mã bằng họ tên trong một báo cáo Word hoặc Excel, ghi ra bản để in trong ban-in/.

    Dùng sau khi xuất báo cáo, khi giáo viên cần bản có tên để in. Chạy trên máy giáo viên.
    Chỉ trả về số lần thay, đường dẫn file và cảnh báo.
    """
    return _goi(services.gan_ten, thu_muc_du_lieu, file_vao, file_ra=file_ra, file_bang_ma_hoa=file_bang_ma_hoa)


@mcp.tool()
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

    file_ket_qua: file xuất OLM hoặc bảng tổng quát, đã ẩn danh (mã HSxxxx) hoặc có họ tên kèm Bảng mã hóa.
    file_bang_cau_hoi: bảng câu hỏi nếu có. ngay: YYYY-MM-DD. loai: khao-sat-dau-vao, giua-ky, cuoi-ky...
    kieu_gia_tri: tu_dong, dung_sai, diem hoặc tra_loi (khi bảng ghi phương án A/B/C/D).
    """
    return _goi(
        services.nhap_bai,
        thu_muc_du_lieu,
        file_ket_qua,
        ma_bai=ma_bai,
        ten_bai=ten_bai,
        ngay=ngay,
        loai=loai,
        lop=lop,
        file_bang_cau_hoi=file_bang_cau_hoi,
        file_bang_ma_hoa=file_bang_ma_hoa,
        nguon=nguon,
        ten_sheet=ten_sheet,
        kieu_gia_tri=kieu_gia_tri,
    )


@mcp.tool()
def kiem_bang_cau_hoi(thu_muc_du_lieu: str, ma_bai: str | None = None) -> dict:
    """Liệt kê câu còn thiếu nội dung, chủ đề, mức độ, đáp án.

    Dùng trước khi phân tích theo chủ đề, hoặc khi giáo viên hỏi còn thiếu gì trong bảng câu hỏi.
    """
    return _goi(services.kiem_bang_cau_hoi, thu_muc_du_lieu, ma_bai=ma_bai)


@mcp.tool()
def cap_nhat_bang_cau_hoi(
    thu_muc_du_lieu: str,
    file_bang_cau_hoi: str,
    ma_bai: str | None = None,
) -> dict:
    """Ghi bảng câu hỏi đã điền vào sổ (sheet CauHoi).

    Dùng sau khi giáo viên điền chủ đề, mức độ, đáp án vào file bảng câu hỏi.
    """
    return _goi(services.cap_nhat_bang_cau_hoi, thu_muc_du_lieu, file_bang_cau_hoi, ma_bai=ma_bai)


@mcp.tool()
def phan_tich_bai(thu_muc_du_lieu: str, ma_bai: str) -> dict:
    """Phân tích một bài: tổng quan, theo lớp/phần/câu/chủ đề/mức độ, điểm nghẽn, điểm yếu từng em, học sinh cần chú ý.

    Ghi ChuDe và nhóm đề xuất (nhom_de_xuat, ly_do_nhom) vào sổ để giáo viên kiểm chứng.
    """
    return _goi(services.phan_tich_bai, thu_muc_du_lieu, ma_bai)


@mcp.tool()
def chia_nhom(thu_muc_du_lieu: str, ma_bai: str) -> dict:
    """Chia nhóm một bài theo cấu hình hiện tại; không xóa nhom_gv đã có.

    Dùng khi giáo viên đổi số nhóm, ngưỡng điểm hoặc cách chia nhóm trong sheet ThongTin.
    """
    return _goi(services.chia_nhom, thu_muc_du_lieu, ma_bai)


@mcp.tool()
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
    """Ghi quyết định của giáo viên: nhóm cho học sinh, biện pháp, ghi chú; thêm NhatKy.

    nhom_gv cần ma_bai và ma_hs (nhiều mã ngăn bằng dấu phẩy). noi_dung có thì thêm một dòng CanThiep.
    Quyết định của giáo viên luôn thắng đề xuất.
    """
    return _goi(
        services.ghi_quyet_dinh,
        thu_muc_du_lieu,
        ma_bai=ma_bai,
        ma_hs=ma_hs,
        nhom_gv=nhom_gv,
        noi_dung=noi_dung,
        doi_tuong=doi_tuong,
        hoc_lieu=hoc_lieu,
        ngay=ngay,
        nguoi_quyet_dinh=nguoi_quyet_dinh,
        ghi_chu=ghi_chu,
    )


@mcp.tool()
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
    """Thêm một dòng CanThiep: biện pháp đã làm cho một em, một nhóm hoặc một lớp.

    cap_nhat=true: cập nhật ket_qua_sau của dòng CanThiep gần nhất cùng doi_tuong thay vì thêm dòng mới.

    doi_tuong: mã học sinh, tên nhóm, hoặc lop:12B3.
    """
    return _goi(
        services.ghi_can_thiep,
        thu_muc_du_lieu,
        doi_tuong=doi_tuong,
        noi_dung=noi_dung,
        ngay=ngay,
        ma_bai_can_cu=ma_bai_can_cu,
        hoc_lieu=hoc_lieu,
        nguoi_thuc_hien=nguoi_thuc_hien,
        ket_qua_sau=ket_qua_sau,
        ghi_chu=ghi_chu,
        cap_nhat=cap_nhat,
    )


@mcp.tool()
def tien_bo(thu_muc_du_lieu: str, ma_hs: str | None = None, lop: str | None = None) -> dict:
    """Tiến bộ của một học sinh, một lớp, hoặc cả sổ: chênh lệch điểm, nhóm, điểm yếu còn lại.

    Dùng khi giáo viên hỏi em nào tiến bộ, em nào đi xuống, nhóm chuyển thế nào qua các bài.
    """
    return _goi(services.tien_bo, thu_muc_du_lieu, ma_hs=ma_hs, lop=lop)


@mcp.tool()
def so_sanh_lop(thu_muc_du_lieu: str, ma_bai_truoc: str, ma_bai_sau: str) -> dict:
    """So sánh lớp thực nghiệm và đối chứng trên hai bài trước/sau: ΔX, kiểm định t Welch, Cohen's d.

    Chỉ tính học sinh có mặt cả hai bài. Lớp thực nghiệm và đối chứng lấy từ sheet ThongTin.
    """
    return _goi(services.so_sanh_lop, thu_muc_du_lieu, ma_bai_truoc, ma_bai_sau)


@mcp.tool()
def ghi_thoi_gian(
    thu_muc_du_lieu: str,
    cong_viec: str,
    cach_lam: str,
    so_phut: float,
    ngay: str | None = None,
    ghi_chu: str | None = None,
) -> dict:
    """Ghi một dòng ThoiGian: công việc làm trước khi có AI hay khi có AI, mất bao nhiêu phút.

    cach_lam: 'truoc-ai' hoặc 'co-ai'. Dùng để đo thời gian tiết kiệm cho bản sáng kiến.
    """
    return _goi(
        services.ghi_thoi_gian,
        thu_muc_du_lieu,
        cong_viec,
        cach_lam,
        so_phut,
        ngay=ngay,
        ghi_chu=ghi_chu,
    )


@mcp.tool()
def tong_hop_thoi_gian(thu_muc_du_lieu: str) -> dict:
    """Tổng hợp thời gian theo công việc: trung bình trước-ai, co-ai, tỷ lệ tiết kiệm."""
    return _goi(services.tong_hop_thoi_gian, thu_muc_du_lieu)


@mcp.tool()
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

    loai: bai, tien_bo, so_sanh, phieu_ca_nhan, thoi_gian. dinh_dang: word hoặc excel.
    van_ban: {"ket_luan": ..., "nhan_xet": ..., "de_xuat": ...} do agent viết; không có thì để trống kèm dòng nhắc.
    """
    return _goi(
        services.xuat_bao_cao,
        thu_muc_du_lieu,
        loai=loai,
        ma_bai=ma_bai,
        ma_hs=ma_hs,
        ma_bai_truoc=ma_bai_truoc,
        ma_bai_sau=ma_bai_sau,
        dinh_dang=dinh_dang,
        duong_dan_ra=duong_dan_ra,
        van_ban=van_ban,
    )


def main() -> None:
    """Chạy server MCP qua stdio."""
    dat_utf8()
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
