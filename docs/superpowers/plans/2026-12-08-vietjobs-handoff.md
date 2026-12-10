# Kế hoạch commit và bàn giao VietJobs

**Mục tiêu** là đưa bản đã rà soát lên một nhánh GitHub để Đăng bàn giao Q1–Q2 và cả nhóm tiếp tục hoàn thiện trước hạn 15/12/2026.

**Cách làm** là dùng nhánh `handoff/vietjobs-review` từ bản làm việc hiện tại. Hai commit theo phạm vi giúp nhóm xem riêng phần thực thi và bộ tài liệu. Nội dung Q1–Q2 của Đăng đã nằm trong cùng notebook và script với các chỉnh sửa sau review, nên commit thứ nhất được mô tả là đóng góp vào bản chung.

## 1. Ghi lại bản đang có

- [ ] Chạy `git status -sb`, `git diff --stat` và `git diff --check` trong repo `CSC17104-final-project`. Kiểm tra `origin/main` trước khi chọn base cho nhánh bàn giao.
- [ ] Tạo nhánh cục bộ bằng `git switch -c handoff/vietjobs-review`. Kiểm tra lại để xác nhận các tệp sửa, notebook 09, slide mới và kế hoạch này vẫn hiện trong working tree.
- [ ] Stage theo danh sách dưới đây. Trước mỗi commit, kiểm tra `git diff --cached --name-status` và `git diff --cached --check`. Danh sách stage phải khớp phạm vi commit và dữ liệu CSV, Parquet hoặc thư mục môi trường phải nằm ngoài commit.

## 2. Chia hai commit

| Commit | Tệp và nội dung |
|---|---|
| `feat: integrate VietJobs analysis review updates` | `environment.yml`, mã sửa trong `src/` và `tests/`, `scripts/build_nb02.py`, `scripts/build_nb08.py`, `scripts/build_nb_analysis.py`, `scripts/nbtools.py`, `scripts/run_nb.py`, notebook 01–08 và các biểu đồ thay đổi trong `reports/figures/`. |
| `docs: prepare VietJobs report and handoff slides` | `README.md`, `LLM_USAGE.md`, tài liệu nhóm đã sửa trong `docs/`, `reports/report.md`, notebook 09 và `scripts/build_slides.py`. Thêm `slides.pdf` ở thư mục gốc và ghi nhận việc bỏ bản slide cũ trong `reports/`. |

- [ ] Chạy `python -m pytest -q` sau khi có đủ bản bàn giao cục bộ. Xác nhận toàn bộ kiểm thử đạt và `git status --short` không còn tệp dự án cần bàn giao bị bỏ sót.

## 3. Chia sẻ bản bàn giao

- [ ] Push nhánh bằng `git push -u origin handoff/vietjobs-review`. Mở PR nháp vào `main` và dẫn chiếu issue [#3](https://github.com/DankDaPancake/CSC17104-final-project/issues/3), [#4](https://github.com/DankDaPancake/CSC17104-final-project/issues/4) và [#5](https://github.com/DankDaPancake/CSC17104-final-project/issues/5).
- [ ] Ghi trên PR các phần đã sẵn sàng để đọc gồm Q1–Q2, phản tư Đăng, báo cáo, slide và cách chạy. Ghi rõ Tiến và Hiếu còn rà soát phần nhận xét được giao, tự viết phản tư và cập nhật nhật ký LLM cho phần mình làm.
- [ ] Gửi nhóm link PR cùng mã commit đầu nhánh. Nhóm có thể đọc bản bàn giao ở bước này.

## 4. Kiểm tra bản nộp chung

- [ ] Từ một bản clone mới của nhánh bàn giao, tạo môi trường rồi tải VietJobs theo README. Chạy pipeline hiện có với ba nhóm địa phương, toàn bộ notebook 01–09, sinh lại slide và chạy `pytest`.
- [ ] Xác nhận notebook 09 chạy qua kiểm tra đối chiếu số liệu. So sánh những số liệu chính giữa Q1–Q6, báo cáo và `slides.pdf`. Kiểm tra `git ls-files -- '*.csv' '*.parquet'` trả về rỗng.
- [ ] Sau khi Tiến và Hiếu bàn giao, kiểm tra bản tích hợp cuối không còn TODO phản tư của ba thành viên, tập thuyết trình và hỏi đáp, rồi chốt PR và nộp trước 15/12.
