# Báo cáo đồ án CSC17104 — Thị trường tuyển dụng Việt Nam qua dữ liệu VietJobs

- **Nhóm:** drn<5
- **Thành viên:**
  - Lý Huỳnh Minh Đăng — `24127272` (Q1, Q2)
  - Trần Minh Tiến — `24127130` (Q3, Q4)
  - Trương Lê Trung Hiếu — `24127169` (Q5, Q6 ML)

> Báo cáo tổng hợp kết quả từ notebook 01–09. Xem [nhật ký sử dụng LLM](../LLM_USAGE.md) để biết các phần có hỗ trợ.

## 1. Dữ liệu
- **Nguồn:** VietJobs (Pham Dinh, Nguyen Huy & El-Haj, LREC 2026) — 48.092 tin tuyển dụng TopCV năm 2025, 18 cột.
- **Giấy phép:** mã nguồn MIT, bản arXiv CC BY 4.0. Giảng viên đã duyệt VietJobs cho đồ án. Quyền sử dụng tệp CSV cho mục đích giáo dục chưa có xác nhận riêng. Xem [đề xuất bộ dữ liệu](../docs/DATASET_PROPOSAL.md).

## 2. Làm sạch (`notebooks/02_cleaning.ipynb`, `src/cleaning.py`)
| Bước | Số dòng | Bị loại |
|---|---|---|
| Dữ liệu gốc | 48.092 | — |
| Chỉ giữ Việt Nam | 47.957 | 135 |
| Bỏ tin đăng trùng (tên việc + địa điểm + mô tả) | **36.457** | 11.500 |

- 28,5% tin thô và 29,2% tin sạch để lương "Thoả thuận". Sau khi bỏ 10.637 tin thoả thuận còn 25.820 tin công bố lương. Loại 24 tin lương ngoại lai (< 1 hoặc > 200 triệu/tháng) → **25.796 tin có lương hợp lệ**, trung vị 13,5 triệu/tháng.
- Lương = **trung điểm thật** của khoảng trong chuỗi `salary` (cột `salary_avg` gốc làm tròn xuống, vd. 8,5–9,0 → 8); khoảng có một cận bằng 0 ("tới X") dùng cận còn lại.
- Chuẩn hoá: kinh nghiệm → số tháng + 5 mức; địa điểm → tỉnh chính + 3 vùng (Hà Nội / TP.HCM / Khác); list kỹ năng/phúc lợi;
  phúc lợi (~73k cách viết) và kỹ năng (~29k) gom về 16 và 32 nhóm chuẩn bằng regex (`src/taxonomy.py`).
- Logic làm sạch, gom nhóm và mô hình có 49 kiểm thử tự động (`pytest`).

## 3. Kết quả

### Q1 — Lương theo vùng và ngành (Đăng)

Trong mẫu tin TopCV có công bố lương, trung vị lương tại Hà Nội cao hơn 1 triệu đồng/tháng so với hai nhóm còn lại. TP.HCM và nhóm địa phương còn lại có cùng mức trung vị. Khi so riêng Hà Nội với TP.HCM, Cliff’s delta bằng 0,087, cho thấy cỡ hiệu ứng nhỏ.

Trong mẫu, mức lương trung vị đạt 18 triệu đồng/tháng ở ngành CNTT, 13 triệu đồng/tháng ở Y tế/Dược và 11 triệu đồng/tháng ở nhóm Nghề khác. Chênh lệch giữa trung vị cao nhất và thấp nhất theo ngành là 7 triệu đồng/tháng, so với 1 triệu đồng/tháng giữa ba nhóm địa phương.

Trong ngành CNTT, TP.HCM có trung vị lương 15,5 triệu đồng/tháng, so với 14,0 triệu đồng/tháng ở nhóm địa phương còn lại. Trong ngành Xây dựng/BĐS, nhóm địa phương còn lại có trung vị 16,0 triệu đồng/tháng, cao hơn mức 14,8 triệu đồng/tháng của TP.HCM. Khi gộp tất cả các ngành, hai nhóm có cùng trung vị lương. Khi xét riêng CNTT và Xây dựng/BĐS, thứ hạng của hai nhóm đảo chiều.

Sau khi tính đến ngành và kinh nghiệm yêu cầu, mô hình ước tính lương đăng tuyển ở Hà Nội cao hơn TP.HCM 5,61%. Ước tính này so sánh hai địa phương khi giữ ngành và kinh nghiệm yêu cầu như nhau.

Tóm lại, chênh lệch lương theo địa phương thay đổi tùy ngành. Kết quả này mô tả các tin TopCV có công bố lương trong mẫu. Tỷ lệ tin ghi lương “thỏa thuận” có thể khác nhau giữa các địa phương và ảnh hưởng đến kết quả so sánh. Q3 sẽ xem xét sự khác biệt về tỷ lệ này.

Đối chiếu thêm trong notebook Q1. Nhóm địa phương còn lại, gồm Đà Nẵng, có 4.538 tin có lương hợp lệ. Kiểm định Kruskal–Wallis cho ba nhóm có p ≈ 1,23 × 10⁻²⁹. Ước tính đã điều chỉnh cho Hà Nội so với nhóm còn lại là +1,19%. Trung vị theo địa phương giữ nguyên khi hạ trần xuống 100 triệu đồng/tháng hoặc khi chỉ giữ tin có một địa điểm. Khi dùng `salary_avg` gốc, trung vị của mỗi nhóm giảm 0,5 triệu đồng/tháng.

Các biểu đồ gồm `q1_salary_by_region.png`, `q1_salary_by_category.png` và `q1_heatmap_category_region.png`.

### Q2 — Kinh nghiệm và lương (Đăng)

Trung vị lương đăng tuyển tăng qua các bậc kinh nghiệm yêu cầu và cao nhất ở nhóm trên 5 năm. Mức trung vị 37,5 triệu đồng/tháng của nhóm này được tính từ 59 tin có lương hợp lệ, nên cần thận trọng khi diễn giải.

Trên toàn mẫu, mỗi năm kinh nghiệm yêu cầu cao hơn gắn với mức lương đăng tuyển ước tính cao hơn 21,14% theo mô hình thô (khoảng tin cậy 95% từ 20,5% đến 21,7%). Khi so sánh các tin trong cùng ngành và cùng nhóm địa phương có yêu cầu kinh nghiệm chênh nhau một năm, ước tính sau điều chỉnh là 22,15%.

Hồi quy riêng cho từng ngành cho thấy chênh lệch lương đăng tuyển ước tính ứng với một năm kinh nghiệm yêu cầu khác nhau giữa tám ngành được phân tích. Marketing/Truyền thông có ước tính cao nhất, 33,2% (khoảng tin cậy 95% từ 31,2% đến 35,7%). Thiết kế/Nghệ thuật đạt 22,8% (20,8%–25,2%), còn Xây dựng/BĐS có ước tính thấp nhất, 11,8% (10,4%–13,3%).

Trên toàn mẫu, ước tính đã điều chỉnh là +22,15%. Khi chỉ giữ các tin yêu cầu tối đa 5 năm kinh nghiệm, con số này là +22,76%. Khi chỉ giữ các tin toàn thời gian, ước tính là +19,24%. Kết quả khi giới hạn tối đa 5 năm gần với mức toàn mẫu hơn. Mối liên hệ giữa kinh nghiệm yêu cầu và lương vẫn dương qua cả hai phép kiểm tra độ nhạy.

Tóm lại, các tin yêu cầu nhiều kinh nghiệm hơn thường đăng mức lương cao hơn, với mức chênh lệch khác nhau giữa các ngành. Dữ liệu chỉ cho phép so sánh giữa các tin tuyển dụng trong cùng giai đoạn. Để đánh giá mức tăng lương của một cá nhân, cần theo dõi lương của người đó theo thời gian. Sau yếu tố kinh nghiệm, Q5 sẽ tìm hiểu những kỹ năng nào gắn với mức lương cao hơn khi so trong cùng một ngành, rồi kiểm tra lại khi cố định thêm bậc kinh nghiệm.

Biểu đồ `q2_salary_by_experience.png` ghi cỡ mẫu của cả năm bậc và làm nổi bật nhóm trên 5 năm. Bảng độ nhạy trong notebook Q2 còn ghi các ước tính thô khi giới hạn mẫu, lần lượt là +21,66% cho mức tối đa 5 năm và +18,27% cho tin toàn thời gian.

### Q3 — Tin không công bố lương (Tiến)
- 29,2% tin (10.637/36.457) để "Thoả thuận". Cao nhất ở "Nghề khác" (43,6%, n = 264) và CNTT (41,7%, n = 1.490); thấp nhất ở Giáo dục (23,9%, n = 983).
- **Vùng:** Hà Nội 21,6% (CI95 20,9–22,2) so với TP.HCM 34,8% và tỉnh khác 36,0%. Sau khi tính đến ngành, kinh nghiệm và hợp đồng, OR của TP.HCM và nhóm còn lại lần lượt là 2,01 và 2,19 so với Hà Nội.
- **Kinh nghiệm:** Dưới 1 năm 14,6% → 1–2 năm 28,1% → 3–5 năm 40,6% → trên 5 năm 68,6%. Nhóm trên 5 năm chỉ có 188 tin (CI 61,7–74,8%; OR điều chỉnh 8,4, CI 6,1–11,6) — chỉ đọc định tính. OR là tỉ số odds, không phải tỉ số xác suất (OR thô 6,3 nhưng xác suất chỉ gấp ~2,7 lần).
- **Hợp đồng:** thực tập 47,1% (n = 650) và bán thời gian 37,3% cao hơn toàn thời gian 28,5%; sau điều chỉnh OR của thực tập là 3,16.
- Mọi biến đều liên hệ có ý nghĩa nhưng **yếu**: Cramér's V vùng 0,150, kinh nghiệm 0,147, ngành 0,089, hợp đồng 0,069; pseudo-R² mô hình đầy đủ chỉ 0,049. Bỏ các nhóm nhỏ và fit lại, OR gần như không đổi.
- **Nối Q1:** tập tin có lương nghiêng về Hà Nội (49,1% so với 44,3% toàn bộ) và ít vị trí 3–5 năm hơn (14,5% so với 17,3%) → Q1/Q2 mô tả phần thị trường chịu công bố lương, không thể đo hướng lệch vì không biết lương thật của tin bị giấu.

### Q4 — Phúc lợi (Tiến)
- Phổ biến nhất: bảo hiểm bắt buộc (70,9%, CI95 70,4–71,3), du lịch/nghỉ mát (43,8%), lương/thưởng tháng 13 (40,7%).
- So nhóm lương thấp nhất (≤ 10,5 triệu, n = 7.088) với cao nhất (≥ 17,75 triệu, n = 6.012) trên 16 nhóm phúc lợi: 13/16 nhóm có khác biệt (CI95 loại 0, còn p < 0,05 sau hiệu chỉnh Holm). Lớn nhất: thưởng KPI/doanh số +13,5 điểm % (CI +11,9…+15,2), du lịch +13,2; ngược chiều duy nhất: đào tạo −5,3 (−7,0…−3,6).
- Số nhóm phúc lợi – lương: Spearman ρ = 0,14 (CI95 0,13–0,15) — yếu. Sau kiểm soát ngành/kinh nghiệm/vùng, mỗi nhóm phúc lợi thêm ≈ +3,2% lương (CI 3,0–3,5).
- Độ nhạy: đếm phúc lợi thô cho ρ = 0,129. Khi chỉ giữ tin có ít nhất 3 nhóm phúc lợi, ρ = 0,079. Trong từng ngành, ρ trung bình là 0,135 (từ −0,04 đến 0,21). Khi chia lương thành 3 nhóm, ba phúc lợi dẫn đầu giữ nguyên, còn du lịch và thưởng KPI đổi chỗ.
- Giới hạn: tương quan chứ không nhân quả; phúc lợi là điều tin *viết ra*; tin giấu lương có ít phúc lợi hơn (4,14 so với 4,65 nhóm) nên kết quả chỉ áp dụng cho tin có lương.

### Q5 — Kỹ năng (Hiếu)
- Được yêu cầu nhiều nhất: Excel/tin học văn phòng, phần mềm kế toán/MISA, AutoCAD.
- So sánh **trong cùng ngành** (CI95 bootstrap), kỹ năng gắn với lương cao hơn nhất: SQL +7,2 triệu (5,8…9,0; n=224), Python +6,2 (4,1…10,3; n=103), JavaScript +5,5 (2,5…8,0; n=123). Canva thấp nhất −1,9 (−2,2…−1,4).
- 13 kỹ năng có CI95 hoàn toàn dương, gồm cả Phân tích dữ liệu, Quản lý dự án, AutoCAD, Revit, PLC.
- "AI" đứng cạnh Photoshop/InDesign… được hiểu là Adobe Illustrator, không phải trí tuệ nhân tạo.

- Phân tầng theo ngành và kinh nghiệm vẫn giữ dấu của SQL, Python, JavaScript, Canva và CapCut ở cả hai ngưỡng hỗ trợ 10 và 20. Có 25/32 nhóm đạt 100 tin lương hợp lệ.
- Ở ngưỡng 20 tin mỗi phía, SQL, Python và JavaScript chỉ còn hai ô CNTT (1–2 năm và 3–5 năm), với 136, 65 và 83 tin có kỹ năng. CI95 lần lượt là 1,13…6,80; 3,05…7,75 và 0,09…6,66 triệu. Ba ước lượng này chỉ mô tả tin CNTT. Canva (7 ô, 565 tin, −2,59…−1,32) và CapCut (7 ô, 770 tin, −1,79…−0,69) có nhiều ô hơn.

**Nhận xét.** Kỹ năng phổ biến nhất (Excel, MISA, AutoCAD) là yêu cầu nền, chưa phải kỹ năng gắn với lương cao. SQL, Python và JavaScript gắn với lương đăng tuyển cao hơn khi so trong cùng ngành. Khi cố định thêm kinh nghiệm, kết luận này chỉ còn đứng được cho tin CNTT. Canva và CapCut âm vì thường đi với vị trí nội dung cấp thấp trong Marketing, không có nghĩa kỹ năng làm giảm lương. Regex mới nhận diện kỹ năng ở 58,9% tin, nên chênh lệch có thể bị ước lượng thấp đi.

### Q6 — Dự đoán lương (Hiếu)
| Mô hình | MAE (triệu) | RMSE | R² |
|---|---|---|---|
| Baseline (trung vị) | 5,349 | 9,334 | −0,036 |
| **Ridge (one-hot + TF-IDF)** | **3,655** | **7,182** | **0,387** |
| HistGradientBoosting (SVD) | 3,901 | 7,600 | 0,313 |

- Che số tiền nhận diện được trong 201 tin trước khi chia theo nhóm văn bản đã chuẩn hoá. Train/test có 20.622/5.174 tin, với 19.540/4.886 nhóm và 0 nhóm trùng. Ridge (alpha = 1) và HGB (learning rate = 0,1, max leaf nodes = 63) được tinh chỉnh bằng GroupKFold 5-fold chỉ trên train. Ridge được chọn theo điểm CV trước khi đánh giá trên test.
- Ridge giảm 32% MAE so với baseline trên cùng tập test. Văn bản tin tuyển dụng là đặc trưng quan trọng nhất, sau đó là số tháng kinh nghiệm.
- Các từ chỉ cấp bậc như "trưởng phòng", "manager" và "giám đốc" gắn với dự đoán cao hơn. Các từ như "thực tập", "tập sinh" và "intern" gắn với dự đoán thấp hơn.
- Tám sai số lớn nhất đều là dự đoán thấp, gồm các vị trí kỹ thuật viên, bác sĩ và kinh doanh. Nhóm trên 50 triệu chỉ có 24 tin trong tập test.

**Nhận xét.** Văn bản tin tuyển dụng đủ để ước lượng mức tham chiếu. Ridge giảm 32% MAE so với baseline sau khi loại cột lương, che số tiền nhận diện được và tách nhóm văn bản giữa train và test. Sai số tăng mạnh ở tin lương cao (MAE 9,83 triệu ở khoảng 25–50 triệu), nên mô hình phù hợp hơn cho vị trí phổ thông. Mô hình mới được kiểm định trên tin công bố lương. Q3 cho thấy tỷ lệ thoả thuận thay đổi theo địa phương và kinh nghiệm yêu cầu, nên khả năng áp dụng vào các tin thoả thuận vẫn cần kiểm chứng.

## §3.5 Tổng kết và phản tư

### Phát hiện chính

- **Bất ngờ nhất (Q3).** Tin TP.HCM có odds thoả thuận gấp 2,01 lần Hà Nội sau điều chỉnh (CI95 1,91–2,12). Sau điều chỉnh, nhóm trên 5 năm có odds gấp 8,41 lần nhóm không yêu cầu kinh nghiệm (CI95 6,12–11,57).
- **Q1–Q2.** Chênh lệch giữa ngành cao nhất và thấp nhất là 7 triệu VND/tháng, so với 1 triệu giữa các vùng. Lương đăng tuyển gắn với thêm 22,15% mỗi năm kinh nghiệm yêu cầu sau điều chỉnh ngành và vùng.
- **Q4.** Nhóm lương cao có thưởng hiệu quả/KPI/doanh số nhiều hơn nhóm thấp 13,53 điểm phần trăm (CI95 11,87–15,19). Tương quan giữa số nhóm phúc lợi và lương chỉ đạt ρ = 0,140.
- **Q5.** SQL, Python và JavaScript vẫn có chênh lệch dương khi so cùng ngành và mức kinh nghiệm ở ngưỡng 20 tin mỗi phía, lần lượt +4,70; +5,80; +3,11 triệu/tháng (chỉ trong hai ô CNTT). Canva và CapCut vẫn có chênh lệch âm.
- **Q6.** Ridge giảm MAE từ 5,349 xuống 3,655 triệu/tháng. Với 24 tin trên 50 triệu, sai số có dấu trung vị là −41,99 triệu/tháng.

### Hạn chế

- **Dữ liệu:** Tin TopCV có thiên lệch nền tảng và đăng lại. Bài LREC ghi thu thập trong tháng 7/2025, còn README nguồn ghi khoảng tháng 7–10/2025. CSV thiếu ngày đăng để đối chiếu. Lương thoả thuận có thể thiếu không ngẫu nhiên.
- **Phương pháp:** Nhóm regex có thể bỏ sót kỹ năng/phúc lợi. Các mô hình điều chỉnh được những biến đã ghi nhận. Bootstrap lấy mẫu theo tin và có thể bỏ qua phụ thuộc giữa tin của cùng công ty. TF-IDF chưa tách từ tiếng Việt.
- **Phạm vi:** Mức lương là trung điểm đăng tuyển. Kết quả mô tả liên hệ trong mẫu và hiệu năng mô hình được đo trên tin có công bố lương.

### Hướng phát triển

- Thu thập dữ liệu theo nhiều thời điểm và nền tảng. Nếu dùng được mã doanh nghiệp, kiểm tra độ nhạy khi chia tập theo doanh nghiệp.
- Kiểm tra đơn vị, phân biệt lương cơ bản và tổng thu nhập; đánh giá sai số cho từng hình thức trả lương.
- Thử tách từ tiếng Việt và mô hình hồi quy phân vị để biểu diễn khoảng tham chiếu, rồi kiểm định trên dữ liệu mới có nhãn.

### Phản tư cá nhân

#### Đăng · 24127272

Ban đầu, mình thử tách Đà Nẵng thành một nhóm riêng vì muốn xem lương đăng tuyển ở một đô thị lớn ngoài Hà Nội và TP.HCM có khác biệt rõ không. Sau khi xem trung vị và cỡ mẫu, mình thấy việc tách riêng chưa bổ sung nhiều cho phần so sánh nên quay lại cách chia ba nhóm ban đầu. Lần sau, mình sẽ cân nhắc tách riêng một địa phương khi có đủ tin để so sánh và mức chênh vẫn rõ khi xét theo từng ngành. Mình dùng LLM để hỗ trợ trực quan hóa, gợi ý các dấu hiệu cần kiểm tra khi một nhóm có vẻ khác biệt và tinh chỉnh câu chữ trong phần nhận xét mình đã viết.

#### Tiến · 24127130

**Phần đã làm.** Q3 (tin để lương "Thoả thuận") và Q4 (phúc lợi): tỉ lệ theo nhóm có cỡ mẫu và khoảng tin cậy, odds ratio điều chỉnh cho Q3, so sánh theo nhóm lương và kiểm tra độ nhạy cho Q4, nhận xét và kết luận, đồng bộ notebook, báo cáo, slide.

**Điều học được.**
- Một p-value rất nhỏ không có nghĩa là hiệu ứng lớn: với 36.457 tin, gần như mọi khác biệt đều "có ý nghĩa" (p < 0,05), nên phải đọc độ lớn (Cramér's V ≈ 0,07–0,15, ρ = 0,14).
- Odds ratio không phải tỉ số xác suất. Khi tỉ lệ nền ~29%, OR thô 6,3 của nhóm "trên 5 năm" ứng với xác suất chỉ gấp ~2,7 lần.
- Cỡ mẫu từng nhóm quyết định mức tin cậy: nhóm "trên 5 năm" (188 tin) cho CI rất rộng, nên chỉ nên diễn giải định tính.
- Việc 29% tin giấu lương không ngẫu nhiên có thể làm lệch Q1/Q2: mẫu có lương nghiêng về Hà Nội và các vị trí ít kinh nghiệm.

**Khó khăn / sai sót.** Bản nháp ban đầu chỉ có tỉ lệ thô và kiểm định chi-square; chưa kiểm soát các biến gây nhiễu và chưa có cỡ mẫu/CI. Việc bổ sung hồi quy đa biến cho thấy kết luận về vùng không đổi, còn hiệu ứng của thực tập mạnh hơn sau điều chỉnh.

**Còn hạn chế.** Phúc lợi được nhận diện bằng regex; lương là lương đăng tuyển trên một nền tảng; mọi kết quả là tương quan.

**Sử dụng LLM.** Xem [LLM_USAGE.md](../LLM_USAGE.md). Tôi kiểm tra từng số liệu trong nhận xét với output notebook.

#### Hiếu · 24127169

Khó nhất với mình là quyết định nên tin con số nào. Ở Q5, khi cố định thêm kinh nghiệm, SQL, Python và JavaScript vẫn giữ dấu dương nên lúc đầu mình định viết là kết quả vững. Khi liệt kê các ô thật sự được dùng, mình thấy cả ba chỉ dựa trên hai ô CNTT với 65–136 tin, nên mình thêm bảng cỡ mẫu và thu hẹp kết luận về tin CNTT. Ở Q6, mình phải tự trả lời câu hỏi mô hình có "nhìn trộm" lương không: kiểm tra văn bản trùng giữa train và test, rồi bỏ các tin có ghi số tiền trong văn bản để xem MAE thay đổi bao nhiêu.

Bài học rút ra là kết quả giữ dấu chưa chắc đã vững; cần xem ước lượng dựa trên bao nhiêu dữ liệu. Với mô hình, MAE tổng thể che mất việc sai số ở tin lương cao lớn gấp nhiều lần tin phổ thông, nên phân tích sai số theo khoảng lương quan trọng không kém con số MAE.

Mình dùng Claude Code để dựng pipeline, sinh notebook, chạy lại kiểm tra cỡ mẫu và soạn nháp nhận xét. Mình đối chiếu từng số trong kết luận với đầu ra notebook 07–08. Khi chạy lại, MAE của HGB ra 4,229 thay vì 4,213 dù mã không đổi, nên mình cập nhật báo cáo và slide theo lần chạy mới và ghi lại điểm này.

## 5. Tái lập

Chạy các lệnh trong [README](../README.md#chạy-lại-toàn-bộ) từ thư mục gốc.
