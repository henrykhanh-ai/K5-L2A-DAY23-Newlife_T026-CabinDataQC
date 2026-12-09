# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Newlife_T026 (Nguyễn Thị Thúy An, Nguyễn Duy Khánh)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Số liệu mục 1 lấy từ `ket-qua/report_CAB-B01.csv` do `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sinh ra. Chạy lại lệnh này trước khi nộp và cập nhật nếu số đổi.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 354 dòng chia tập | 31 | 28 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 24 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 22 | 12 |

Tổng 77 cờ, trong đó 22 cờ đến từ quy tắc tuỳ chọn (+). Trên lô luyện CAB-L01 (có đáp án), phần bắt buộc đạt precision 89.7%, recall 100% (26/26).

## 2. Người xem gì
- Đã mở ảnh/video: 60 cờ trên 77 (cách chọn: tất cả 12 cờ OMS mức cao + mẫu các phần còn lại, gồm cả cờ quy tắc tuỳ chọn; mỗi quy tắc có ít nhất một cờ được mở). Cờ hồ sơ được kiểm bằng tên bảng, khoá dòng và tên cột. Danh sách: `ket-qua/issue_list.csv` (I-001…I-060).
- Trong số đã mở: 53 lỗi thật, 7 hợp lệ  ->  precision ước lượng = 88% (53/60). Gộp các cờ cùng trỏ một lỗi thì còn 41 lỗi riêng biệt (12 cờ trùng ghi "Trùng I-xxx" ở cột viec_can_lam). Bảy cờ hợp lệ: 4 ghế trẻ em trống (I-047, I-050, I-053, I-055), 2 cờ `thieu_mat_na` mà nguyên nhân thật nằm ở thuộc tính khác (I-033 → I-051, I-034 → I-054) và 1 cờ `thu_tu_doc` khi người ngửa mặt (I-060, cả 67 frame head=up).
- Kiểm chéo trong nhóm: An xác nhận 14/14 cờ; Loan 20/21 (I-036 đổi hướng sửa: điểm 14 nằm trong ảnh, bị ghế che); Quân 11/13 (I-056 điểm lệch là điểm 11 chứ không phải điểm 1; I-060 đổi thành hợp lệ); Khánh mở ảnh xác nhận I-004, I-020, I-021, I-061.
- Mẫu kiểm tay ngoài cờ: 8 ảnh OMS không có cờ (ảnh 2, 6, 11, 14, 20, 25, 30, 35) và clip DMS duy nhất không có cờ (`cab_1008`), tổng 9 mục. Thấy 1 lỗi: `cab_1008` 127–173 miệng há rộng kéo dài (MAR ~1,0) nhưng nhãn mouth xen kẽ talk/closed, không có sự kiện yawn (I-061). 8 ảnh OMS không thấy lỗi rõ ở mức xem toàn ảnh -> ước lượng lỗi lọt ≈ 1/9 mục mẫu; mẫu nhỏ nên đây chỉ là chỉ báo.
- Cờ còn cần mở video để chắc chắn: I-024 (chỉ mắt trái tụt EAR, ảnh f160 có vệt lóa cạnh kính trái).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: nhãn mouth sai khi miệng há kéo dài (chưa có quy tắc MAR, đã lọt ở `cab_1008`, I-061); box lỏng hoặc lệch nhưng vẫn đúng lớp; người hoặc vật không được gán nhãn (script chỉ kiểm nhãn đã có); mặt nạ dây tô cả phần bị che mà không phủ cổ tay; nhãn `head`/`gaze` sai nhưng vẫn thuộc tập giá trị hợp lệ; EAR thấp do lóa kính và do nhắm mắt thật cho cùng một cờ.
- Quy tắc còn báo nhầm (đo trên CAB-L01): `thieu_mat_na` 2 cờ nhầm (lỗi thật ở đó là ghế/belt); `su_kien_vs_frame` 1 cờ trên sự kiện ngắn; `ghe_tre_khong_tre` cờ cả ghế trẻ em trống hợp lệ (mức thấp, chỉ là câu hỏi, phải mở ảnh); `lech_kich_ban` 2 cờ không khớp đáp án; `seat_theo_hong` 1 cờ nhầm; `nhay_diem` 2 cờ ở `cab_9002` frame 160 và 191 (skeleton dịch một bước rồi giữ vị trí mới, có thể là đầu chuyển động thật). Trên CAB-B01, `thu_tu_doc` cờ cả đoạn `cab_1006 122-188` dù frames.csv ghi head=up (hợp lệ, I-060): quy tắc nên bỏ qua frame head=up và `nhay_diem` ở `cab_1002` 30, 61 trùng biên đoạn `dao_trai_phai`. Hướng sửa: thêm quy tắc MAR có ngưỡng nhóm chốt; `thu_tu_doc` bỏ qua frame head=up; `thieu_mat_na` báo kèm thuộc tính nghi ngờ (seat, belt) thay vì chỉ báo thiếu mặt nạ; `ghe_tre_khong_tre` giữ mức thấp vì cần người mở ảnh.
- Trên CAB-B01 sau review: cờ hợp lệ tập trung ở `ghe_tre_khong_tre` (4/5 cờ là ghế trống), `thieu_mat_na` (2/3 cờ có nguyên nhân khác) và `thu_tu_doc` (1/1, người ngửa mặt).

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold có điều kiện** — chưa giao lô; mở Hold khi đủ các điều kiện dưới. Nếu QC lại mẫu mới vẫn thấy lỗi nhãn ngoài danh sách thì chuyển sang Rework.
- Lý do (dẫn mã issue):
  - Chặn giao vì hồ sơ và pháp lý: phiếu đã rút I-009 (P021, 5 clip), phiếu do nhân viên tick I-010, phiếu thiếu ô `rut_lai` I-012, chưa có phiếu I-008, phiếu sai người I-011; lộ danh tính I-001, I-040 (tên thật trong tên file), I-002, I-039 (toạ độ), I-043 (biển số); chia tập sai I-013 (synthetic trong test), I-014 (P002 ở cả train và test); ma trận thiếu ô khau_trang × nang_gat I-015.
  - Lỗi nhãn nhiều nhưng khoanh vùng được: lỗi thật ở cả 8/8 clip DMS và 14/40 ảnh OMS, mỗi lỗi đã có vị trí và việc sửa cụ thể trong `ket-qua/issue_list.csv` (41 lỗi riêng biệt), nên sửa theo danh sách được mà chưa cần gán nhãn lại từ đầu.
  - Đã có lỗi lọt ngoài cờ (I-061, `cab_1008` mouth/yawn), nên chỉ sửa đúng danh sách là chưa đủ để giao.
- Việc phải xong trước khi gửi khách:
  1. Loại toàn bộ clip của P021 (I-009); xin lại phiếu tự tick của P045 (I-010) và phiếu đủ 6 ô của P026 (I-012); nhận phiếu của P035 (I-008); sửa consent_id cab_2094 thành C002 (I-011).
  2. Đổi tên file chứa họ tên, xoá toạ độ và biển số trong ghi_chu (I-001, I-002, I-039, I-040, I-043).
  3. Chia lại tập theo người, đưa synthetic ra khỏi test (I-013, I-014); thu thêm clip thật cho ô khau_trang × nang_gat và hai ô thiếu dem_ir, ham (I-015).
  4. Sửa toàn bộ lỗi nhãn DMS và OMS theo cột `viec_can_lam` của `issue_list.csv`.
  5. Thêm quy tắc MAR vào script, chạy lại `python src/kiem_cabin.py lo/CAB-B01`, rồi QC tay một mẫu mới ngoài cờ (ít nhất 10 ảnh OMS và mọi clip DMS). Mẫu mới sạch thì Release; còn lỗi ngoài danh sách thì chuyển Rework.
