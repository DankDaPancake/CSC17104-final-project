# LLM Usage Log

Tài liệu này ghi nhận việc sử dụng các công cụ LLM trong quá trình thực hiện đồ án cuối kỳ môn **CSC17104 – Lập trình cho Khoa học Dữ liệu**.

## Quy tắc ghi nhận
Mỗi khi sử dụng LLM cho ý tưởng, thiết kế kế hoạch, viết mã, gỡ lỗi hoặc rà soát tài liệu, thành viên cần ghi rõ:
- **Ngày**
- **Thành viên**
- **Công cụ / Mô hình**
- **Mục đích sử dụng**
- **Kiểm chứng / Chỉnh sửa của thành viên**

---

## Nhật ký

| Ngày | Thành viên | Công cụ | Mục đích sử dụng | Kiểm chứng & chỉnh sửa |
|---|---|---|---|---|
| 2026-11-21 | Đăng | Claude / Antigravity | Lên kế hoạch đồ án, lập lộ trình khởi động 21–24/11 và tạo khung repository ban đầu (`README.md`, `environment.yml`, `.gitignore`, notebook mẫu). | Đã rà soát cấu trúc thư mục, điều chỉnh lịch theo deadline 15/12 cho nhóm 3 người. |
| 2026-11-25 | Hiếu | Claude Code (Claude Opus 5.5) | Kiểm tra nguồn/giấy phép VietJobs, viết thiết kế + kế hoạch, cài đặt `src/cleaning.py`, `src/modeling.py`, sinh notebook 01–08 và nhận xét tự động. | Cần thành viên đọc lại kết quả, viết lại nhận xét/kết luận bằng lời của mình, kiểm chứng số liệu trong notebook. |
| 2026-11-29 | Nhóm drn<5 | Gemini 4 Neon, GPT 6.2 Sol | Gemini rà soát tiến độ theo rubric. GPT chỉnh mã, kiểm thử, notebook, báo cáo và slide theo các điểm P0/P1. | Đối chiếu với đầu ra notebook và pytest. Thành viên tự viết nhận xét và phản tư cá nhân theo mẫu TODO. |
| 2026-12-08 | Đăng | Codex (GPT 6.2 Sol) | Trao đổi từng đoạn Q1–Q2, đối chiếu số liệu, góp ý cách diễn đạt, hỗ trợ biểu đồ và gợi ý kiểm tra các nhóm có vẻ khác biệt. | Đăng chọn ví dụ, viết nhận xét và kết luận Q1–Q2, rồi nêu trải nghiệm và bài học trong phần phản tư. Codex góp ý câu chữ và đồng bộ notebook với báo cáo. Số liệu được đối chiếu với đầu ra notebook. |
| 2026-12-10 | Tiến | Claude Code (Claude Sonnet 5.5) | Mở rộng phân tích Q3 (cỡ mẫu + CI Wilson từng nhóm, hồi quy logistic đa biến, odds ratio điều chỉnh, kiểm tra độ nhạy, đối chiếu với Q1) và Q4 (CI cho tỉ lệ và hiệu tỉ lệ, hiệu chỉnh Holm, bootstrap CI cho Spearman, các kiểm tra độ nhạy); viết lại notebook 05–06, báo cáo, slide Q3–Q4 và bản nháp nhận xét/phản tư. Mã: `scripts/build_nb_q3_q4.py`. | Chạy lại toàn bộ notebook 01 → 02 → 05/06 trên dữ liệu thật và đối chiếu từng con số trong nhận xét với output; đọc lại hình và slide. Tiến đã xác nhận bản phản tư qua tin nhắn. Nội dung đã được đồng bộ vào notebook 09 và báo cáo. |
| 2026-12-10 | Hiếu | Claude Code (Claude Opus 5.5) | Kiểm tra cỡ mẫu Q5 (bảng ô ngành × kinh nghiệm, CI95 bootstrap), sửa câu nối Q2→Q5, chạy lại notebook 04/07/08/09 và slide; soạn nháp nhận xét, kết luận Q5–Q6 và phản tư cá nhân. | Số liệu trong kết luận được đối chiếu với đầu ra notebook 07–08. Phát hiện HGB MAE 4,229 (trước là 4,213) khi chạy lại với mã không đổi và cập nhật báo cáo, slide. Hiếu đọc lại và chỉnh nhận xét, phản tư bằng lời của mình trước khi nộp. |
| 2026-12-11 | Đăng | Codex | Đối chiếu rubric và nguồn VietJobs, sửa kỹ thuật tiền xử lý Q6, thêm kiểm thử hồi quy, bổ sung số dòng ở Q3–Q4 và đồng bộ số liệu bản nộp. | Quy tắc che số tiền và chuẩn hoá hợp đồng được kiểm tra bằng test. Kết quả đối chiếu dùng CSV có SHA-256 trong README và lần chạy Python 3.11 từ `environment.yml`. Nội dung phản tư dùng các đoạn đã có trong repo. |
