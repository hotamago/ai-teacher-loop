"""Lỗi của teacher_loop: một lớp lỗi riêng, thông điệp và cách sửa bằng tiếng Việt."""

from __future__ import annotations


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
