# Báo cáo cá nhân · Day 23

- MSSV: 2A202603035
- Họ và tên: Nguyễn Việt Quân
- Tên nhóm: Newlife_T026

## Phần việc và bằng chứng

Chạy lại script và `pytest`; review cờ có `nguoi_xu_ly=Quân` (EAR, mặt nạ dây, vị trí điểm Bài 3) trong `ket-qua/issue_list.csv`.

Đã kiểm 13/13 cờ được giao (xem `kiem_tra_Quan.csv`), đồng ý 11, không đồng ý 2:

- EAR (Bài 3 × nhãn): I-024 (cab_1003, mắt trái tụt EAR 154-171), I-025 (cab_1004, eye=open nhưng EAR thấp 92-109, trùng I-020).
- Mặt nạ dây OMS: I-030 (#117 thiếu mặt nạ chéo), I-031 (#132 trùng #131), I-032 (#146 phủ cổ tay), I-033 và I-034 (hợp lệ, lỗi thật là I-051 và I-054), I-051 (#219 belt → unknown).
- Vị trí điểm: I-057 (cab_1001 f180), I-058 và I-059 (trùng I-026). Không đồng ý I-056 và I-060, xem phần dưới.

## Điều rút ra

Hai cờ nháp sai khi mở ảnh và tra dữ liệu. Thứ nhất, I-056 (cab_1007 frame 90) nháp ghi "điểm 1 (lông mày trái)", nhưng điểm lệch ra ngoài hộp mặt là điểm 11 (sống mũi, x=851.9) trong `face_points.csv`; điểm 1 vẫn đúng chỗ. Nếu sửa theo nháp thì sẽ đặt lại nhầm điểm và lỗi thật vẫn còn. Thứ hai, I-060 (cab_1006 122-188) nháp ghi lỗi thật vì "mặt nhìn thẳng", nhưng `frames.csv` có đủ 67 frame đều `head=up`, nên môi gần mắt là hợp lệ; mình đề xuất đổi thành hop_le.

Cờ cần kiểm tay nhất là I-024 (cab_1003, mắt trái tụt EAR trong khi mắt phải mở): script chỉ biết EAR thấp, không biết nguyên nhân (lóa kính, điểm đặt sai hay nháy một mắt thật). Ảnh f160 có vệt lóa cạnh kính trái, nhưng mình chưa kết luận được từ ảnh tĩnh, nên sẽ mở video đoạn 154-171 trước khi sửa điểm hoặc nhãn. Một chỗ có thể bỏ lọt: các cờ nhảy điểm (I-058, I-059) chỉ là hệ quả của lỗi đảo trái/phải I-026; sửa I-026 xong cần chạy lại script để chắc hai cờ này biến mất.
