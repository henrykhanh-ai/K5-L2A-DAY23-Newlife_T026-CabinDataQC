"""Chứng minh fixture autouse reset_qc_state (tests/conftest.py) cô lập FLAGS và CANH_BAO."""
import conftest
import kiem_cabin as qc
import pytest


def test_1_bat_dau_voi_hai_danh_sach_rong_roi_them_phan_tu():
    assert qc.FLAGS == [] and qc.CANH_BAO == []
    qc.flag("dms", "x", "1", "trung_point_id", "cao", "Bài 3", "thử")
    qc.canh_bao("k", ly_do="thử")
    assert len(qc.FLAGS) == 1 and len(qc.CANH_BAO) == 1


def test_2_khong_nhan_trang_thai_tu_test_truoc():
    """Chạy sau test_1 (thứ tự khai báo): nếu rò rỉ thì danh sách không rỗng."""
    assert qc.FLAGS == [] and qc.CANH_BAO == []


def test_3_danh_sach_goc_duoc_khoi_phuc_ke_ca_khi_co_loi():
    truoc = (qc.FLAGS, qc.CANH_BAO)
    with pytest.raises(RuntimeError):
        with conftest.qc_state_isolated():
            assert qc.FLAGS is not truoc[0] and qc.CANH_BAO is not truoc[1]
            qc.FLAGS.append({"x": 1})
            raise RuntimeError("lỗi giả lập trong test")
    assert qc.FLAGS is truoc[0] and qc.CANH_BAO is truoc[1]
    assert truoc[0] == [] and truoc[1] == []


def test_4_patch_cuc_bo_trong_test_van_hoat_dong():
    from unittest.mock import patch
    rieng = []
    with patch.object(qc, "FLAGS", rieng):
        qc.flag("dms", "x", "1", "r", "cao", "b", "c")
    assert len(rieng) == 1 and qc.FLAGS == []
