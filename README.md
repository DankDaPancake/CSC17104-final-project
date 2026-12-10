# CSC17104 Final Project — Programming for Data Science

Đồ án cuối kỳ môn **CSC17104 – Lập trình cho Khoa học Dữ liệu** — Nhóm **drn<5** (3 thành viên).

## Trạng thái dự án
- **Bộ dữ liệu:** Giảng viên đã duyệt **VietJobs** (48.092 tin tuyển dụng TopCV, 18 cột) cho đồ án. Xem [đề xuất bộ dữ liệu](docs/DATASET_PROPOSAL.md).
- **Thiết kế & kế hoạch:** [docs/superpowers/specs/](docs/superpowers/specs/) · [docs/superpowers/plans/](docs/superpowers/plans/)
- **Hạn nộp:** 15/12/2026

## Cấu trúc thư mục

```text
CSC17104-final-project/
├── data/
│   ├── raw/                  # VietJobs.csv (không commit)
│   └── processed/            # vietjobs_clean.parquet (sinh bởi notebook 02, không commit)
├── docs/                     # đề xuất dữ liệu, kế hoạch, thiết kế
├── notebooks/
│   ├── 01_collection_exploration.ipynb
│   ├── 02_cleaning.ipynb
│   ├── 03_q1_salary_region_category.ipynb   # Q1 – Đăng
│   ├── 04_q2_experience_salary.ipynb        # Q2 – Đăng
│   ├── 05_q3_negotiable_salary.ipynb        # Q3 – Tiến
│   ├── 06_q4_benefits.ipynb                 # Q4 – Tiến
│   ├── 07_q5_skills.ipynb                   # Q5 – Hiếu
│   ├── 08_q6_salary_prediction.ipynb        # Q6 (ML) – Hiếu
│   └── 09_summary_reflection.ipynb
├── src/                      # cleaning.py, taxonomy.py, modeling.py (logic dùng chung, có test)
├── tests/                    # pytest
├── scripts/                  # run_nb.py (chạy notebook), build_nb*.py (sinh notebook), build_slides.py
├── reports/                  # report.md, figures/
├── slides.pdf
├── environment.yml
└── LLM_USAGE.md
```

## Thiết lập môi trường

Yêu cầu đã cài đặt [Miniconda](https://docs.conda.io/en/latest/miniconda.html) hoặc Anaconda.

```bash
# 1. Clone repository
git clone https://github.com/DankDaPancake/CSC17104-final-project.git
cd CSC17104-final-project

# 2. Tạo môi trường Conda
conda env create -f environment.yml

# 3. Kích hoạt môi trường
conda activate csc17104-final-project

# 4. Mở Jupyter Lab
jupyter lab
```

Nếu `environment.yml` có cập nhật mới:

```bash
conda env update -f environment.yml --prune
```

## Hướng dẫn tải dữ liệu

```bash
curl -L -o data/raw/VietJobs.csv https://huggingface.co/datasets/dinhieufam/VietJobs/resolve/ea140511b77935704e93d21c2973b72f46d48902/VietJobs.csv
```

- **Nguồn:** Pham Dinh, H., Nguyen Huy, H., & El-Haj, M. (2026). *VietJobs: A Vietnamese Job Advertisement Dataset*. LREC 2026. [arXiv:2603.05262](https://arxiv.org/abs/2603.05262) · [GitHub](https://github.com/VinNLP/VietJobs) · [Hugging Face](https://huggingface.co/datasets/dinhieufam/VietJobs)
- **Thu thập:** §3.1 bài LREC ghi tác giả thu thập tin trong tháng 7/2025 bằng Crawl4AI và trích xuất dữ liệu có hỗ trợ GPT-4o, Gemini 2.5. [README của tác giả](https://github.com/VinNLP/VietJobs#dataset-statistics) ghi khoảng dữ liệu tháng 7–10/2025. CSV không có cột ngày đăng để kiểm tra chênh lệch giữa hai mô tả.
- **Giấy phép:** mã nguồn MIT, bản arXiv CC BY 4.0. Giảng viên đã duyệt lựa chọn VietJobs cho đồ án. Trang Hugging Face chưa công bố giấy phép cho CSV và nhóm chưa có xác nhận riêng về quyền sử dụng tệp này cho mục đích giáo dục. Nhóm giữ các tệp dữ liệu ngoài Git và trích dẫn nguồn. Xem [chi tiết trong đề xuất dữ liệu](docs/DATASET_PROPOSAL.md).
- **SHA-256 của CSV kiểm chứng:** `85862b06fda4e814fe0c1d8622f173d189c92758345f77df16d1232d0c49d477`.

## Chạy lại toàn bộ

```bash
python scripts/build_nb02.py
python scripts/build_nb_analysis.py
python scripts/build_nb_q3_q4.py
python scripts/build_nb08.py
python scripts/run_nb.py "notebooks/0*.ipynb"
python scripts/build_slides.py
python -m pytest -v
```

Notebook 02 tạo `data/processed/vietjobs_clean.parquet`. Notebook 01 và 09 được lưu trực tiếp.
Bộ slide xuất ra [slides.pdf](slides.pdf) ở thư mục gốc. Sau khi có Parquet, bộ kiểm thử dùng cả dữ liệu thật và dữ liệu tổng hợp.

Môi trường đối chiếu của bản nộp được tạo từ `environment.yml` trên Windows bằng Micromamba.
Phiên bản chính gồm Python 3.11.18, NumPy 2.4.6, pandas 3.1.2, SciPy 1.17.1, scikit-learn 1.9.1 và statsmodels 0.15.0.

## Thành viên nhóm (drn<5)

| Thành viên | MSSV | Phụ trách chính |
|---|---|---|
| Lý Huỳnh Minh Đăng | 24127272 | Khởi tạo repo/khung dự án & Q1, Q2 |
| Trần Minh Tiến | 24127130 | Tiếp nhận chốt dữ liệu/xin duyệt & Q3, Q4 |
| Trương Lê Trung Hiếu | 24127169 | Dựng pipeline phân tích & Q5, Q6 (ML) |

## Công trình công khai liên quan

Bài báo LREC 2026 đánh giá phân loại ngành và ước lượng lương bằng LLM. Repo VinNLP công bố mã cho các thí nghiệm này.
Trong tìm kiếm ngày 29/11/2026 trên Kaggle, Hugging Face và GitHub, nhóm chưa tìm thấy notebook EDA công khai dùng đúng bộ CSV VietJobs.
Q1–Q5 nghiên cứu trung vị lương, mức công bố, phúc lợi và kỹ năng với phân tầng và kiểm tra độ nhạy. Q6 dùng baseline, Ridge và HistGradientBoosting với chia nhóm văn bản và phân tích sai số. [Bài báo](https://aclanthology.org/2026.lrec-1.501/) · [Repo nghiên cứu](https://github.com/VinNLP/VietJobs)

Dự án Agentic Career Recommendation System dùng VietJobs để bổ sung thông tin lương, nhu cầu tuyển và kỹ năng vào hệ thống tư vấn nghề nghiệp. Đồ án này dùng dữ liệu để trả lời sáu câu hỏi về tin tuyển dụng và đánh giá mô hình dự đoán với tập kiểm tra tách theo nhóm văn bản. [Dự án tư vấn nghề nghiệp](https://github.com/thphuc06/agentic-career-recommendation-system#datasets)

## Câu hỏi nghiên cứu

| Câu hỏi | Phụ trách | Phương pháp |
|---|---|---|
| Q1. Lương khác thế nào theo vùng và ngành? | Đăng | D2, D4, D5, D6 |
| Q2. Lương đăng tuyển chênh lệch thế nào theo kinh nghiệm yêu cầu và ngành? | Đăng | D4, D5, D6 |
| Q3. Tin lương thoả thuận tập trung ở đâu? | Tiến | D2, D4, D5, D6 |
| Q4. Phúc lợi nào phổ biến và thay đổi ra sao theo lương? | Tiến | D2, D3, D4, D5, D6 |
| Q5. Kỹ năng nào phổ biến và gắn với chênh lệch lương? | Hiếu | D2, D3, D4, D5, D6 |
| Q6. Dự đoán lương đăng tuyển từ nội dung tin được đến đâu? | Hiếu | ML: chống rò rỉ, baseline, GroupKFold, đánh giá test, phân tích lỗi và giải thích |

D2 là tái cấu trúc dữ liệu, D4 là kiểm soát nhiễu, D5 là kiểm định và lượng hoá độ bất định, D6 là kiểm tra độ nhạy.
D3 là đặc trưng dẫn xuất (trung điểm lương, số tháng kinh nghiệm, nhóm kỹ năng và phúc lợi).

## Phát hiện chính

- **Bất ngờ nhất (Q3).** Tin TP.HCM có odds thoả thuận gấp 2,01 lần Hà Nội sau điều chỉnh (CI95 1,91–2,12). Sau điều chỉnh, nhóm trên 5 năm có odds gấp 8,41 lần nhóm không yêu cầu kinh nghiệm (CI95 6,12–11,57).
- **Q1–Q2.** Chênh lệch giữa ngành cao nhất và thấp nhất là 7 triệu VND/tháng, so với 1 triệu giữa các vùng. Lương đăng tuyển gắn với thêm 22,15% mỗi năm kinh nghiệm yêu cầu sau điều chỉnh ngành và vùng.
- **Q4.** Nhóm lương cao có thưởng hiệu quả/KPI/doanh số nhiều hơn nhóm thấp 13,53 điểm phần trăm (CI95 11,87–15,19). Tương quan giữa số nhóm phúc lợi và lương chỉ đạt ρ = 0,140.
- **Q5.** Ở ngưỡng 20 tin mỗi phía, chênh lệch của SQL, Python và JavaScript vẫn dương, lần lượt +4,70, +5,80 và +3,11 triệu/tháng. Ước tính của ba kỹ năng này chỉ dựa trên hai ô CNTT theo bậc kinh nghiệm. Canva và CapCut vẫn có chênh lệch âm.
- **Q6.** Ridge giảm MAE từ 5,349 xuống 3,655 triệu/tháng. Với 24 tin trên 50 triệu, sai số có dấu trung vị là −41,99 triệu/tháng.

## Nguồn gốc & Trích dẫn (BibTeX)

Hieu Pham Dinh, Hung Nguyen Huy và Mo El-Haj (VinNLP, VinUniversity) công bố VietJobs tại LREC 2026.
Nguồn: <https://aclanthology.org/2026.lrec-1.501/>, <https://arxiv.org/abs/2603.05262>,
<https://github.com/VinNLP/VietJobs>, <https://huggingface.co/datasets/dinhieufam/VietJobs>.

Mã nguồn GitHub dùng MIT. Bài báo dùng CC BY 4.0. Trang dataset Hugging Face không công bố giấy phép
riêng cho CSV. Nhóm chỉ dùng dữ liệu cho đồ án, trích dẫn nguồn và giữ CSV/Parquet ngoài Git, không phân phối lại.

```bibtex
@inproceedings{pham-dinh-etal-2026-vietjobs,
  title = {{VietJobs}: A Vietnamese Job Advertisement Dataset},
  author = {Pham Dinh, Hieu and Nguyen Huy, Hung and El-Haj, Mo},
  booktitle = {Proceedings of the Fifteenth Language Resources and Evaluation Conference},
  year = {2026},
  month = may,
  address = {Palma de Mallorca, Spain},
  publisher = {ELRA Language Resource Association},
  pages = {6322--6331},
  doi = {10.63317/2nkvn5bc8dou},
  url = {https://aclanthology.org/2026.lrec-1.501/}
}
```
