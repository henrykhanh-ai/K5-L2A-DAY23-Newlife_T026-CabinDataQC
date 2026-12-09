# Báo cáo cá nhân · Day 23

- MSSV: 2A202603070
- Họ và tên: Lê Ngọc Bích Loan
- Tên nhóm: Newlife_T026

## Phần việc và bằng chứng

**1. Kiểm chéo TODO-2 và TODO-5 (code của Khánh), task T12.**
Tôi tính lại đáp án từ CSV gốc bằng code độc lập rồi so với hàm trong `src/kiem_cabin.py`, sau đó chạy 14 ca biên có expected đặt trước.
- Trên CAB-B01, hai TODO khớp hoàn toàn với đáp án độc lập: 3 `synth_trong_test`, `ro_ri_nguoi` P002, 3 `o_thieu`; `trung_point_id` cab_1005 200-209, `occ_va_out` cab_1006 220-230, `thieu_skeleton` cab_1006 20-80, `dao_trai_phai` cab_1002 30-60.
- Các test có sẵn không gọi `todo2_*` hay `todo5_*`, nên chưa chứng minh được hai hàm này đúng ngoài một lô dữ liệu.
- 14 ca biên phát hiện 2 lỗi TODO-5 và 4 hạn chế TODO-2 (đã xử lý ở mục 2 và 4). Khánh xác nhận và cho phép tôi sửa riêng 2 lỗi TODO-5.

**2. Sửa 2 lỗi TODO-5 (đã Khánh phê duyệt), chỉ trong `todo5_bai3_cau_truc`.**

| Lỗi | Trước sửa | Sau sửa |
|---|---|---|
| `point_id` không phải số | `ValueError` tại `int()` làm dừng cả script | Dòng hỏng bị bỏ khỏi các kiểm tra và ghi vào `CANH_BAO` + log; không tạo mã cờ mới; CLI in cảnh báo ra stderr |
| Frame có hộp mặt nhưng 0 điểm | Không được kiểm (code duyệt theo khoá có trong `face_points`) | Duyệt thêm các frame có hộp mặt trong `frames.csv`; frame 0 điểm báo `thieu_skeleton` |

Quy ước khi sửa: chỉ bỏ khoảng trắng hai đầu của `point_id`, không đổi giá trị sai thành ID khác; ID phải là số nguyên ASCII trong 0-49; frame không có hộp mặt và không có điểm thì không bị coi là thiếu.

**3. Kiểm thử.** File mới `tests/test_todo2_todo5_edge_cases.py` (14 ca gốc E1-E14 + test bổ sung, đều có dữ liệu nhỏ dựng tại chỗ).

| Chỉ số | Trước sửa | Sau sửa |
|---|---|---|
| pytest toàn repo | 12 pass | 49 pass, 5 xfail (số lúc sửa 2 lỗi TODO-5; xem ghi chú các mốc bên dưới), 0 fail |
| Test mới ở bản code cũ | 19 fail (đúng 2 lỗi), 5 xfail, 17 pass | – |
| CAB-L01 bắt buộc | TP 26, FP 3, FN 0, P 89,7%, R 100%, 40/40 | giữ nguyên |
| CAB-B01 | 77 cờ (hoso 31, dms 24, oms 22) | giữ nguyên 77; CSV giống hệt từng byte |

Các mốc số test theo thời điểm (log pytest từng thời điểm, không chỉnh lại số cũ): 12 pass (code gốc); 17 pass + 5 xfail (file test mới, trước khi sửa 2 lỗi); 48 rồi 49 pass + 5 xfail (khi sửa 2 lỗi TODO-5, số nêu ở bảng trên); 52 pass + 5 xfail (sau khi thêm test bổ sung và test tích hợp trên CAB-L01/CAB-B01); 51 pass + 5 xfail (sau khi bỏ một test trùng chức năng với test kiểm mã quy tắc); 59 pass, 0 xfail (bản cuối, sau final patch). Tôi không xác định lại được chính xác 3 test nào làm số tăng từ 49 lên 52.

Hạn chế về độ ổn định: có đúng một lần chạy pytest báo 1 test FAIL (58 pass); không còn traceback, tôi chưa xác định được test nào và nguyên nhân, và chưa tái hiện được. Sau đó chạy 30 PYTHONHASHSEED cố định (0–29, lưu log đầy đủ từng lần) đều 59 pass (1.770 lượt).

Trạng thái bàn giao: nhóm A (TEAM.md, `issue_list.csv`, báo cáo cá nhân) đã push ở commit 35f70ff; nhóm B (`src/kiem_cabin.py`, `tests/test_todo2_todo5_edge_cases.py`) đã push ở commit c21926c và Khánh đã duyệt bàn giao code. Chưa merge vào main.

Bổ sung theo yêu cầu của Khánh: `tests/conftest.py` có fixture autouse `reset_qc_state`, patch `qc.FLAGS` và `qc.CANH_BAO` thành danh sách rỗng mới trước mỗi test và khôi phục sau test (kể cả khi test lỗi); thêm `tests/test_state_isolation.py` (4 test) để chứng minh fixture hoạt động. Không đổi logic production. Sau khi thêm: pytest 63 passed, 0 xfail (59 + 4 test mới); chạy lại 30 PYTHONHASHSEED (0–29) đều 63 passed (1.890 lượt), log ở thư mục mới; report CAB-L01 và CAB-B01 byte-identical với code gốc (cùng SHA256). Fixture chỉ giảm nguy cơ rò rỉ trạng thái giữa các test; nó không chứng minh nguyên nhân của lần FAIL cũ, và nguyên nhân đó vẫn chưa xác định.

Kiểm thêm trên bản sao CAB-B01 cố ý bỏ toàn bộ điểm của cab_1001 frame 11: code cũ vẫn ra 77 cờ, code mới ra 78 cờ, thêm đúng `thieu_skeleton cab_1001 11-11`.

**4. Bản sửa cuối do Khánh phê duyệt (sau 2 lỗi TODO-5).**
- `diem_dung_duoc` (giữ nguyên chữ ký) dùng `doc_point_id`: dòng `point_id` hỏng bị bỏ và ghi `CANH_BAO` (không ghi trùng), nên `main()` không còn crash khi `face_points` có `point_id="abc"` (test E15, E16).
- Căn cứ giới hạn Point ID 0-49: bảng Point ID Day 21 (slide 16), `SKELETON_CUA_DIEM` trong `src/cabin_chuan.py` và `README.md`; giới hạn này không nằm trong `docs/ma-quy-tac.md`. Chỉ nhận số nguyên ASCII (lựa chọn của tôi) để tránh đoán ID.
- TODO-2: chỉ `split` được chuẩn hoá (bỏ khoảng trắng, chữ thường) nên `" test"` vẫn bị bắt là `ro_ri_nguoi` (giữ nguyên mã). `source` không được chuẩn hoá hay đổi cách phân loại: giá trị ngoài {real, synth} (ví dụ `Real`) chỉ bị ghi cảnh báo. Lệch `manifest.csv` ↔ `chia_tap.csv`, `source` ngoài {real, synth}, `person_id` trống/không có trong `nguoi_tham_gia.csv` chỉ ghi cảnh báo, không tạo cờ hay mã quy tắc mới. 5 test xfail trước đó (E1-E5) giờ là PASS theo hành vi mới (cảnh báo thay vì cờ).
- Không sửa `src/xem.py`: công cụ xem ảnh vẫn dùng `int(point_id)`, đây là công cụ trực quan, không nằm trong checker.
- So ba mốc (A code gốc, B sau 2 lỗi TODO-5, C bản cuối): report CAB-L01 và CAB-B01 giống hệt nhau từng byte ở cả ba mốc (sau khi bỏ ký tự CR). CAB-L01: P 89,7%, R 100%, 40/40; CAB-B01: 77 cờ; chạy `main()` trên bản sao có `point_id="abc"` ra cùng 77 cờ cùng 1 cảnh báo. Không có mã quy tắc ngoài bảng chính thức (test B22).

**5. Đối soát số cờ.** Report CAB-B01 có 77 cờ do checker sinh ra; nhóm chọn 60 cờ để review; `issue_list.csv` chính thức 61 dòng gồm thêm 1 lỗi phát hiện bằng kiểm tay (theo giải thích của Khánh). Tôi chỉ đối chiếu, không sửa dòng của thành viên khác.

**6. Review 21 cờ được giao (task T20).** Đã xem ảnh/toạ độ và xác nhận 21/21 cờ; 0 cờ chưa review. Nguồn quyết định: `kiem_tra_Loan (2).csv`.
- Cờ hồ sơ (5): I-008, I-009, I-010, I-011, I-012. Cờ OMS (16): I-005, I-006, I-007, I-035, I-036, I-037, I-038, I-046, I-047, I-048, I-049, I-050, I-052, I-053, I-054, I-055.
- Đồng ý nháp: 20 `y`; không đồng ý: 1 `n`.
- Phân loại quyết định: 17 lỗi thật, 4 annotation hợp lệ (I-047, I-050, I-053, I-055). Hai cờ trùng lỗi: I-046 trùng I-005, I-049 trùng I-048; sau gộp còn 15 lỗi riêng biệt. Đây là số liệu review, không phải Precision của checker.
- I-036 (`pose_occ_out`): đồng ý đây là lỗi thật nhưng không đồng ý hướng sửa của leader (outside=1, occluded=0). Điểm 14 của #180 được nhận định vẫn nằm trong khung ảnh nhưng bị lưng ghế trước S1 che (có căn cứ ước lượng theo đối xứng với điểm 13), nên đề xuất occluded=1, outside=0 và kiểm lại toạ độ. Đây là bất đồng về hướng xử lý, không phải về việc có lỗi.
- I-054: xác định seat theo hông và dây an toàn (#247, #248 đều ở S3) nên sửa seat #246 thành S3; người ngồi nghiêng, box trải từ đầu đến hông phù hợp phần nhìn thấy nên giữ nguyên box.
- Ghế trẻ em trống (I-047, I-050, I-053, I-055): theo guideline OMS slide 17, ghế trống vẫn gán `child_seat`, không tạo person; nhãn đúng nên cờ của checker là báo nhầm.
- Vai trò của tôi là review, đề xuất xử lý và cập nhật `issue_list.csv` (chỉ dòng I-036 `viec_can_lam`); tôi không sửa annotation nguồn.

## Điều rút ra

Qua Day 23, em hiểu rằng checker phát hiện cảnh báo không có nghĩa annotation chắc chắn có lỗi. Khi kiểm tra các cờ I-047, I-050, I-053 và I-055, em nhận thấy ghế trẻ em trống vẫn là trường hợp hợp lệ theo guideline, vì vậy không cần tạo thêm person hoặc sửa annotation.

Ở I-054, em học được rằng việc xác định seat cần dựa vào vị trí hông và các annotation liên quan, thay vì chỉ nhìn vị trí đầu hoặc bounding box. Với I-036, em và leader cùng xác định annotation có lỗi nhưng khác nhau về hướng xử lý. Em đề xuất giữ occluded=1 và outside=0 dựa trên nhận định điểm bị lưng ghế che, đồng thời ghi rõ đây là nhận định có căn cứ ước lượng.

Trong quá trình kiểm chéo TODO-2 và TODO-5, em nhận ra kết quả tốt trên dữ liệu sạch chưa đủ để chứng minh checker có độ bền cao. Các trường hợp point_id không hợp lệ và frame mất toàn bộ skeleton đã giúp em hiểu rõ hơn vai trò của kiểm thử trường hợp biên và regression test.

Sau khi sửa lỗi, các kết quả CAB-L01 và CAB-B01 được giữ nguyên. Tuy nhiên, vẫn còn một lần pytest thất bại mà em chưa xác định được nguyên nhân. Đây là hạn chế cần tiếp tục tìm hiểu và cũng là bài học về việc lưu đầy đủ log kiểm thử ngay từ lần chạy đầu tiên.

Qua bài lab, em hiểu rằng đảm bảo chất lượng dữ liệu AI không chỉ là phát hiện lỗi mà còn cần kiểm chứng bằng chứng, kiểm tra chéo, đánh giá giới hạn của công cụ và đưa ra quyết định có thể giải thích được.
