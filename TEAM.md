# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: Newlife_T026
- Level/lớp: K5-L2A
- URL fork public: https://github.com/henrykhanh-ai/K5-L2A-DAY23-Newlife_T026-CabinDataQC
- Công cụ AI: code viết với AI hỗ trợ (Claude), Khánh duyệt từng TODO và chốt ngưỡng; review chéo bằng Codex; mọi quyết định trong `issue_list.csv` do thành viên phụ trách xác nhận.

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603055 | Nguyễn Duy Khánh | Team Leader, AI/Technical Lead: TODO-1…7, quy tắc tuỳ chọn, `prompt_ai.md`, review cờ DMS sự kiện | Nguyễn Việt Quân |
| 2A202603035 | Nguyễn Việt Quân | Backend, QC automation: chạy lại script và test, review cờ EAR, mặt nạ dây, vị trí điểm Bài 3 | Nguyễn Duy Khánh |
| 2A202603094 | Nguyễn Thị Thúy An | Data Quality Lead: review cờ danh tính, chia tập, ma trận, Bài 3 cấu trúc; nghiệm thu issue list | Lê Ngọc Bích Loan |
| 2A202603070 | Lê Ngọc Bích Loan | Data Production Lead: review cờ phiếu đồng ý, OMS Bài 1 và Bài 4; chia cờ cho nhóm; kiểm chéo TODO-2/5 (code của Khánh), sửa 2 lỗi TODO-5, thêm regression test và fixture cô lập trạng thái test | Nguyễn Thị Thúy An |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Duy Khánh, Nguyễn Việt Quân | `src/kiem_cabin.py`, `tests/`, `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Cả nhóm (theo cột `nguoi_xu_ly`) | `ket-qua/issue_list.csv`, `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Thị Thúy An, Nguyễn Duy Khánh | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Nguyễn Duy Khánh, Lê Ngọc Bích Loan | `git status`, danh sách tệp theo `SUBMISSION.md` |
