# Phản tư cá nhân — Trần Minh Tiến (Q3, Q4)

> Bản nháp, cần Tiến đọc lại và sửa bằng trải nghiệm thật của mình trước khi nộp.

**Phần đã làm.** Q3 (tin để lương "Thoả thuận") và Q4 (phúc lợi): tỉ lệ theo nhóm có cỡ mẫu và khoảng tin cậy, odds ratio điều chỉnh cho Q3, so sánh theo nhóm lương và kiểm tra độ nhạy cho Q4, nhận xét và kết luận, đồng bộ notebook, báo cáo, slide.

**Điều học được.**
- Một p-value rất nhỏ không có nghĩa là hiệu ứng lớn: với 36.457 tin, gần như mọi khác biệt đều "có ý nghĩa" (p < 0,05), nên phải đọc độ lớn (Cramér's V ≈ 0,07–0,15, ρ = 0,14).
- Odds ratio không phải tỉ số xác suất. Khi tỉ lệ nền ~29%, OR thô 6,3 của nhóm "trên 5 năm" ứng với xác suất chỉ gấp ~2,7 lần.
- Cỡ mẫu từng nhóm quyết định mức tin cậy: nhóm "trên 5 năm" (188 tin) cho CI rất rộng, nên chỉ nên diễn giải định tính.
- Việc 29% tin giấu lương không ngẫu nhiên có thể làm lệch Q1/Q2: mẫu có lương nghiêng về Hà Nội và các vị trí ít kinh nghiệm.

**Khó khăn / sai sót.** Bản nháp ban đầu chỉ có tỉ lệ thô và kiểm định chi-square; chưa kiểm soát các biến gây nhiễu và chưa có cỡ mẫu/CI. Việc bổ sung hồi quy đa biến cho thấy kết luận về vùng không đổi, còn hiệu ứng của thực tập mạnh hơn sau điều chỉnh.

**Còn hạn chế.** Phúc lợi được nhận diện bằng regex; lương là lương đăng tuyển trên một nền tảng; mọi kết quả là tương quan.

**Sử dụng LLM.** Xem [LLM_USAGE.md](../LLM_USAGE.md). Tôi kiểm tra từng số liệu trong nhận xét với output notebook.
