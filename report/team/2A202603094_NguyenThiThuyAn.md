# Báo cáo cá nhân · Day 23

- MSSV: 2A202603094
- Họ và tên: Nguyễn Thị Thúy An
- Tên nhóm: Newlife_T026

## Phần việc và bằng chứng

Review cờ có `nguoi_xu_ly=An` (danh tính, chia tập, ma trận, Bài 3 cấu trúc) trong `ket-qua/issue_list.csv`; nghiệm thu issue list; tổng hợp Ô 4.

Đã kiểm 14/14 cờ được giao, đồng ý cả 14 (xem `kiem_tra_An.csv`):

- Hồ sơ danh tính: I-001, I-002, I-039, I-040, I-043, đối chiếu từng dòng `manifest.csv` (cột `file`, `ghi_chu`). I-041 trùng I-001, I-042 trùng I-002.
- Chia tập và ma trận: I-013 (syn_0001-0003 ở test), I-014 (P002 có clip ở cả train và test), I-015 (đếm lại clip real: khau_trang × nang_gat = 0, dem_ir = 7, ham = 8, mục tiêu 10).
- Bài 3 (face_points): I-026 (cab_1002, trái/phải đảo), I-027 (cab_1005, trùng điểm 20), I-028 (cab_1006, điểm 27 vừa occluded vừa outside), I-029 (cab_1006, thiếu longmayphai). Mở ảnh f45 và f50, đồng thời đếm lại trong `face_points.csv`: các khoảng frame 30-60, 200-209, 220-230, 20-80 đều khớp.

## Điều rút ra

Cờ I-026 (cab_1002, đảo trái/phải) cần mở ảnh mới chắc chắn: ở frame 45 các điểm xanh (nhãn "trái ảnh") nằm bên phải ảnh. Script so trung bình x của mattrai với matphai, rồi mình tính lại độc lập từ `face_points.csv` và ra đúng đoạn 30-60. Vì vậy cách sửa là gán lại điểm trong khoảng này, không xoá frame.

Có hai điểm có thể bỏ lọt hoặc cần lưu ý. Thứ nhất, I-001 ghi vị trí `file+ghi_chu` nhưng `ghi_chu` của dòng đó trống, lỗi thật chỉ nằm ở cột `file`. Thứ hai, các cờ `danh_tinh_*_nang_cao` (I-039, I-040, I-043) chỉ bắt được mẫu đã biết (họ phổ biến chữ thường, toạ độ không có chữ GPS, biển số kiểu 30A-512.34), nên các dạng khác như tên viết tắt hay biển số định dạng lạ vẫn có thể lọt. Trước Day 24 mình sẽ rà thêm cột `ghi_chu` bằng mắt cho các dòng không bị cờ.
