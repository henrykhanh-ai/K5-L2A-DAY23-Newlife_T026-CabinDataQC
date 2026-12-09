"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, logging, math, os, re, statistics, sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, SKELETON_CUA_DIEM, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    out = {}
    for p in L["diem"][(clip, frame)]:
        if p["x"] == "" or p["outside"] != "0":
            continue
        pid = doc_point_id(p, clip, frame)          # point_id hỏng: bỏ dòng đó + ghi CANH_BAO, không crash
        if pid is not None:
            out[pid] = (float(p["x"]), float(p["y"]))
    return out

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        if r["source"].strip() != "real":
            continue                                   # synthetic: không có người thật, không cần phiếu
        loi = kiem_mot_phieu(L, r)
        if loi:
            flag("hoso", r["file"], "consent_id", loi[0], "cao", "Ô 2", loi[1])

MUC_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def kiem_mot_phieu(L: dict, r: dict) -> tuple[str, str] | None:
    """Trả (quy_tac, chi_tiet) nếu phiếu của một dòng manifest có vấn đề, None nếu phiếu ổn."""
    cid = r["consent_id"].strip()
    if not cid:
        return "thieu_phieu", "THIEU PHIEU: clip thật không có consent_id"
    p = L["phieu"].get(cid)
    if p is None:
        return "phieu_khong_ton_tai", f"{cid} không có trong phieu_dong_y.csv"
    if p["person_id"].strip() != r["person_id"].strip():
        return "phieu_sai_nguoi", f"{cid} là phiếu của {p['person_id']}, clip của {r['person_id']}"
    ly_do = [m for m in MUC_PHIEU if p.get(m, "").strip() != "1"]
    if ly_do:
        ly_do = ["thiếu tick " + ",".join(ly_do)]
    if p["nguoi_tick"].strip() != "nguoi_tham_gia":
        ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
    if p["trang_thai"].strip() == "da_rut":
        ly_do.append(f"đã rút {p.get('ngay_rut', '')}".strip())
    if ly_do:
        return "phieu_khong_hop_le", f"{cid}: " + "; ".join(ly_do)
    return None

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    dong = {r["file"]: r for r in L["manifest"]}
    tap_cua_nguoi, so_file = defaultdict(set), Counter()
    # Chỉ cảnh báo (CANH_BAO), không tạo cờ/mã quy tắc mới: lệch manifest <-> chia_tap, source/person_id bất thường
    for f in L["chia_tap"]:
        if f not in dong:
            canh_bao(("chia_tap_thua", f), nguon="chia_tap.csv", doi_tuong=f, ly_do="tệp có trong chia_tap.csv nhưng không có trong manifest.csv")
    for r in L["manifest"]:
        src = r["source"].strip()                    # KHÔNG chuẩn hoá chữ hoa/thường: source ngoài {real, synth} chỉ bị cảnh báo
        if src not in ("real", "synth"):
            canh_bao(("source", r["file"]), nguon="manifest.csv", doi_tuong=r["file"], ly_do=f"source {r['source']!r} ngoài tập {{real, synth}}")
        elif src == "real":
            if r["file"] not in L["chia_tap"]:
                canh_bao(("chia_tap_thieu", r["file"]), nguon="manifest.csv", doi_tuong=r["file"], ly_do="clip thật không có trong chia_tap.csv")
            if r["person_id"] not in L["nguoi"]:
                canh_bao(("person", r["file"]), nguon="manifest.csv", doi_tuong=r["file"], ly_do=f"person_id {r['person_id']!r} trống hoặc không có trong nguoi_tham_gia.csv")
    for f, tap in L["chia_tap"].items():
        tap = tap.strip().lower()                    # " test", "Test" vẫn là test
        r = dong.get(f)
        if r is None:
            continue
        if r["source"].strip() != "real":            # phân loại giữ nguyên như bản gốc
            if tap == "test":
                flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "synthetic nằm trong tập test")
            continue
        if r["person_id"]:
            tap_cua_nguoi[r["person_id"]].add(tap)
            so_file[r["person_id"]] += 1
    for pid, taps in sorted(tap_cua_nguoi.items()):
        if {"train", "test"} <= taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở cả train và test ({so_file[pid]} clip)")
    # b) ma trận phủ: chỉ đếm clip THẬT, phụ kiện lấy theo person_id
    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"].strip() == "real":
            pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien", "")
            dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            if dem[(pk, light)] < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{pk} × {light}: {dem[(pk, light)]} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # nhãn frame -> giá trị đặc trưng của từng loại sự kiện, độ dài tối thiểu của đoạn
    DAC_TRUNG = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, rows in L["frames"].items():
        nhan = {int(r["frame"]): r for r in rows}
        # chiều a) và chồng lấn chỉ bỏ sự kiện đảo đầu (không có khoảng hợp lệ để đối chiếu)
        evs = [e for e in L["events"].get(clip, []) if int(e["end"]) >= int(e["start"])]
        # chiều b) chỉ cần biết sự kiện có tồn tại: lấy cả sự kiện đảo đầu (chuẩn hoá min/max)
        phu_ev = [(e["event"], min(int(e["start"]), int(e["end"])), max(int(e["start"]), int(e["end"])))
                  for e in L["events"].get(clip, [])]
        # mở rộng 1: nhãn frame ngoài tập giá trị (kể cả để trống)
        for cot, hop_le in GIA_TRI.items():
            sai = [f for f, r in nhan.items() if r.get(cot, "").strip() not in hop_le]
            for a, b in gop_frame(sai):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot} ngoài {hop_le}: {nhan[a].get(cot, '')!r}")
        # a) sự kiện -> nhãn frame
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in DAC_TRUNG:
                continue
            cot, gt = DAC_TRUNG[ten]
            khung = [nhan[f] for f in range(s, t + 1) if f in nhan]
            if ten == "eyes_closed":
                mo = [f for f in range(s, t + 1) if f in nhan and nhan[f]["eye"] == "open"]
                if mo:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {len(mo)} frame eye=open")
            else:
                khop = sum(r[cot] == gt for r in khung)
                if khop * 2 < t - s + 1:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} chỉ {khop}/{t - s + 1} frame {cot}={gt}")
        # b) đoạn nhãn frame dài -> phải có sự kiện cùng loại phủ ít nhất một nửa
        so_frame = max(nhan) + 1 if nhan else 0
        for ten, (cot, gt) in DAC_TRUNG.items():
            day = [f in nhan and nhan[f][cot] == gt for f in range(so_frame)]
            for a, b in runs(day):
                dai = b - a + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((max(0, min(b, t2) - max(a, s2) + 1)
                           for loai, s2, t2 in phu_ev if loai == ten), default=0)
                if phu * 2 < dai:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame, không có sự kiện {ten}")
        # mở rộng 2: hai sự kiện cùng loại chồng nhau
        for ten in SU_KIEN:
            cung = sorted((int(e["start"]), int(e["end"]), e["row"]) for e in evs if e["event"] == ten)
            for i in range(len(cung)):
                for j in range(i + 1, len(cung)):
                    s1, t1, r1 = cung[i]
                    s2, t2, r2 = cung[j]
                    if s2 <= t1:
                        flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                             f"{ten} dòng {r1} và {r2} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, DAI_TOI_THIEU = 0.45, 5                     # lấy đúng theo docstring TODO-4
    for clip, rows in L["frames"].items():
        so_frame = max(int(r["frame"]) for r in rows) + 1
        mo = {int(r["frame"]) for r in rows if r["eye"] == "open"}
        for mat in EAR_DIEM:
            ear = {}
            for f in range(so_frame):
                e = ear_mat(diem_dung_duoc(L, clip, f), mat)
                if e is not None:
                    ear[f] = e
            muc_mo = [ear[f] for f in mo if f in ear]
            if not muc_mo:
                continue
            nguong = TI_LE * statistics.median(muc_mo)   # mức mở riêng của clip này
            thap = [f in mo and f in ear and ear[f] < nguong for f in range(so_frame)]
            for a, b in runs(thap):
                if b - a + 1 >= DAI_TOI_THIEU:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                         f"{mat}: eye=open nhưng EAR < {TI_LE:.0%} mức mở ({nguong / TI_LE:.3f}) "
                         f"trong {b - a + 1} frame")

CANH_BAO = []        # dữ liệu không hợp lệ gặp khi kiểm (để truy vết; KHÔNG phải cờ của report)
log = logging.getLogger("kiem_cabin")

def canh_bao(khoa, **kw):
    """Ghi một cảnh báo dữ liệu (không phải cờ của report). Cùng `khoa` chỉ ghi một lần."""
    if any(w.get("_khoa") == khoa for w in CANH_BAO):
        return
    CANH_BAO.append(dict(_khoa=khoa, **kw))
    log.warning("dữ liệu bất thường: %s", kw)

def doc_point_id(p, clip, frame):
    """point_id (int) của một dòng face_points; None nếu thiếu/không phải số nguyên 0-49.
    Chỉ bỏ khoảng trắng hai đầu; không đổi giá trị sai thành ID khác. Dòng hỏng được ghi vào CANH_BAO."""
    raw = p.get("point_id")
    s = raw.strip() if isinstance(raw, str) else None
    if s is not None and re.fullmatch(r"[0-9]+", s) and int(s) in SKELETON_CUA_DIEM:
        return int(s)
    canh_bao(id(p), clip=clip, frame=frame, point_id=raw, ly_do="point_id thiếu hoặc không thuộc 0-49")
    return None

def co_hop_mat(r):
    """Dòng frames.csv có đủ 4 toạ độ hộp mặt (số)."""
    try:
        return all(r.get(k, "").strip() != "" and float(r[k]) == float(r[k])
                   for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
    except (ValueError, TypeError):
        return False

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    Tập frame cần kiểm = frame có dòng điểm + frame có hộp mặt trong frames.csv (kể cả khi 0 điểm).
    Dòng có point_id không hợp lệ bị bỏ khỏi các kiểm tra và ghi vào CANH_BAO (không tạo cờ mới).
    """
    loi = defaultdict(list)                            # (clip, quy_tac) -> list frame
    khoa = {k for k, v in L["diem"].items() if v}
    for clip, rows in (L.get("frames") or {}).items():
        khoa |= {(clip, int(r["frame"])) for r in rows if co_hop_mat(r)}
    for (clip, frame) in sorted(khoa):
        pts = L["diem"].get((clip, frame), [])
        hop = [(pid, p) for p in pts if (pid := doc_point_id(p, clip, frame)) is not None]
        if not hop:                                    # có hộp mặt (hoặc dòng điểm) mà không có điểm dùng được
            loi[(clip, "thieu_skeleton")].append(frame)
            continue
        nhom = defaultdict(list)
        for pid, p in hop:
            nhom[p.get("group", "")].append((pid, p))
        for g, ds in nhom.items():
            ids = Counter(pid for pid, _ in ds)
            if any(n > 1 for n in ids.values()):
                loi[(clip, "trung_point_id")].append(frame)
            if any(not any(i in ids for i in diem) for diem in SKELETON.values()):
                loi[(clip, "thieu_skeleton")].append(frame)
            if any(p["occluded"] == "1" and p["outside"] == "1" for _, p in ds):
                loi[(clip, "occ_va_out")].append(frame)
            x = defaultdict(list)                      # skeleton -> list x (điểm có toạ độ)
            for pid, p in ds:
                if p["x"] != "":
                    x[SKELETON_CUA_DIEM.get(pid)].append(float(p["x"]))
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                if x[trai] and x[phai] and statistics.mean(x[trai]) >= statistics.mean(x[phai]):
                    loi[(clip, "dao_trai_phai")].append(frame)
                    break
    for (clip, quy_tac), frames in sorted(loi.items()):
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", quy_tac, "tb", "Bài 3", f"{quy_tac} {b - a + 1} frame")

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    co_anh = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = co_anh[img]
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        mask = {a["id"]: ve_mat_na(a, w, h) for a in day}
        cheo = defaultdict(list)                       # seat -> mặt nạ dây chéo
        for a in day:
            at = a.get("attributes", {})
            if at.get("part") == "diagonal":
                cheo[at.get("seat")].append(a)
        for p in nguoi:
            at = p.get("attributes", {})
            if at.get("belt") == "fastened" and not cheo.get(at.get("seat")):
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"{at.get('seat')} belt=fastened nhưng không có mặt nạ diagonal")
            # cổ tay Visible nằm trong mặt nạ dây chéo của ghế người đó
            for m in cheo.get(at.get("seat"), []):
                for so in (10, 11):
                    d = L["pose"].get(p["id"], {}).get(so)
                    if not d or d["x"] == "" or d["occluded"] != "0" or d["outside"] != "0":
                        continue
                    x, y = int(float(d["x"])), int(float(d["y"]))
                    if 0 <= x < w and 0 <= y < h and mask[m["id"]][y, x]:
                        flag("oms", img, f"ann={m['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"cổ tay {so} Visible nằm trong mặt nạ dây chéo {at.get('seat')}")
                        break
        # hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(day)):
            for j in range(i + 1, len(day)):
                a, b = mask[day[i]["id"]], mask[day[j]["id"]]
                nho = min(a.sum(), b.sum())
                giao = np.logical_and(a, b).sum()
                if nho and giao / nho > 0.30:
                    flag("oms", img, f"ann={day[i]['id']};{day[j]['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"giao {giao / nho:.0%} diện tích mặt nạ nhỏ hơn")

def ve_mat_na(a: dict, w: int, h: int) -> "np.ndarray":
    """Rasterize segmentation COCO thành mảng bool h×w: polygon (một hoặc nhiều) hoặc RLE không nén."""
    seg = a.get("segmentation") or []
    if isinstance(seg, dict):                          # RLE: counts xen kẽ 0/1, thứ tự theo cột
        counts = seg.get("counts")
        if not isinstance(counts, list):
            raise ValueError(f"ann {a.get('id')}: RLE nén (chuỗi) chưa hỗ trợ, cần polygon hoặc RLE list")
        rh, rw = seg.get("size", [h, w])
        phang = np.repeat(np.arange(len(counts)) % 2, counts).astype(bool)
        return phang.reshape((rw, rh)).T[:h, :w] if phang.size == rh * rw else np.zeros((h, w), bool)
    im = Image.new("L", (w, h), 0)
    ve = ImageDraw.Draw(im)
    if isinstance(seg, list):
        for poly in seg:
            if len(poly) >= 6:
                ve.polygon([(poly[k], poly[k + 1]) for k in range(0, len(poly) - 1, 2)], fill=1)
    return np.array(im, dtype=bool)

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pid, vt = p["id"], f"ann={p['id']}"
            diem = L["pose"].get(pid, {})
            if not diem:
                flag("oms", img, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            oo = [k for k, d in diem.items() if d["occluded"] == "1" and d["outside"] == "1"]
            if oo:
                flag("oms", img, vt, "pose_occ_out", "cao", "Bài 4", f"điểm {oo} vừa Occluded vừa Outside")
            thay = {k: d for k, d in diem.items()
                    if d["x"] != "" and d["occluded"] == "0" and d["outside"] == "0"}
            scope = {d.get("scope", "").strip() for d in diem.values()}
            if (len(thay) < NGUONG_POSE_VISIBLE and any(k in thay for k in MOC_DAU)
                    and "UNCERTAIN_SCOPE" not in scope):
                flag("oms", img, vt, "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(thay)}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")
            co_xy = {k: float(d["x"]) for k, d in diem.items() if d["x"] != "" and d["outside"] == "0"}
            dao = [f"{l}/{r}" for r, l in ((6, 7), (12, 13))
                   if l in co_xy and r in co_xy and co_xy[l] >= co_xy[r]]
            if dao:
                flag("oms", img, vt, "pose_dao_lr", "cao", "Bài 4", f"L (lẻ) không nằm bên trái ảnh: {dao}")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ho = "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly"
    mau = [  # (mã quy tắc, biểu thức) — chỉ cờ khi có dữ liệu định danh thật, chữ "GPS" đơn thuần thì bỏ qua
        ("danh_tinh_ten_nang_cao", re.compile(rf"(?<![a-z])(?:{ho})[._][a-z]+(?:[._][a-z]+)+", re.I)),
        ("danh_tinh_gps_nang_cao", re.compile(r"-?\d{1,3}\.\d+\s*,\s*-?\d{1,3}\.\d+")),
        ("danh_tinh_bien_so", re.compile(r"\b\d{2}[A-Z]{1,2}\d?-\d{3}\.?\d{2}\b")),
    ]
    # gỡ cờ của bản cơ bản khi dòng chỉ có chữ GPS mà không có tên hay toạ độ (vd "GPS tắt")
    lo = {r["file"] for r in L["manifest"]
          if not any(bt.search(r["file"]) or bt.search(r["ghi_chu"]) for _, bt in mau)
          and not re.search(r"[A-Z][a-z]+_[A-Z][a-z]+", r["file"] + " " + r["ghi_chu"])}
    FLAGS[:] = [x for x in FLAGS if not (x["quy_tac"] == "danh_tinh" and x["doi_tuong"] in lo)]
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            for quy_tac, bt in mau:
                m = bt.search(r[cot])
                if m:
                    flag("hoso", r["file"], cot, quy_tac, "cao", "Ô 2", f"{cot} chứa {m.group(0)!r}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống).
    Phần MAR chưa làm: guideline không cho ngưỡng "MAR cao", cần nhóm chốt ngưỡng trước."""
    kb_cua_clip = {r["file"].rsplit(".", 1)[0]: r["scenario"] for r in L["manifest"]}
    for clip in L["frames"]:
        kb = L["kich_ban"].get(kb_cua_clip.get(clip, ""))
        if not kb or kb["su_kien_ky_vong"].strip() in ("", "-"):
            continue                                   # kịch bản không quy định số sự kiện
        ky_vong = Counter()
        for muc in kb["su_kien_ky_vong"].split(";"):
            ten, _, so = muc.partition("=")
            ky_vong[ten.strip()] = int(so)
        da_gan = Counter(e["event"] for e in L["events"].get(clip, []))
        lech = [f"{t}: kỳ vọng {ky_vong[t]}, gán {da_gan[t]}" for t in SU_KIEN if ky_vong[t] != da_gan[t]]
        if lech:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS", f"{kb['scenario']} · " + "; ".join(lech))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]

    def thay(d: dict | None) -> bool:
        return bool(d) and d["x"] != "" and d["occluded"] == "0" and d["outside"] == "0"

    def trong(x: float, y: float, hop: list) -> bool:
        return hop[0] <= x <= hop[2] and hop[1] <= y <= hop[3]

    for img, anns in L["anh"].items():
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        ghe_tre = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in nguoi:
            at, diem = p.get("attributes", {}), L["pose"].get(p["id"], {})
            # ghế theo hông: trung điểm 12–13 nằm trong vùng ghế nào
            if all(k in diem and diem[k]["x"] != "" and diem[k]["outside"] == "0" for k in (12, 13)):
                hx = (float(diem[12]["x"]) + float(diem[13]["x"])) / 2
                hy = (float(diem[12]["y"]) + float(diem[13]["y"])) / 2
                vung = [s for s, hop in L["vung_ghe"].items() if trong(hx, hy, hop)]
                if len(vung) == 1 and at.get("seat") and vung[0] != at["seat"]:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"seat={at['seat']} nhưng hông nằm trong vùng {vung[0]}")
            if at.get("belt") == "fastened" and diem and not (thay(diem.get(6)) or thay(diem.get(7))):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1",
                     "belt=fastened nhưng hai vai 6/7 không Visible")
        for g in ghe_tre:
            x, y, w, h = g["bbox"]
            sg = g.get("attributes", {}).get("seat")
            ben_trong = [p for p in nguoi if trong(p["bbox"][0] + p["bbox"][2] / 2, p["bbox"][1] + p["bbox"][3] / 2,
                                                   [x, y, x + w, y + h])]
            for p in ben_trong:
                if p.get("attributes", {}).get("seat") != sg:
                    flag("oms", img, f"ann={p['id']};{g['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person trong box child_seat {sg} nhưng seat={p.get('attributes', {}).get('seat')}")
            co_tre = any(p.get("attributes", {}).get("age") == "child"
                         and (p in ben_trong or p.get("attributes", {}).get("seat") == sg) for p in nguoi)
            if not co_tre:
                flag("oms", img, f"ann={g['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat {sg} không có trẻ: ghế trống hay thiếu nhãn trẻ? mở ảnh")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    ngoai, nhay, doc = defaultdict(list), defaultdict(list), defaultdict(list)

    def tb_y(diem: dict, nhom: tuple) -> float | None:
        ys = [diem[i][1] for sk in nhom for i in SKELETON[sk] if i in diem]
        return statistics.mean(ys) if ys else None

    for clip, rows in L["frames"].items():
        truoc, rong = None, None
        for r in rows:
            f = int(r["frame"])
            diem = diem_dung_duoc(L, clip, f)
            if r["face_x1"] != "":
                x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
                if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x, y in diem.values()):
                    ngoai[clip].append(f)
                rong = x2 - x1
            # nhảy: skeleton dịch > 10% bề rộng mặt giữa hai frame liên tiếp (chỉ điểm có ở cả hai frame)
            if truoc is not None and rong and f not in ngoai[clip] and f - 1 not in ngoai[clip]:
                for ids in SKELETON.values():
                    chung = [i for i in ids if i in diem and i in truoc]
                    if chung and math.hypot(statistics.mean(diem[i][0] - truoc[i][0] for i in chung),
                                            statistics.mean(diem[i][1] - truoc[i][1] for i in chung)) > 0.10 * rong:
                        nhay[clip].append(f)
                        break
            mat, mui, mieng = tb_y(diem, ("mattrai", "matphai")), tb_y(diem, ("songmui",)),                 tb_y(diem, ("moingoai", "moitrong"))
            if None not in (mat, mui, mieng) and not (mat < mui < mieng):
                doc[clip].append(f)
            truoc = diem
    for clip, frames in ngoai.items():
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "thap", "Bài 3", "có điểm Visible nằm ngoài hộp mặt")
    for clip, frames in nhay.items():
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", "nhay_diem", "thap", "Bài 3", "skeleton dịch > 10% bề rộng mặt giữa hai frame")
    for clip, frames in doc.items():
        for a, b in gop_frame(frames):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3",
                 "thứ tự dọc mắt < mũi < miệng bị đảo; mặt ngửa với camera táp-lô là hợp lệ, cần mở video")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    if CANH_BAO:
        print(f"CẢNH BÁO: {len(CANH_BAO)} dòng dữ liệu bất thường (đã ghi log, không tạo cờ trong report)", file=sys.stderr)
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
