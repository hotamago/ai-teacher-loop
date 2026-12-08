"""Console Windows (cp1252): CLI và bundle vẫn in tiếng Việt không lỗi khi stdout/stderr là pipe."""

from __future__ import annotations

import os
import subprocess
import sys

import pytest

from conftest import REPO

BUNDLE = os.path.join(REPO, "cong-cu", "teacher_loop_bundle.py")


def _chay_cp1252(args: list[str]) -> subprocess.CompletedProcess:
    """Chạy tiến trình con với console giả lập cp1252, đọc đầu ra bằng UTF-8."""
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, PYTHONIOENCODING="cp1252"),
        cwd=REPO,
        timeout=180,
    )


def test_cli_in_tieng_viet_khi_console_cp1252():
    r = _chay_cp1252([sys.executable, "-m", "teacher_loop.cli", "--help"])
    assert r.returncode == 0, r.stderr
    assert "Sổ theo dõi" in r.stdout


def test_cli_khoi_tao_khi_console_cp1252(tmp_path):
    r = _chay_cp1252(
        [sys.executable, "-m", "teacher_loop.cli", "khoi-tao", str(tmp_path / "du-lieu"), "--mon", "Toán"]
    )
    assert r.returncode == 0, r.stderr
    assert "so_theo_doi" in r.stdout


def test_bundle_in_tieng_viet_khi_console_cp1252():
    if not os.path.exists(BUNDLE):
        pytest.skip("Chưa sinh cong-cu/teacher_loop_bundle.py (chạy teacher-loop dong-goi).")
    r = _chay_cp1252([sys.executable, BUNDLE, "--help"])
    assert r.returncode == 0, r.stderr
    assert "Sổ theo dõi" in r.stdout
