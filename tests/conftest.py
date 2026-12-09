"""Cô lập trạng thái global của checker giữa các test (theo yêu cầu của Khánh).

kiem_cabin giữ hai danh sách cấp module: FLAGS (cờ của report) và CANH_BAO (cảnh báo dữ liệu).
Các hàm production tra cứu chúng qua tên global của module nên patch.object trên module là đủ:
mỗi test bắt đầu với hai danh sách rỗng mới và danh sách gốc được khôi phục sau test, kể cả khi test lỗi.
Không đổi logic production.
"""
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc  # noqa: E402  (cùng module mà các file test import)


@contextmanager
def qc_state_isolated():
    with patch.object(qc, "FLAGS", []), patch.object(qc, "CANH_BAO", []):
        yield


@pytest.fixture(autouse=True)
def reset_qc_state():
    with qc_state_isolated():
        yield
