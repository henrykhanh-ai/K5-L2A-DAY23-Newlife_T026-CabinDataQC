# Báo cáo cá nhân · Day 23

- MSSV: 2A202603055
- Họ và tên: Nguyễn Duy Khánh
- Tên nhóm: Newlife_T026

## Phần việc và bằng chứng

TODO-1…7 và quy tắc tuỳ chọn trong `src/kiem_cabin.py`; `ket-qua/prompt_ai.md` và `tests/test_ear_prompt.py`; review cờ có `nguoi_xu_ly=Khánh` trong `ket-qua/issue_list.csv`. Code do AI hỗ trợ viết theo Master Prompt của tôi; tôi duyệt từng TODO, chốt ngưỡng và cách xử lý trước khi chạy, và cho Codex review chéo trước khi nhận kết quả.

Review 13 cờ phần mình (I-003, I-004, I-016…I-023, I-044, I-045, I-061): 13 lỗi thật, gộp còn 8 lỗi riêng biệt. Mở ảnh xác nhận I-004, I-021 (chớp mắt bị gán sự kiện eyes_closed), I-020 (`cab_1004` frame 92–109 ghi open nhưng mắt nhắm như frame 85) và I-061; các cờ còn lại chứng minh bằng bảng `events.csv`, `frames.csv`, `kich_ban.csv`. Chốt quyết định lô Hold có điều kiện trong `report/team/group_report.md`.

## Điều rút ra

**Kiểm chéo bắt được quyết định sai của AI.** Phần review cờ của nhóm có dùng AI hỗ trợ soạn quyết định nháp, và kiểm chéo đã bắt được hai quyết định sai. Ở I-060 (`cab_1006` frame 122–188), nháp kết luận cờ `thu_tu_doc` là lỗi thật vì "mặt nhìn thẳng" khi xem một frame mẫu, nhưng Quân tra cột `head` trong `frames.csv` thấy cả 67 frame đều `head=up`. Người ngửa mặt trước camera táp-lô thì môi nằm gần mắt là hợp lệ. Ở I-056 (`cab_1007` frame 90), nháp ghi sai điểm cần sửa (điểm 1 thay vì điểm 11, x=851.9 nằm ngoài hộp mặt 525–774); nếu sửa theo nháp thì lỗi thật vẫn còn. Tôi rút ra rằng quyết định dựa trên một ảnh tĩnh phải đối chiếu thêm các cột dữ liệu liên quan (`head`, toạ độ điểm) trước khi chốt. Với các quy tắc tôi viết, tôi sẽ sửa `thu_tu_doc` để bỏ qua frame `head=up`, và giữ bước kiểm chéo của người thứ hai cho mọi quyết định có AI hỗ trợ.

**Lỗi bỏ lọt ngoài danh sách cờ.** Qua I-061 ở `cab_1008`, frame 127–173, tôi rút ra rằng không có cờ tự động chưa có nghĩa là dữ liệu đúng. Khi nhóm kiểm tay mẫu ngoài cờ, cột `mouth` trong `frames.csv` xen kẽ `talk`/`closed`, trong khi MAR khoảng 1,0 kéo dài và `events.csv` không có sự kiện `yawn`. Tôi đã mở ảnh frame 150 rồi xem lại video `cab_1008.mp4` đoạn frame 116–182: miệng há tròn liên tục từ khoảng frame 128 tới 170 và khép lại ở frame 176, đúng là một lần ngáp kéo dài chứ không phải nói chuyện. Lỗi này bị lọt vì phần quy tắc tuỳ chọn trong `src/kiem_cabin.py` chưa triển khai kiểm tra MAR, còn đối chiếu sự kiện với nhãn frame không phát hiện được khi nhãn miệng cũng sai. Vì vậy nhóm đã ghi I-061 với hướng sửa gán `mouth=yawn` cho đoạn 127–173 và thêm sự kiện yawn; đây cũng là lý do Ô 4 chọn Hold có điều kiện, kèm yêu cầu thêm quy tắc MAR và kiểm tay một mẫu mới ngoài cờ trước khi giao lô.

**Vai trò của AI và của người.** Trong bài này tôi dùng AI để viết code, soạn quyết định nháp và review chéo, nhưng người luôn là chốt kiểm tra và quyết định cuối cùng: mọi quyết định trong `issue_list.csv` đều được thành viên phụ trách mở ảnh hoặc tra bảng xác nhận, và hai quyết định sai của AI (I-056, I-060) bị chính người kiểm chéo phát hiện và sửa. Tôi không coi kết quả của bất kỳ công cụ nào, kể cả AI hay script, là đáp án nếu chưa có bằng chứng do người kiểm lại.
