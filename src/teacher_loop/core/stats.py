"""Thống kê thuần Python: trung bình, độ lệch chuẩn, phân phối t, kiểm định Welch, Cohen's d.

Không thêm thư viện. Hàm beta không đầy đủ chuẩn hóa tự cài theo Numerical Recipes.
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal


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
