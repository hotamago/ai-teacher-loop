"""Thống kê: phân phối t đối chiếu bảng tra, kiểm định Welch, Cohen's d, độ lệch chuẩn mẫu."""

from __future__ import annotations

import pytest

from teacher_loop.core.stats import (
    cohens_d,
    do_lech_chuan,
    kiem_dinh_welch,
    lam_tron,
    p_hai_phia_t,
    phan_phoi_t_cdf,
    trung_binh,
)


@pytest.mark.parametrize(
    "t, df, ky_vong",
    [
        (2.228, 10, 0.975),  # bảng t: hai phía 0,05, df 10
        (1.812, 10, 0.95),  # một phía 0,05, df 10
        (2.086, 20, 0.975),
        (3.169, 10, 0.995),
        (1.0, 1, 0.75),
        (0.0, 5, 0.5),
        (-2.228, 10, 0.025),
    ],
)
def test_phan_phoi_t_doi_chieu_bang(t, df, ky_vong):
    assert phan_phoi_t_cdf(t, df) == pytest.approx(ky_vong, abs=1e-4)


def test_p_hai_phia():
    assert p_hai_phia_t(2.228, 10) == pytest.approx(0.05, abs=1e-4)
    assert p_hai_phia_t(0.0, 10) == pytest.approx(1.0, abs=1e-9)


def test_welch_vi_du_trong_quy_tac():
    # quy-tac/so-sanh.md: t = 1,6059; df = 7,2746; p = 0,1507; d = 1,0157
    x1 = [1.0, 0.5, 1.5, 0.0, 2.0]
    x2 = [0.5, -0.5, 0.0, 0.5, 1.0]
    kq = kiem_dinh_welch(x1, x2)
    assert kq["t"] == pytest.approx(1.6059, abs=1e-3)
    assert kq["df"] == pytest.approx(7.2746, abs=1e-3)
    assert kq["p"] == pytest.approx(0.1507, abs=1e-3)
    assert cohens_d(x1, x2) == pytest.approx(1.0157, abs=1e-3)


def test_welch_thieu_du_lieu():
    assert kiem_dinh_welch([1.0], [1.0, 2.0]) is None
    assert kiem_dinh_welch([1.0, 1.0], [1.0, 1.0]) is None


def test_do_lech_chuan_mau_chia_n_minus_1():
    # STDEV.S của 4, 5, 6, 7, 8 = 1,5811
    assert do_lech_chuan([4, 5, 6, 7, 8]) == pytest.approx(1.5811, abs=1e-4)
    assert do_lech_chuan([5.0]) is None


def test_trung_binh_va_lam_tron():
    assert trung_binh([4, 5, 6]) == 5
    assert trung_binh([]) is None
    assert lam_tron(1.345, 2) == 1.35
    assert lam_tron(1.005, 2) == 1.01
    assert lam_tron(2.675, 2) == 2.68
