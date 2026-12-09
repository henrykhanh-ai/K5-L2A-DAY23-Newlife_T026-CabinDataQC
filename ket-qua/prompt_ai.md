# Quy tắc nhờ AI viết: EAR đối chiếu nhãn mắt (TODO-4)

Nhóm Newlife_T026 · K5-L2A · Day 23. Trợ lý AI: Claude (Claude Code). Chỉ đưa cho AI tên cột, quy ước điểm và dữ liệu giả lập; không đưa ảnh hay video.

## Prompt đã dùng (mẫu 4 phần)

**1. Dữ liệu vào**
- `dms/frames.csv`: cột `clip, frame, eye, ...`; `eye` thuộc `open | half | closed | occluded`; 30 fps.
- `dms/face_points.csv`: cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`. Toạ độ pixel; `x` trống hoặc `outside=1` thì bỏ điểm đó (hàm có sẵn `diem_dung_duoc(L, clip, frame)` trả `{point_id: (x, y)}`).
- Đã nạp sẵn trong `L["frames"][clip]` (đã sắp theo frame) và `L["diem"][(clip, frame)]`.

**2. Quy tắc** (chép từ docstring TODO-4 và `cabin_chuan.py`, không để AI tự chọn ngưỡng)
- Trái/phải tính theo ảnh. Mắt 8 điểm: `mattrai` 14–21, `matphai` 22–29. EAR dùng 6 điểm: khoé 14 và 18, cặp đứng 15–21 và 17–19 (mắt phải: 22 và 26; 23–29, 25–27). Dùng sẵn `ear_mat(diem, "mattrai")`.
- Mức "mắt mở" của **từng clip, từng mắt** = trung vị EAR ở các frame `eye=open` của chính clip đó.
- Cờ một đoạn **từ 5 frame liên tiếp** có `eye=open` mà EAR **< 45%** mức mở. Hai mắt xét riêng.
- Không dùng ngưỡng chung 0,2: người đeo kính có EAR lúc mở thấp hơn.

**3. Kết quả ra**
- Mỗi đoạn một dòng report: `phan=dms`, `doi_tuong=<clip>`, `vi_tri="<start>-<end>"` (tính cả hai đầu), `quy_tac=ear_vs_nhan`, `muc=cao`, `bai="DMS × Bài 3"`, `chi_tiet` ghi mắt, ngưỡng và số frame.
- Gọi `flag(...)` có sẵn; dùng `runs()` của `cabin_chuan` để lấy các đoạn liên tiếp.

**4. Ràng buộc**
- Chỉ thư viện chuẩn (`statistics`) và hàm có sẵn trong `cabin_chuan.py`; không đọc ảnh hay video; dưới 25 dòng.
- Không hard-code tên clip, frame hay ngưỡng ngoài 0,45 và 5 frame.
- Mỗi cờ là câu hỏi cho người kiểm (nhãn sai hay điểm Bài 3 sai do lóa kính), không tự sửa nhãn.

## Thử trước khi tin

Bộ thử: [tests/test_ear_prompt.py](../tests/test_ear_prompt.py). Mỗi ca là một clip giả 60 frame. Toạ độ 8 điểm mỗi mắt được dựng sao cho EAR = chiều cao / 30. Lệnh:

```
.\.venv\Scripts\python.exe -m pytest tests/test_ear_prompt.py -q -s
```

| Ca | Dựng dữ liệu | Kỳ vọng | Số cờ thực tế |
|---|---|---|---|
| S1 | EAR mở 0,30; frame 20–29 EAR 0,05, nhãn vẫn `open` | có cờ | 2 (20-29, mỗi mắt một cờ) |
| S2 | Đúng 5 frame (30–34), EAR = 43% mức mở: sát dưới cả hai biên (5 frame, 45%) | có cờ | 2 (30-34) |
| S3 | Người đeo kính, EAR mở 0,20; frame 10–17 EAR 0,06 | có cờ | 2 (10-17) |
| S4 | Chỉ mắt trái thấp ở frame 40–47, mắt phải bình thường | có cờ | 1 (40-47) |
| S5 | Đoạn thấp chạm cuối clip (52–59) | có cờ | 2 (52-59) |
| D1 | Mở bình thường, EAR dao động 0,29–0,31 | 0 cờ | 0 |
| D2 | Đeo kính, EAR mở 0,18 suốt clip (ngưỡng chung 0,2 sẽ cờ nhầm cả clip) | 0 cờ | 0 |
| D3 | Chớp mắt 4 frame (dưới 5 frame) | 0 cờ | 0 |
| D4 | Nhắm 10 frame và nhãn ghi `closed` | 0 cờ | 0 |
| D5 | Nheo mắt 10 frame, EAR = 47% mức mở (sát trên ngưỡng 45%) | 0 cờ | 0 |

Kết quả: **5/5 ca sai có cờ đúng khoảng frame, 5/5 ca đúng 0 cờ** (pytest: 2 passed). Test kiểm chính xác khoảng frame và số mắt của từng ca sai.

Kiểm bộ thử có đủ chặt không: thay ngưỡng 0,45 trong code bằng 0,41 thì ca S2 bị bỏ lọt; thay bằng 0,49 thì ca D5 bị cờ nhầm. Cả hai biến thể đều làm test fail, nên bộ thử bắt được sai lệch ở ngưỡng.

Trên dữ liệu thật của bài:
- Lô luyện CAB-L01: 2 cờ, cùng đoạn `cab_9004 142-159` (mỗi mắt một cờ), trúng lỗi "eye ghi open trong khi mắt nhắm thật". Clip đeo kính `cab_9002` không bị cờ. Precision/recall bắt buộc của cả script giữ ở 86.7% / 100%.
- Lô chấm CAB-B01: 3 cờ, `cab_1003 154-171` và `cab_1004 92-109` (hai mắt). Ảnh để kiểm: `ket-qua/issue/xem_cab_1003_ear.png`, `xem_cab_1004_ear.png`.

## Chỗ đã phải xem lại trong code AI viết

- Bản thử đầu dùng ca biên S2 = EAR 0,05 và D5 = 50% mức mở. Review chéo (Codex) chỉ ra bộ này vẫn pass khi ngưỡng sai thành 49%. Nhóm đổi S2 thành 43% và D5 thành 47% để kẹp sát ngưỡng 45%, rồi chạy lại để ra kết quả ở trên.

- Ca S1, S2, S3, S5 ra 2 cờ cho một lỗi vì mỗi mắt được báo riêng đúng như quy tắc. Grader không phạt cờ trùng cùng một lỗi, nên nhóm giữ nguyên; người kiểm chỉ mở một lần cho mỗi đoạn.
- Ca S5 kiểm hàm `runs()` có đóng đoạn chạm frame cuối; code xử lý đúng, không cần sửa.
- Ca D2 xác nhận lý do không dùng ngưỡng chung: với ngưỡng 0,2, cả 60 frame của ca này sẽ bị cờ.
- Giới hạn còn lại: nếu một clip gần như không có frame `eye=open`, trung vị lấy từ rất ít frame và ngưỡng có thể lệch; quy tắc bỏ qua clip không có frame mở nào. EAR thấp do lóa kính và EAR thấp do mắt nhắm thật cho cùng một cờ, người kiểm phải mở video để phân biệt.
