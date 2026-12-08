"""Server MCP: liệt kê đủ tool trong đặc tả, gọi thử vài tool qua client trong tiến trình."""

from __future__ import annotations

import json

import anyio
import pytest
from mcp.client.client import Client

from conftest import BANG_CAU_HOI, OLM
from teacher_loop.mcp_server import mcp

TOOL_THEO_DAC_TA = {
    "so_tao",
    "so_doc",
    "an_danh",
    "gan_ten",
    "nhap_bai",
    "kiem_bang_cau_hoi",
    "cap_nhat_bang_cau_hoi",
    "phan_tich_bai",
    "chia_nhom",
    "ghi_quyet_dinh",
    "ghi_can_thiep",
    "tien_bo",
    "so_sanh_lop",
    "ghi_thoi_gian",
    "tong_hop_thoi_gian",
    "xuat_bao_cao",
}


def _ket_qua(result) -> dict:
    return json.loads(result.content[0].text)


def test_mcp_liet_ke_du_tool():
    async def chay():
        async with Client(mcp) as client:
            tools = await client.list_tools()
            return {t.name for t in tools.tools}

    ten = anyio.run(chay)
    assert ten == TOOL_THEO_DAC_TA


def test_mcp_goi_thu_vai_tool(tmp_path):
    thu_muc = str(tmp_path / "du-lieu")

    async def chay():
        async with Client(mcp) as client:
            r1 = _ket_qua(await client.call_tool("so_tao", {"thu_muc_du_lieu": thu_muc, "mon": "Toán"}))
            r2 = _ket_qua(await client.call_tool("so_doc", {"thu_muc_du_lieu": thu_muc}))
            r3 = _ket_qua(await client.call_tool("an_danh", {"thu_muc_du_lieu": thu_muc, "file_vao": OLM}))
            r4 = _ket_qua(
                await client.call_tool(
                    "nhap_bai",
                    {
                        "thu_muc_du_lieu": thu_muc,
                        "file_ket_qua": r3["file_an_danh"],
                        "ma_bai": "giua-ky-1",
                        "file_bang_cau_hoi": BANG_CAU_HOI,
                    },
                )
            )
            r5 = _ket_qua(await client.call_tool("phan_tich_bai", {"thu_muc_du_lieu": thu_muc, "ma_bai": "giua-ky-1"}))
            r6 = _ket_qua(
                await client.call_tool(
                    "xuat_bao_cao",
                    {"thu_muc_du_lieu": thu_muc, "loai": "bai", "ma_bai": "giua-ky-1", "dinh_dang": "excel"},
                )
            )
            return r1, r2, r3, r4, r5, r6

    r1, r2, r3, r4, r5, r6 = anyio.run(chay)
    assert r1["cau_hinh"]["mon"] == "Toán"
    assert r2["so_hoc_sinh"] == 0
    assert r3["so_ma_moi"] == 399
    assert r4["khop_diem_goc"] == "399/399"
    assert r5["tong_quan"]["so_hoc_sinh"] == 399
    assert r6["file"].endswith(".xlsx")


def test_mcp_loi_tra_cach_sua(tmp_path):
    async def chay():
        async with Client(mcp) as client:
            return _ket_qua(await client.call_tool("so_doc", {"thu_muc_du_lieu": str(tmp_path / "khong-co")}))

    kq = anyio.run(chay)
    assert "loi" in kq
    assert "cach_sua" in kq
    assert "Sổ theo dõi" in kq["loi"]


def test_mcp_docstring_tieng_viet():
    async def chay():
        async with Client(mcp) as client:
            tools = await client.list_tools()
            return {t.name: (t.description or "") for t in tools.tools}

    mo_ta = anyio.run(chay)
    for ten, desc in mo_ta.items():
        assert desc.strip(), ten
        assert any(ch in desc for ch in "ăâđêôơưáàảãạ"), f"{ten} chưa có mô tả tiếng Việt"
