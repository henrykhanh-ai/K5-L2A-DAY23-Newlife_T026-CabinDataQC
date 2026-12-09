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
- Đã mở ảnh/video: 60 cờ trên 77 (cách chọn: tất cả 12 cờ OMS mức cao + mẫu các phần còn lại, gồm cả cờ quy tắc tuỳ chọn; mỗi quy tắc có ít nhất một cờ được mở). Cờ hồ sơ được kiểm bằng tên bảng, khoá dòng và tên cột. Danh sách: `ket-qua/issue_list.csv` (I-001…I-060).
- Trong số đã mở: 53 lỗi thật, 7 hợp lệ  ->  precision ước lượng = 88% (53/60). Gộp các cờ cùng trỏ một lỗi thì còn 41 lỗi riêng biệt (12 cờ trùng ghi "Trùng I-xxx" ở cột viec_can_lam). Bảy cờ hợp lệ: 4 ghế trẻ em trống (I-047, I-050, I-053, I-055), 2 cờ `thieu_mat_na` mà nguyên nhân thật nằm ở thuộc tính khác (I-033 → I-051, I-034 → I-054) và 1 cờ `thu_tu_doc` khi người ngửa mặt (I-060, cả 67 frame head=up).
- Kiểm chéo trong nhóm: An xác nhận 14/14 cờ; Loan 20/21 (I-036 đổi hướng sửa: điểm 14 nằm trong ảnh, bị ghế che); Quân 11/13 (I-056 điểm lệch là điểm 11 chứ không phải điểm 1; I-060 đổi thành hợp lệ); Khánh mở ảnh xác nhận I-004, I-020, I-021, I-061.
- Mẫu kiểm tay ngoài cờ: 8 ảnh OMS không có cờ (ảnh 2, 6, 11, 14, 20, 25, 30, 35) và clip DMS duy nhất không có cờ (`cab_1008`), tổng 9 mục. Thấy 1 lỗi: `cab_1008` 127–173 miệng há rộng kéo dài (MAR ~1,0) nhưng nhãn mouth xen kẽ talk/closed, không có sự kiện yawn (I-061). 8 ảnh OMS không thấy lỗi rõ ở mức xem toàn ảnh -> ước lượng lỗi lọt ≈ 1/9 mục mẫu; mẫu nhỏ nên đây chỉ là chỉ báo.
- Cờ còn cần mở video để chắc chắn: I-024 (chỉ mắt trái tụt EAR, ảnh f160 có vệt lóa cạnh kính trái).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: nhãn mouth sai khi miệng há kéo dài (chưa có quy tắc MAR, đã lọt ở `cab_1008`, I-061); box lỏng hoặc lệch nhưng vẫn đúng lớp; người hoặc vật không được gán nhãn (script chỉ kiểm nhãn đã có); mặt nạ dây tô cả phần bị che mà không phủ cổ tay; nhãn `head`/`gaze` sai nhưng vẫn thuộc tập giá trị hợp lệ; EAR thấp do lóa kính và do nhắm mắt thật cho cùng một cờ.
- Quy tắc còn báo nhầm (đo trên CAB-L01): `thieu_mat_na` 2 cờ nhầm (lỗi thật ở đó là ghế/belt); `su_kien_vs_frame` 1 cờ trên sự kiện ngắn; `ghe_tre_khong_tre` cờ cả ghế trẻ em trống hợp lệ (mức thấp, chỉ là câu hỏi, phải mở ảnh); `lech_kich_ban` 2 cờ không khớp đáp án; `seat_theo_hong` 1 cờ nhầm; `nhay_diem` 2 cờ ở `cab_9002` frame 160 và 191 (skeleton dịch một bước rồi giữ vị trí mới, có thể là đầu chuyển động thật). Trên CAB-B01, `thu_tu_doc` cờ cả đoạn `cab_1006 122-188` dù frames.csv ghi head=up (hợp lệ, I-060): quy tắc nên bỏ qua frame head=up và `nhay_diem` ở `cab_1002` 30, 61 trùng biên đoạn `dao_trai_phai`. Hướng sửa: …
- (Nhóm bổ sung sau khi review: quy tắc nào trên CAB-B01 có nhiều cờ hợp lệ.)

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: ……
- Lý do (dẫn mã issue): ……
- Việc phải xong trước khi gửi khách: ……
