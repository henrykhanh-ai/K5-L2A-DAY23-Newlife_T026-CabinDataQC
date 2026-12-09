# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Newlife_T026 (Nguyễn Thị Thúy An, Nguyễn Duy Khánh)   Ngày: ……   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Số liệu mục 1 lấy từ `ket-qua/report_CAB-B01.csv` do `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sinh ra. Chạy lại lệnh này trước khi nộp và cập nhật nếu số đổi.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest, 56 phiếu, 110 người, 354 dòng chia tập | 31 | 28 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 24 | 13 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 22 | 12 |

Tổng 77 cờ, trong đó 22 cờ đến từ quy tắc tuỳ chọn (+). Trên lô luyện CAB-L01 (có đáp án), phần bắt buộc đạt precision 89.7%, recall 100% (26/26).

## 2. Người xem gì
- Đã mở ảnh/video: … cờ (cách chọn: tất cả 12 cờ OMS mức cao + mẫu các phần còn lại; tổng ít nhất 20 cờ). Danh sách: `ket-qua/issue_list.csv`.
- Trong số đã mở: … lỗi thật, … hợp lệ  ->  precision ước lượng = … %.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): … mục, thấy … lỗi -> ước lượng lỗi lọt ≈ …

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: box lỏng hoặc lệch nhưng vẫn đúng lớp; người hoặc vật không được gán nhãn (script chỉ kiểm nhãn đã có); mặt nạ dây tô cả phần bị che mà không phủ cổ tay; nhãn `head`/`gaze` sai nhưng vẫn thuộc tập giá trị hợp lệ; EAR thấp do lóa kính và do nhắm mắt thật cho cùng một cờ.
- Quy tắc còn báo nhầm (đo trên CAB-L01): `thieu_mat_na` 2 cờ nhầm (lỗi thật ở đó là ghế/belt); `su_kien_vs_frame` 1 cờ trên sự kiện ngắn; `ghe_tre_khong_tre` cờ cả ghế trẻ em trống hợp lệ (mức thấp, chỉ là câu hỏi, phải mở ảnh); `lech_kich_ban` 2 cờ không khớp đáp án; `seat_theo_hong` 1 cờ nhầm; `nhay_diem` 2 cờ ở `cab_9002` frame 160 và 191 (skeleton dịch một bước rồi giữ vị trí mới, có thể là đầu chuyển động thật). Trên CAB-B01, `thu_tu_doc` cờ cả đoạn `cab_1006 122-188` (mặt ngửa có thể hợp lệ) và `nhay_diem` ở `cab_1002` 30, 61 trùng biên đoạn `dao_trai_phai`. Hướng sửa: …
- (Nhóm bổ sung sau khi review: quy tắc nào trên CAB-B01 có nhiều cờ hợp lệ.)

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: ……
- Lý do (dẫn mã issue): ……
- Việc phải xong trước khi gửi khách: ……
