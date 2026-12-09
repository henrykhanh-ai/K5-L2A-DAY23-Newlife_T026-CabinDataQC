"""Test biên cho TODO-2 (chia tập, ma trận phủ) và TODO-5 (Bài 3, Facial Landmark 50).

Nguồn: kiểm chéo của Loan (2A202603070) trên code của Khánh. Gồm:
  * E1-E14  : 14 ca biên GỐC của đợt kiểm chéo (mỗi ca một test, expected đặt trước).
  * B*      : test BỔ SUNG cho hai bản sửa TODO-5 được Khánh phê duyệt (point_id không hợp lệ,
              frame có hộp mặt nhưng 0 điểm) và test đóng băng kết quả trên dữ liệu thật.

Quy ước trạng thái:
  * PASS             : hành vi hiện tại đúng.
  * xfail(strict)    : hành vi mong đợi CHƯA được thực hiện. Hiện không còn test nào: 5 ca TODO-2 đã được
                       Khánh duyệt sửa (chuẩn hoá split; lệch manifest, source, person_id chỉ cảnh báo)
                       nên đã chuyển thành PASS.
Dữ liệu trong test là dữ liệu nhỏ dựng tại chỗ; không đọc/sửa tệp ngoài trừ hai test đọc (chỉ đọc)
lô CAB-L01/CAB-B01 theo đường dẫn tương đối từ gốc repo.
"""
import sys
from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import kiem_cabin as qc  # noqa: E402



# --------------------------------------------------------------------------- dữ liệu dựng
def lo_todo2():
    """Lô nhỏ hợp lệ: không có cờ nào. P1 có 2 clip train, P2 có 1 clip test, 1 ảnh synth ở train."""
    man = [
        dict(file="r1.mp4", person_id="P1", source="real", light="ngay", consent_id="C1", ghi_chu=""),
        dict(file="r2.mp4", person_id="P1", source="real", light="ngay", consent_id="C1", ghi_chu=""),
        dict(file="r3.mp4", person_id="P2", source="real", light="ngay", consent_id="C2", ghi_chu=""),
        dict(file="s1.png", person_id="SYN1", source="synth", light="ngay", consent_id="", ghi_chu=""),
    ]
    return dict(
        manifest=man,
        nguoi={"P1": dict(phu_kien="khong"), "P2": dict(phu_kien="khong")},
        chia_tap={"r1.mp4": "train", "r2.mp4": "train", "r3.mp4": "test", "s1.png": "train"},
        muc_tieu=dict(muc_tieu_moi_o=0, hang=["khong"], cot=["ngay"]),
    )


def chay_todo2(L):
    qc.FLAGS.clear()
    qc.CANH_BAO.clear()
    qc.todo2_hoso_chia_tap_ma_tran(L)
    return {(f["quy_tac"], f["doi_tuong"], f["vi_tri"]) for f in qc.FLAGS}


BOX = dict(face_x1="0", face_y1="0", face_x2="300", face_y2="300")
X0 = {"longmaytrai": 100, "longmayphai": 200, "songmui": 150, "mattrai": 110,
      "matphai": 190, "moingoai": 150, "moitrong": 150}


def diem_day_du(clip, frame):
    """50 điểm hợp lệ: mattrai (14-21) và longmaytrai (0-4) nằm BÊN TRÁI mattrai/phải theo ảnh."""
    rows = []
    for sk, ids in qc.SKELETON.items():
        for k, pid in enumerate(ids):
            rows.append(dict(clip=clip, frame=str(frame), group="F1", skeleton=sk, point_id=str(pid),
                             x=str(X0[sk] + k), y="100", occluded="0", outside="0"))
    return rows


def lo_todo5(clips=("c1",), n_frame=15, co_hop=True):
    L = dict(diem=defaultdict(list), frames={})
    for c in clips:
        L["frames"][c] = []
        for fr in range(n_frame):
            L["frames"][c].append(dict(clip=c, frame=str(fr), **(BOX if co_hop else dict(
                face_x1="", face_y1="", face_x2="", face_y2=""))))
            L["diem"][(c, fr)] = diem_day_du(c, fr)
    return L


def chay_todo5(L):
    qc.FLAGS.clear()
    if hasattr(qc, "CANH_BAO"):
        qc.CANH_BAO.clear()
    qc.todo5_bai3_cau_truc(L)
    return [(f["quy_tac"], f["doi_tuong"], f["vi_tri"]) for f in qc.FLAGS]


def dong(L, clip, frame, point_id):
    return next(p for p in L["diem"][(clip, frame)] if p["point_id"] == str(point_id))


# --------------------------------------------------------------------------- nền
def test_nen_todo2_lo_hop_le_khong_co():
    assert chay_todo2(lo_todo2()) == set()


def test_nen_todo5_lo_hop_le_khong_co():
    assert chay_todo5(lo_todo5()) == []


# --------------------------------------------------------------------------- E1-E6: TODO-2
def test_E1_source_viet_hoa_chi_canh_bao_khong_doi_phan_loai():
    """source 'Real' (ngoài {real, synth}): phân loại giữ nguyên như bản gốc (vẫn bị xem là không phải real)
    nhưng được ghi cảnh báo; không có mã cờ mới. Khánh chỉ duyệt: source bất thường -> warning."""
    L = lo_todo2()
    L["manifest"][2]["source"] = "Real"                      # r3 đang ở tập test
    assert chay_todo2(L) == {("synth_trong_test", "r3.mp4", "split")}
    assert [w["doi_tuong"] for w in qc.CANH_BAO] == ["r3.mp4"]


def test_E1b_source_la_van_ghi_canh_bao_va_khong_co_ma_moi():
    L = lo_todo2()
    L["manifest"][2]["source"] = "xyz"
    flags = chay_todo2(L)
    assert {f[0] for f in flags} <= {"synth_trong_test", "ro_ri_nguoi", "o_thieu"}
    assert [w["doi_tuong"] for w in qc.CANH_BAO] == ["r3.mp4"]


def test_E2_split_thua_khoang_trang_van_phat_hien_ro_ri():
    L = lo_todo2()
    L["chia_tap"]["r2.mp4"] = " test"                       # P1: r1 train, r2 test
    assert ("ro_ri_nguoi", "P1", "split") in chay_todo2(L)  # mã ro_ri_nguoi giữ nguyên


def test_E3_file_chi_co_trong_chia_tap_chi_canh_bao():
    L = lo_todo2()
    L["chia_tap"]["ghost.mp4"] = "test"
    assert chay_todo2(L) == set()
    assert [w["doi_tuong"] for w in qc.CANH_BAO] == ["ghost.mp4"]


def test_E4_clip_that_thieu_trong_chia_tap_chi_canh_bao():
    L = lo_todo2()
    del L["chia_tap"]["r1.mp4"]
    assert chay_todo2(L) == set()
    assert [w["doi_tuong"] for w in qc.CANH_BAO] == ["r1.mp4"]


def test_E5_person_id_khong_ton_tai_chi_canh_bao():
    L = lo_todo2()
    L["manifest"][2]["person_id"] = "P999"
    assert chay_todo2(L) == set()
    assert [w["doi_tuong"] for w in qc.CANH_BAO] == ["r3.mp4"]


def test_E6_synthetic_o_tap_val_khong_co():
    L = lo_todo2()
    L["manifest"].append(dict(file="s2.png", person_id="SYN2", source="synth", light="ngay", consent_id="", ghi_chu=""))
    L["chia_tap"]["s2.png"] = "val"
    assert chay_todo2(L) == set()


# --------------------------------------------------------------------------- E7-E14: TODO-5
def test_E7_point_id_khong_phai_so_khong_lam_crash():
    """Lỗi 1 (Khánh xác nhận): trước sửa -> ValueError tại int(); sau sửa: không crash, có truy vết."""
    L = lo_todo5()
    dong(L, "c1", 10, 3)["point_id"] = "abc"
    assert chay_todo5(L) == []                               # chỉ hỏng 1 điểm, skeleton còn đủ điểm khác
    assert [(w["clip"], w["frame"], w["point_id"]) for w in qc.CANH_BAO] == [("c1", 10, "abc")]


def test_E8_frame_co_hop_mat_nhung_mat_het_diem_bi_thieu_skeleton():
    """Lỗi 2 (Khánh xác nhận): frame có hộp mặt, 0 dòng điểm -> phải có thieu_skeleton."""
    L = lo_todo5()
    del L["diem"][("c1", 10)]
    assert chay_todo5(L) == [("thieu_skeleton", "c1", "10-10")]


def test_E9_mot_diem_mat_toa_do_nhung_con_dong_khong_co_nham():
    L = lo_todo5()
    dong(L, "c1", 10, 14)["x"] = ""
    assert chay_todo5(L) == []


def test_E10_mat_trai_nam_ben_phai_mat_phai_bi_dao_trai_phai():
    L = lo_todo5()
    for p in L["diem"][("c1", 10)]:
        if p["skeleton"] == "mattrai":
            p["x"] = str(float(p["x"]) + 400)
    assert chay_todo5(L) == [("dao_trai_phai", "c1", "10-10")]


def test_E11_occluded_va_outside_cung_luc():
    L = lo_todo5()
    for p in L["diem"][("c1", 10)]:
        if p["skeleton"] == "songmui":
            p["occluded"] = p["outside"] = "1"
    assert chay_todo5(L) == [("occ_va_out", "c1", "10-10")]


def test_E12_xoa_han_mot_skeleton_bi_thieu_skeleton():
    L = lo_todo5()
    L["diem"][("c1", 10)] = [p for p in L["diem"][("c1", 10)] if p["skeleton"] != "moitrong"]
    assert chay_todo5(L) == [("thieu_skeleton", "c1", "10-10")]


def test_E13_nhan_doi_mot_dong_diem_bi_trung_point_id():
    L = lo_todo5()
    L["diem"][("c1", 10)].append(dict(L["diem"][("c1", 10)][0]))
    assert chay_todo5(L) == [("trung_point_id", "c1", "10-10")]


def test_E14_loi_o_frame_10_11_13_tach_thanh_hai_doan():
    L = lo_todo5()
    for fr in (10, 11, 13):
        for p in L["diem"][("c1", fr)]:
            if p["skeleton"] == "songmui":
                p["occluded"] = p["outside"] = "1"
    assert chay_todo5(L) == [("occ_va_out", "c1", "10-11"), ("occ_va_out", "c1", "13-13")]


# --------------------------------------------------------------------------- B: bổ sung cho bản sửa 1 (point_id)
@pytest.mark.parametrize("gia_tri", ["", "abc", "14.0", "-1", "50", "99", "1e1", "None", "١٤"])  # "١٤" = chữ số Ả Rập, không phải ID ASCII
def test_B1_point_id_khong_hop_le_khong_crash_va_duoc_ghi_lai(gia_tri):
    L = lo_todo5()
    dong(L, "c1", 10, 3)["point_id"] = gia_tri
    assert chay_todo5(L) == []
    assert len(qc.CANH_BAO) == 1 and qc.CANH_BAO[0]["point_id"] == gia_tri
    assert qc.CANH_BAO[0]["clip"] == "c1" and qc.CANH_BAO[0]["frame"] == 10


def test_B2_point_id_thieu_cot_khong_crash_va_duoc_ghi_lai():
    L = lo_todo5()
    del dong(L, "c1", 10, 3)["point_id"]
    assert chay_todo5(L) == []
    assert len(qc.CANH_BAO) == 1 and qc.CANH_BAO[0]["point_id"] is None


def test_B3_point_id_co_khoang_trang_van_la_id_hop_le():
    """' 14 ' chỉ thừa khoảng trắng: vẫn là ID 14 (không đổi giá trị), không cảnh báo, không cờ."""
    L = lo_todo5()
    dong(L, "c1", 10, 14)["point_id"] = " 14 "
    assert chay_todo5(L) == []
    assert qc.CANH_BAO == []


def test_B4_point_id_khoang_trang_van_duoc_dem_khi_trung():
    L = lo_todo5()
    ban_sao = dict(dong(L, "c1", 10, 14)); ban_sao["point_id"] = " 14"
    L["diem"][("c1", 10)].append(ban_sao)
    assert chay_todo5(L) == [("trung_point_id", "c1", "10-10")]


def test_B5_point_id_sai_khong_bi_doi_thanh_id_khac_va_khong_che_loi_that():
    """Dòng hỏng không được biến thành ID hợp lệ: 'abc' không được làm mất cờ trùng của dòng đúng."""
    L = lo_todo5()
    dong(L, "c1", 10, 3)["point_id"] = "abc"
    L["diem"][("c1", 10)].append(dict(dong(L, "c1", 10, 5)))            # trùng ID 5 thật
    assert chay_todo5(L) == [("trung_point_id", "c1", "10-10")]
    assert len(qc.CANH_BAO) == 1


def test_B6_dong_hong_khong_tinh_vao_occluded_outside_hay_trai_phai():
    L = lo_todo5()
    p = dong(L, "c1", 10, 3)
    p["point_id"] = "abc"; p["occluded"] = p["outside"] = "1"
    assert chay_todo5(L) == []


def test_B7_moi_diem_deu_hong_thi_frame_khong_co_skeleton_nao_dung_duoc():
    L = lo_todo5()
    for p in L["diem"][("c1", 10)]:
        p["point_id"] = "x"
    assert chay_todo5(L) == [("thieu_skeleton", "c1", "10-10")]
    assert len(qc.CANH_BAO) == 50


# --------------------------------------------------------------------------- B: bổ sung cho bản sửa 2 (frame 0 điểm)
def test_B10_frame_khong_co_hop_mat_va_khong_co_diem_khong_bi_coi_la_thieu():
    L = lo_todo5(co_hop=False)
    del L["diem"][("c1", 10)]
    assert chay_todo5(L) == []


def test_B11_frame_co_hop_mat_va_diem_thieu_mot_phan_van_xu_ly_dung():
    L = lo_todo5()
    L["diem"][("c1", 10)] = [p for p in L["diem"][("c1", 10)] if p["skeleton"] != "matphai"]
    assert chay_todo5(L) == [("thieu_skeleton", "c1", "10-10")]


def test_B12_khoa_clip_frame_khong_tron_giua_cac_clip():
    L = lo_todo5(clips=("c1", "c2"))
    del L["diem"][("c2", 10)]                                # chỉ c2 mất điểm; c1 frame 10 vẫn đủ
    assert chay_todo5(L) == [("thieu_skeleton", "c2", "10-10")]


def test_B13_khong_sinh_co_trung_khi_frame_vua_thieu_diem_vua_co_trong_hai_nguon():
    L = lo_todo5()
    L["diem"][("c1", 10)] = [p for p in L["diem"][("c1", 10)] if p["skeleton"] != "moitrong"]
    res = chay_todo5(L)
    assert res == [("thieu_skeleton", "c1", "10-10")] and len(set(res)) == len(res)


def test_B14_nhieu_frame_lien_tiep_mat_diem_duoc_gop_thanh_doan():
    L = lo_todo5()
    for fr in (4, 5, 6, 9):
        del L["diem"][("c1", fr)]
    assert chay_todo5(L) == [("thieu_skeleton", "c1", "4-6"), ("thieu_skeleton", "c1", "9-9")]


def test_B15_khong_hard_code_clip_hay_frame_khac():
    L = lo_todo5(clips=("zz_clip_la",), n_frame=40)
    del L["diem"][("zz_clip_la", 33)]
    assert chay_todo5(L) == [("thieu_skeleton", "zz_clip_la", "33-33")]


def test_B16_khoa_diem_rong_tu_defaultdict_khong_bi_coi_la_thieu():
    """Các hàm khác có thể truy cập L['diem'][key] làm sinh khoá rỗng cho frame không có hộp mặt."""
    L = lo_todo5(co_hop=False)
    L["diem"][("c1", 10)] = []
    assert chay_todo5(L) == []


def test_B17_diem_khong_co_dong_frames_van_duoc_kiem_nhu_truoc():
    L = lo_todo5()
    L["frames"]["c1"] = [r for r in L["frames"]["c1"] if r["frame"] != "10"]
    for p in L["diem"][("c1", 10)]:
        if p["skeleton"] == "songmui":
            p["occluded"] = p["outside"] = "1"
    assert chay_todo5(L) == [("occ_va_out", "c1", "10-10")]


# --------------------------------------------------------------------------- B: dữ liệu thật (chỉ đọc), mốc đóng băng
def _co_du_lieu(lo):
    """Dữ liệu lô được git theo dõi (CSV/JSON); nếu thiếu (clone cắt bớt) thì bỏ qua thay vì fail."""
    return all((ROOT / lo / f).exists() for f in (
        "hoso/manifest.csv", "dms/face_points.csv", "dms/frames.csv", "oms/instances_default.json"))


def _bao_cao(lo):
    L = qc.nap_lo(str(ROOT / lo))
    qc.FLAGS.clear()
    qc.todo2_hoso_chia_tap_ma_tran(L)
    qc.todo5_bai3_cau_truc(L)
    return {(f["phan"], f["quy_tac"], f["doi_tuong"], f["vi_tri"]) for f in qc.FLAGS}


@pytest.mark.skipif(not _co_du_lieu("lo/CAB-B01"), reason="thiếu dữ liệu lo/CAB-B01")
def test_B20_integration_cab_b01_todo2_todo5_khong_doi():
    """INTEGRATION (đọc lô thật, chỉ đọc). Mốc đóng băng; nếu lô chuẩn của Coach khác thì cập nhật mốc có chủ đích."""
    assert _bao_cao("lo/CAB-B01") == {
        ("hoso", "synth_trong_test", "syn_0001.png", "split"), ("hoso", "synth_trong_test", "syn_0002.png", "split"),
        ("hoso", "synth_trong_test", "syn_0003.png", "split"), ("hoso", "ro_ri_nguoi", "P002", "split"),
        ("hoso", "o_thieu", "ma_tran", "khau_trang|dem_ir"), ("hoso", "o_thieu", "ma_tran", "khau_trang|nang_gat"),
        ("hoso", "o_thieu", "ma_tran", "khau_trang|ham"),
        ("dms", "dao_trai_phai", "cab_1002", "30-60"), ("dms", "trung_point_id", "cab_1005", "200-209"),
        ("dms", "occ_va_out", "cab_1006", "220-230"), ("dms", "thieu_skeleton", "cab_1006", "20-80"),
    }


@pytest.mark.skipif(not _co_du_lieu("luyen/CAB-L01"), reason="thiếu dữ liệu luyen/CAB-L01")
def test_B21_integration_cab_l01_todo2_todo5_khong_doi():
    """INTEGRATION (đọc lô thật, chỉ đọc)."""
    assert _bao_cao("luyen/CAB-L01") == {
        ("hoso", "synth_trong_test", "syn_0001.png", "split"), ("hoso", "synth_trong_test", "syn_0002.png", "split"),
        ("hoso", "ro_ri_nguoi", "P003", "split"),
        ("hoso", "o_thieu", "ma_tran", "khau_trang|nang_gat"), ("hoso", "o_thieu", "ma_tran", "khau_trang|ham"),
        ("hoso", "o_thieu", "ma_tran", "khong|ham"),
        ("dms", "dao_trai_phai", "cab_9002", "160-190"), ("dms", "occ_va_out", "cab_9003", "300-310"),
        ("dms", "trung_point_id", "cab_9003", "40-49"),
    }


# --------------------------------------------------------------------------- B: mã quy tắc phải thuộc bảng mã chính thức
def _ma_chinh_thuc():
    import re
    txt = (ROOT / "docs" / "ma-quy-tac.md").read_text(encoding="utf-8")
    return set(re.findall(r"`([a-z0-9_]+)`", txt))


@pytest.mark.parametrize("lo", ["lo/CAB-B01", "luyen/CAB-L01"])
def test_B22_integration_moi_ma_quy_tac_trong_report_thuoc_bang_ma(lo):
    """Mã lạ bị grader tính là false positive: toàn bộ report của checker chỉ được dùng mã trong docs/ma-quy-tac.md."""
    if not _co_du_lieu(lo):
        pytest.skip("thiếu dữ liệu " + lo)
    L = qc.nap_lo(str(ROOT / lo))
    qc.FLAGS.clear()
    for fn in (qc.hoso_danh_tinh_co_ban, qc.dms_bang_su_kien, qc.oms_bai1_co_ban, qc.todo1_hoso_phieu,
               qc.todo2_hoso_chia_tap_ma_tran, qc.todo3_dms_su_kien_vs_frame, qc.todo4_dms_ear,
               qc.todo5_bai3_cau_truc, qc.todo6_bai2_mat_na, qc.todo7_bai4_pose,
               qc.tuychon_danh_tinh_nang_cao, qc.tuychon_dms_mar_kich_ban, qc.tuychon_oms_nang_cao,
               qc.tuychon_bai3_vi_tri):
        fn(L)
    assert {f["quy_tac"] for f in qc.FLAGS} - _ma_chinh_thuc() == set()


def test_B23_du_lieu_hong_chi_tao_ma_co_trong_bang_ma():
    L = lo_todo5()
    dong(L, "c1", 10, 3)["point_id"] = "abc"
    del L["diem"][("c1", 11)]
    assert {q for q, _, _ in chay_todo5(L)} <= _ma_chinh_thuc()


# --------------------------------------------------------------------------- end-to-end: diem_dung_duoc + main()
def test_E15_diem_dung_duoc_bo_dong_point_id_hong_khong_crash():
    L = lo_todo5()
    qc.CANH_BAO.clear()
    n = len(qc.diem_dung_duoc(L, "c1", 10))
    dong(L, "c1", 10, 3)["point_id"] = "abc"
    kq = qc.diem_dung_duoc(L, "c1", 10)
    assert len(kq) == n - 1 and 3 not in kq
    assert [(w["clip"], w["frame"], w["point_id"]) for w in qc.CANH_BAO] == [("c1", 10, "abc")]
    qc.diem_dung_duoc(L, "c1", 10)                           # gọi lại: không ghi trùng cảnh báo cho cùng một dòng
    assert len(qc.CANH_BAO) == 1


def test_E16_chay_main_tren_ban_sao_co_point_id_hong_khong_crash(tmp_path):
    import csv, shutil, subprocess
    goc = Path(__file__).resolve().parent.parent
    lo = goc / "lo" / "CAB-B01"
    if not (lo / "dms" / "face_points.csv").exists():
        pytest.skip("không có dữ liệu CAB-B01")
    ban_sao = tmp_path / "lo"
    shutil.copytree(lo, ban_sao)
    fp = ban_sao / "dms" / "face_points.csv"
    with open(fp, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f)); cot = rows[0].keys()
    rows[0]["point_id"] = "abc"
    with open(fp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cot)); w.writeheader(); w.writerows(rows)
    kq = subprocess.run([sys.executable, str(goc / "src" / "kiem_cabin.py"), str(ban_sao), "--out", str(tmp_path / "r.csv")],
                        capture_output=True, text=True, encoding="utf-8", cwd=goc)
    assert kq.returncode == 0, kq.stderr[-500:]
    assert (tmp_path / "r.csv").exists() and "CẢNH BÁO" in kq.stderr
