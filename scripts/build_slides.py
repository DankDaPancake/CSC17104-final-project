"""Sinh slide PDF (16:9) từ hình trong reports/figures và số liệu trong report.

Chạy SAU khi notebook 02–08 đã chạy: python scripts/build_slides.py
Kết quả: slides.pdf ở thư mục gốc của repository.
"""
from pathlib import Path

import re
import subprocess
import sys
import textwrap

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
OUT = ROOT / "slides.pdf"
W, H = 13.33, 7.5

def test_count():
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return int(re.search(r"(\d+) tests? collected", result.stdout).group(1))


def slides(count):
    return [
        ("title", "Thị trường tuyển dụng Việt Nam\nqua dữ liệu VietJobs",
         ["CSC17104 – Lập trình cho Khoa học Dữ liệu · Nhóm drn<5",
          "Lý Huỳnh Minh Đăng (24127272) · Trần Minh Tiến (24127130)",
          "Trương Lê Trung Hiếu (24127169)",
          "12/2026"]),
        ("bullets", "Dữ liệu và làm sạch", [
            "VietJobs (LREC 2026) · 48.092 tin TopCV năm 2025, 18 cột",
            "48.092 tin → 47.957 tin Việt Nam → 36.457 tin sau bỏ trùng",
            "Thoả thuận: 28,5% trên mẫu thô và 29,2% trên mẫu sạch",
            "36.457 → 25.820 tin công bố lương → 25.796 tin lương hợp lệ",
            "Chuẩn hoá địa điểm, trung điểm lương và kinh nghiệm",
            f"{count} kiểm thử tự động cho làm sạch, phân nhóm và mô hình",
        ]),
        ("bullets", "Sáu câu hỏi và người phụ trách", [
            "Đăng · Q1 Lương theo vùng và ngành · Q2 Kinh nghiệm và lương",
            "Tiến · Q3 Công bố lương · Q4 Phúc lợi và lương",
            "Hiếu · Q5 Kỹ năng và lương · Q6 Dự đoán mức lương đăng tuyển",
        ]),
        ("figure", "Q1 — Đăng · Lương theo ngành và vùng", "q1_heatmap_category_region.png",
         ["Hà Nội 13,5 triệu, TP.HCM và các địa phương còn lại 12,5 triệu/tháng",
          "CNTT 18 triệu, Y tế/Dược 13 triệu, Nghề khác 11 triệu/tháng",
          "Thứ hạng của TP.HCM và nhóm còn lại đảo chiều giữa CNTT và Xây dựng/BĐS",
          "Hà Nội cao hơn TP.HCM 5,61% sau khi tính đến ngành và kinh nghiệm"]),
        ("figure", "Q2 — Đăng · Kinh nghiệm và lương", "q2_salary_by_experience.png",
         ["Mỗi năm kinh nghiệm yêu cầu gắn với +21,14% thô và +22,15% sau điều chỉnh",
          "Marketing +33,2%, Thiết kế +22,8%, Xây dựng/BĐS +11,8% mỗi năm",
          "Giữ tin yêu cầu tối đa 5 năm cho ước tính +22,76%",
          "Giữ tin toàn thời gian cho ước tính +19,24%"]),
        ("figure", "Q3 — Tiến · Tin lương thoả thuận", "q3_negotiable_by_exp_region_contract.png",
         ["29,2% tin sạch để lương thoả thuận",
          "Hà Nội 21,6%, TP.HCM 34,8% và nhóm còn lại 36,0%",
          "Nhóm trên 5 năm có 68,6% tin thoả thuận (188 tin)"]),
        ("figure", "Q3 — Tiến · Odds ratio điều chỉnh", "q3_adjusted_odds_ratio.png",
         ["TP.HCM so với Hà Nội có OR 2,01 (CI95 1,91–2,12)",
          "Trên 5 năm so với không yêu cầu có OR 8,41",
          "Thực tập so với toàn thời gian có OR 3,16"]),
        ("figure", "Q4 — Tiến · Phúc lợi và lương", "q4_diff_high_vs_low.png",
         ["Bảo hiểm bắt buộc xuất hiện ở 70,9% tin",
          "Nhóm lương cao có thưởng KPI nhiều hơn 13,5 điểm phần trăm",
          "Đào tạo ít hơn 5,3 điểm phần trăm",
          "Tương quan giữa số nhóm phúc lợi và lương là ρ = 0,14"]),
        ("figure", "Q5 — Hiếu · Kỹ năng và lương", "q5_skill_salary_premium.png",
         ["Trong cùng ngành: SQL +7,2 triệu, Python +6,2 và JavaScript +5,5",
          "13 kỹ năng có CI95 hoàn toàn dương",
          "Canva và CapCut vẫn âm sau phân tầng",
          "Cố định kinh nghiệm: SQL, Python, JS chỉ còn 2 ô CNTT"]),
        ("figure", "Q6 — Hiếu · Dự đoán lương đăng tuyển", "q6_model_comparison.png",
         ["MAE (triệu/tháng): Ridge 3,655, HGB 3,901",
          "Baseline 5,349 triệu/tháng. Ridge giảm 32%",
          "Che số tiền trước khi chia nhóm. Chọn mô hình qua GroupKFold",
          "0 nhóm văn bản trùng train/test"]),
        ("figure", "Q6 — Hiếu · Sai số theo mức lương", "q6_error_analysis.png",
         ["MAE 62,66 triệu/tháng cho 24 tin trên 50 triệu/tháng",
          "Sai số có dấu trung vị: −41,99 triệu/tháng",
          "8 sai số lớn nhất đều dự đoán thấp"]),
        ("figure", "Q6 — Hiếu · Tín hiệu trong văn bản", "q6_ridge_coefficients.png",
         ["Permutation Ridge: văn bản quan trọng nhất",
          "Tín hiệu: trưởng phòng, manager, thực tập",
          "Bigram chưa tách từ cần đọc trong ngữ cảnh"]),
        ("bullets", "Phát hiện chính · Làm sao biết kết quả đúng?", [
            "Odds thoả thuận của nhóm trên 5 năm gấp 8,41 lần nhóm không yêu cầu kinh nghiệm",
            "Khoảng tin cậy và cỡ hiệu ứng bổ sung cho p-value",
            "Phân tầng và hồi quy điều chỉnh ngành, vùng hoặc kinh nghiệm",
            "Kiểm tra lại khi đổi trần lương, loại tin nhiều địa điểm và tăng hỗ trợ",
            "Chia theo nhóm văn bản trước khi chọn mô hình và đo sai số trên test",
        ]),
        ("bullets", "Hạn chế và hướng phát triển", [
            "Một nền tảng và một giai đoạn; lương là trung điểm đăng tuyển",
            "Lương thoả thuận có thể thiếu không ngẫu nhiên",
            "Regex có thể bỏ sót kỹ năng. TF-IDF chưa tách từ tiếng Việt",
            "Mở rộng dữ liệu theo nền tảng và thời gian, kiểm tra theo doanh nghiệp",
            "Thử tách từ và dự đoán các phân vị lương",
        ]),
    ]


def _title(fig, text):
    fig.text(0.05, 0.9, text, fontsize=28, weight="bold", color="#1f3b57")
    fig.add_artist(plt.Line2D([0.05, 0.95], [0.87, 0.87], color="#1f3b57", lw=2))


def wrap_line(line, width):
    words = line.split()
    if len(words) > 1:
        line = " ".join(words[:-2] + ["\N{NO-BREAK SPACE}".join(words[-2:])])
    return textwrap.fill(line, width, subsequent_indent="    ", break_long_words=False, break_on_hyphens=False)


def render(pdf, slide):
    fig = plt.figure(figsize=(W, H))
    kind = slide[0]
    if kind == "title":
        fig.patch.set_facecolor("#1f3b57")
        fig.text(0.5, 0.60, slide[1], ha="center", fontsize=37, weight="bold", color="white")
        for i, line in enumerate(slide[2]):
            fig.text(0.5, 0.42 - i * 0.07, line, ha="center", fontsize=18, color="#dde6ee")
    elif kind == "bullets":
        _title(fig, slide[1])
        y = 0.76
        for line in slide[2]:
            wrapped = wrap_line(line, 74)
            fig.text(0.07, y, "•  " + wrapped, fontsize=19, color="#222", va="top")
            y -= 0.1 + 0.05 * wrapped.count(chr(10))
    else:
        _title(fig, slide[1])
        img = mpimg.imread(FIG / slide[2])
        wide = img.shape[1] / img.shape[0] > 2.2
        if wide:  # hình rộng: chiếm cả chiều ngang, ghi chú bên dưới
            ax = fig.add_axes([0.04, 0.3, 0.92, 0.55])
            ax.imshow(img)
            ax.axis("off")
            for i, line in enumerate(slide[3]):
                fig.text(0.07 + (i % 2) * 0.45, 0.22 - (i // 2) * 0.10, "•  " + wrap_line(line, 39), fontsize=16, color="#222", va="top")
        else:
            ax = fig.add_axes([0.04, 0.05, 0.58, 0.78])
            ax.imshow(img)
            ax.axis("off")
            y = 0.76
            for line in slide[3]:
                wrapped = wrap_line(line, 32)
                fig.text(0.64, y, "•  " + wrapped, fontsize=15, color="#222", va="top")
                y -= 0.09 + 0.045 * wrapped.count(chr(10))
    pdf.savefig(fig)
    plt.close(fig)


def main():
    deck = slides(test_count())
    missing = [s[2] for s in deck if s[0] == "figure" and not (FIG / s[2]).exists()]
    if missing:
        raise SystemExit(f"Thiếu hình (chạy notebook trước): {missing}")
    with PdfPages(OUT) as pdf:
        for s in deck:
            render(pdf, s)
    print("Saved", OUT, f"({len(deck)} slides)")


if __name__ == "__main__":
    main()
