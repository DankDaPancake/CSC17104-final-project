# Đề xuất bộ dữ liệu — Nhóm drn<5 (CSC17104, gửi giảng viên)

- **Thành viên:** Lý Huỳnh Minh Đăng (`24127272`), Trần Minh Tiến (`24127130`), Trương Lê Trung Hiếu (`24127169`)
- **Repository:** https://github.com/DankDaPancake/CSC17104-final-project
- **Trạng thái:** Giảng viên đã duyệt VietJobs cho đồ án.

## 1. Bộ dữ liệu: VietJobs
- **Mô tả:** 48.092 tin tuyển dụng tiếng Việt thu thập từ TopCV năm 2025, phủ 34 tỉnh/thành, 16 nhóm ngành.
- **Nguồn chính thức:** Pham Dinh, H., Nguyen Huy, H., & El-Haj, M. (2026). *VietJobs: A Vietnamese Job Advertisement Dataset*. LREC 2026 (VinUniversity). arXiv:2603.05262.
  - Bài báo: https://aclanthology.org/2026.lrec-1.501/
  - Mã nguồn: https://github.com/VinNLP/VietJobs
  - Dữ liệu: https://huggingface.co/datasets/dinhieufam/VietJobs (`VietJobs.csv`, ~103 MB)
- **Thu thập:** §3.1 bài LREC ghi tháng 7/2025, sử dụng Crawl4AI và trích xuất các trường với GPT-4o và Gemini 2.5. README của tác giả ghi khoảng dữ liệu tháng 7–10/2025. CSV không có cột ngày đăng để đối chiếu hai thông tin này.
- **Giấy phép và phạm vi sử dụng:** repo tác giả ghi MIT, bản arXiv ghi CC BY 4.0. Trang phát hành CSV chưa ghi giấy phép riêng và đề xuất thêm metadata MIT vẫn đang mở. Giảng viên đã duyệt lựa chọn VietJobs cho đồ án. Nhóm chưa có xác nhận riêng về quyền sử dụng CSV cho mục đích giáo dục. Nhóm trích dẫn nguồn và giữ CSV/Parquet ngoài Git. [Trang phát hành CSV](https://huggingface.co/datasets/dinhieufam/VietJobs) · [Đề xuất thêm metadata MIT](https://huggingface.co/datasets/dinhieufam/VietJobs/discussions/2)

## 2. Quy mô & cấu trúc
**48.092 dòng × 18 cột** (đạt yêu cầu ≥ 3.000 dòng, ≥ 10 cột). Sau làm sạch (chỉ Việt Nam, bỏ tin đăng trùng): 36.457 dòng.

| Nhóm | Cột |
|---|---|
| Công việc | `job_title`, `category` (16 ngành), `contract_type`, `working_hours` |
| Địa điểm | `location`, `country` |
| Yêu cầu | `experience_required`, `qualifications`, `technical_skills`, `soft_skills`, `languages_required`, `requirements_text` |
| Lương | `salary`, `salary_min`, `salary_max`, `salary_avg` (triệu VND; 28,5% "Thoả thuận") |
| Khác | `benefits`, `description` |

## 3. Sáu câu hỏi nghiên cứu
| # | Người | Câu hỏi |
|---|---|---|
| Q1 | Đăng | Lương khác nhau thế nào theo vùng (Hà Nội / TP.HCM / tỉnh khác) và theo ngành? |
| Q2 | Đăng | Lương đăng tuyển chênh lệch thế nào theo kinh nghiệm yêu cầu và ngành? |
| Q3 | Tiến | Tin để lương "Thoả thuận" tập trung ở ngành / mức kinh nghiệm / vùng nào? |
| Q4 | Tiến | Phúc lợi nào phổ biến nhất; lương cao có đi kèm nhiều phúc lợi hơn không? |
| Q5 | Hiếu | Kỹ năng nào được tuyển nhiều nhất theo ngành; kỹ năng nào gắn với lương cao hơn? |
| Q6 (ML) | Hiếu | Dự đoán mức lương đăng tuyển từ ngành, vùng, kinh nghiệm, loại hợp đồng và văn bản tin tuyển dụng (baseline vs Ridge vs Gradient Boosting). |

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
