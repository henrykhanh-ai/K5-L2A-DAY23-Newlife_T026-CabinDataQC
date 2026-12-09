"""Thử quy tắc tuỳ chọn danh tính nâng cao: ca cần cờ và ca hợp lệ đối chứng (dữ liệu giả)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

CA = [  # (file, ghi_chu, quy tắc phải có; rỗng = không được có cờ danh tính nào)
    ("tran.thi.binh_dms03.mp4", "", {"danh_tinh_ten_nang_cao"}),
    ("cab_0001.mp4", "bãi thử 21.0131, 105.7768", {"danh_tinh_gps_nang_cao"}),
    ("cab_0002.mp4", "xe 30A-512.34, cửa trái", {"danh_tinh_bien_so"}),
    ("cab_0003.mp4", "GPS tắt khi thu", set()),
    ("cab_0004.mp4", "đã đồng ý", set()),
    ("cab_0005.mp4", "đèn trần 12.5 lux", set()),
]


def test_danh_tinh_nang_cao():
    for file, ghi_chu, can in CA:
        qc.FLAGS.clear()
        L = {"manifest": [dict(file=file, ghi_chu=ghi_chu)]}
        qc.hoso_danh_tinh_co_ban(L)
        qc.tuychon_danh_tinh_nang_cao(L)
        co = {f["quy_tac"] for f in qc.FLAGS}
        print(file, ghi_chu, "->", sorted(co))
        if can:
            assert can <= co, file
        else:
            assert not co, file


def test_gps_it_chu_so_van_co():
    qc.FLAGS.clear()
    L = {"manifest": [dict(file="cab_0006.mp4", ghi_chu="GPS 21.03,105.85")]}
    qc.hoso_danh_tinh_co_ban(L)
    qc.tuychon_danh_tinh_nang_cao(L)
    assert {"danh_tinh", "danh_tinh_gps_nang_cao"} <= {f["quy_tac"] for f in qc.FLAGS}
