"""Thử quy tắc EAR (TODO-4) trên 5 ca sai cố ý và 5 ca đúng, dữ liệu giả lập (không có ảnh, không có người thật).

Chạy:  python -m pytest tests/test_ear_prompt.py -q -s   (-s để in số cờ từng ca)
"""
import sys
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc

SO_FRAME = 60
NGANG = 30.0                                     # khoảng cách hai khoé mắt -> EAR = cao / 30


def diem_mat(goc_x: float, ear: float, dau: int) -> list[tuple[int, float, float]]:
    """8 điểm một mắt (dau = 14 cho mattrai, 22 cho matphai) có EAR mong muốn."""
    cao = ear * NGANG
    y = 100.0
    return [(dau + 0, goc_x, y), (dau + 1, goc_x + 8, y - cao / 2), (dau + 2, goc_x + 15, y - cao / 2),
            (dau + 3, goc_x + 22, y - cao / 2), (dau + 4, goc_x + NGANG, y),
            (dau + 5, goc_x + 22, y + cao / 2), (dau + 6, goc_x + 15, y + cao / 2),
            (dau + 7, goc_x + 8, y + cao / 2)]


def lo_gia(eye: list[str], ear_trai: list[float], ear_phai: list[float] | None = None) -> dict:
    """Một clip giả: nhãn eye từng frame + EAR từng frame cho hai mắt."""
    ear_phai = ear_phai or ear_trai
    L = {"frames": {"gia": [dict(frame=str(f), eye=eye[f]) for f in range(SO_FRAME)]},
         "diem": defaultdict(list)}
    for f in range(SO_FRAME):
        for pid, x, y in diem_mat(100, ear_trai[f], 14) + diem_mat(200, ear_phai[f], 22):
            L["diem"][("gia", f)].append(dict(point_id=str(pid), x=f"{x:.2f}", y=f"{y:.2f}", outside="0"))
    return L


def chay(L: dict) -> list[dict]:
    qc.FLAGS.clear()
    qc.todo4_dms_ear(L)
    return [f for f in qc.FLAGS if f["quy_tac"] == "ear_vs_nhan"]


def doan(day: list, a: int, b: int, gt) -> list:
    return [gt if a <= i <= b else v for i, v in enumerate(day)]


MO = ["open"] * SO_FRAME
EAR_MO = [0.30 + 0.01 * ((i % 3) - 1) for i in range(SO_FRAME)]    # dao động nhẹ quanh 0,30

CA_SAI = {
    "S1 nhắm 10 frame nhưng ghi open": (MO, doan(EAR_MO, 20, 29, 0.05), None),
    "S2 đúng 5 frame, EAR = 43% mức mở (sát dưới ngưỡng)": (MO, doan(EAR_MO, 30, 34, 0.43 * 0.30), None),
    "S3 người đeo kính, mức mở 0,20": (MO, doan([0.20] * SO_FRAME, 10, 17, 0.06), None),
    "S4 chỉ mắt trái thấp": (MO, doan(EAR_MO, 40, 47, 0.04), EAR_MO),
    "S5 đoạn thấp chạm cuối clip": (MO, doan(EAR_MO, 52, 59, 0.05), None),
}
CA_DUNG = {
    "D1 mở bình thường": (MO, EAR_MO, None),
    "D2 đeo kính, EAR mở 0,18 (ngưỡng chung 0,2 sẽ cờ nhầm)": (MO, [0.18] * SO_FRAME, None),
    "D3 chớp mắt 4 frame": (MO, doan(EAR_MO, 20, 23, 0.05), None),
    "D4 nhắm 10 frame và ghi closed": (doan(MO, 20, 29, "closed"), doan(EAR_MO, 20, 29, 0.05), None),
    "D5 nheo mắt, EAR = 47% mức mở (sát trên ngưỡng)": (MO, doan(EAR_MO, 20, 29, 0.47 * 0.30), None),
}
# khoảng frame và số mắt mong đợi của từng ca sai
KY_VONG = {"S1": ("20-29", 2), "S2": ("30-34", 2), "S3": ("10-17", 2), "S4": ("40-47", 1), "S5": ("52-59", 2)}


class EarPromptTest(unittest.TestCase):
    def test_5_ca_sai_moi_ca_co_co(self):
        for ten, (eye, trai, phai) in CA_SAI.items():
            co = chay(lo_gia(eye, trai, phai))
            print(f"{ten}: {len(co)} cờ {[c['vi_tri'] for c in co]}")
            vi_tri, so_mat = KY_VONG[ten[:2]]
            self.assertEqual([c["vi_tri"] for c in co], [vi_tri] * so_mat, ten)

    def test_5_ca_dung_khong_co(self):
        for ten, (eye, trai, phai) in CA_DUNG.items():
            co = chay(lo_gia(eye, trai, phai))
            print(f"{ten}: {len(co)} cờ")
            self.assertEqual(len(co), 0, ten)


if __name__ == "__main__":
    unittest.main()
