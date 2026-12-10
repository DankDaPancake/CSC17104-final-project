"""Sinh notebook 03, 04, 07 (Q1, Q2, Q5); Q3–Q4 ở build_nb_q3_q4.py. Chạy từ thư mục gốc: python scripts/build_nb_analysis.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nbtools import SETUP, build  # noqa: E402

LIMIT = """
**Hạn chế chung:** dữ liệu chỉ từ TopCV (2025), là **lương đăng tuyển** (không phải lương thực nhận),
và ~29% tin không công bố lương. Kết luận chỉ mô tả thị trường tin tuyển dụng trên nền tảng này.
"""
AUTO = "\n*Nhận xét trên được sinh tự động từ số liệu — thành viên phụ trách cần đọc lại và diễn giải bằng lời của mình.*"

# ---------------- Q1 ----------------
build("notebooks/03_q1_salary_region_category.ipynb", [
("md", """
# Q1. Lương khác nhau thế nào theo vùng và theo ngành?
**Người phụ trách:** Đăng

**Động lực:** người tìm việc cân nhắc chuyển vùng/ngành cần biết mức chênh lệch lương trên tin tuyển dụng.
**Phương pháp:** trung vị `salary_avg_num` (triệu VND/tháng) theo vùng × ngành; kiểm định Kruskal-Wallis và
Mann-Whitney (phi tham số vì lương lệch phải mạnh).

**Tiêu chí chiều sâu:** D2 (bảng pivot), D4 (kiểm soát ngành và kinh nghiệm), D5 (CI và cỡ hiệu ứng), D6 (độ nhạy).
"""),
("md", "## §3.4 Tiền xử lý\nDùng tin có lương hợp lệ, tạo ô ngành × vùng và ẩn ô dưới 30 tin. Kiểm tra riêng nhóm 1–2 năm và ba định nghĩa mẫu/lương."),
("code", SETUP),
("md", "## 1. Phân bố lương theo vùng"),
("code", """
by_region = sal.groupby("region", observed=True)["salary_avg_num"].describe()[["count", "25%", "50%", "75%", "mean"]].round(1)
display(by_region.rename(index={"Khác": "Địa phương còn lại"}))
fig, ax = plt.subplots(figsize=(7, 4))
sns.boxplot(data=sal, x="region", y="salary_avg_num", order=REGIONS, showfliers=False, ax=ax, color="#7aa6c2")
ax.set(xlabel="Vùng", ylabel="Lương đăng tuyển (trung điểm, triệu VND/tháng)", title="Lương đăng tuyển theo vùng (ẩn điểm ngoại lai)")
savefig("q1_salary_by_region.png")
"""),
("code", """
from scipy.stats import kruskal, mannwhitneyu
groups = [g["salary_avg_num"].values for _, g in sal.groupby("region", observed=True)]
H, p = kruskal(*groups)
print(f"Kruskal-Wallis giữa 3 vùng: H = {H:.1f}, p = {p:.2e}")
_, p_hn_hcm = mannwhitneyu(sal.loc[sal.region == "Hà Nội", "salary_avg_num"], sal.loc[sal.region == "TP.HCM", "salary_avg_num"])
print(f"Mann-Whitney Hà Nội vs TP.HCM: p = {p_hn_hcm:.2e}")
"""),
("md", """Trong mẫu tin TopCV có công bố lương, trung vị lương tại Hà Nội cao hơn 1 triệu đồng/tháng so với hai nhóm còn lại. TP.HCM và nhóm địa phương còn lại có cùng mức trung vị. Khi so riêng Hà Nội với TP.HCM, Cliff’s delta bằng 0,087, cho thấy cỡ hiệu ứng nhỏ."""),
("md", "## 2. Lương theo ngành"),
("code", """
by_cat = sal.groupby("cat")["salary_avg_num"].agg(["count", "median", "mean"]).sort_values("median", ascending=False).round(1)
display(by_cat)
display(by_cat.loc[["CNTT", "Y tế/Dược", "Nghề khác"], ["count", "median"]])
order = by_cat.index
fig, ax = plt.subplots(figsize=(8, 6))
sns.boxplot(data=sal, y="cat", x="salary_avg_num", order=order, showfliers=False, ax=ax, color="#9cc59a")
ax.set(ylabel="", xlabel="Lương đăng tuyển (trung điểm, triệu VND/tháng)", title="Lương đăng tuyển theo ngành")
savefig("q1_salary_by_category.png")
"""),
("md", """Trong mẫu, mức lương trung vị đạt 18 triệu đồng/tháng ở ngành CNTT, 13 triệu đồng/tháng ở Y tế/Dược và 11 triệu đồng/tháng ở nhóm Nghề khác. Chênh lệch giữa trung vị cao nhất và thấp nhất theo ngành là 7 triệu đồng/tháng, so với 1 triệu đồng/tháng giữa ba nhóm địa phương."""),
("md", "## 3. Ngành × vùng"),
("code", """
pivot = sal.pivot_table(index="cat", columns="region", values="salary_avg_num", aggfunc="median", observed=True).loc[order]
counts = sal.pivot_table(index="cat", columns="region", values="salary_avg_num", aggfunc="count", observed=True).loc[order]
print(f"Heatmap: {len(sal):,} tin → {pivot.size} ô; hiện {(counts >= 30).sum().sum()} ô, ẩn {pivot.size - (counts >= 30).sum().sum()} ô")
pivot = pivot.where(counts >= 30)  # ô < 30 tin không đủ tin cậy
examples = ["CNTT", "Xây dựng/BĐS"]
display(pivot.loc[examples].rename(columns={"Khác": "Địa phương còn lại"}))
fig, ax = plt.subplots(figsize=(7, 7))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Blues", ax=ax, cbar_kws={"label": "Trung vị lương (triệu)"})
ax.set(xlabel="", ylabel="", title="Trung vị lương theo ngành × vùng (ô < 30 tin bị ẩn)")
savefig("q1_heatmap_category_region.png")
gap = (pivot["Hà Nội"] - pivot["Khác"]).dropna().sort_values(ascending=False)
gap.to_frame("Chênh lệch Hà Nội − tỉnh khác (triệu)").round(1)
"""),
("md", """Trong ngành CNTT, TP.HCM có trung vị lương 15,5 triệu đồng/tháng, so với 14,0 triệu đồng/tháng ở nhóm địa phương còn lại. Trong ngành Xây dựng/BĐS, nhóm địa phương còn lại có trung vị 16,0 triệu đồng/tháng, cao hơn mức 14,8 triệu đồng/tháng của TP.HCM. Khi gộp tất cả các ngành, hai nhóm có cùng trung vị lương. Khi xét riêng CNTT và Xây dựng/BĐS, thứ hạng của hai nhóm đảo chiều."""),
("md", '## Kiểm soát nhiễu, khoảng tin cậy và độ nhạy'),
("code", """
from sklearn.linear_model import LinearRegression
from src.cleaning import parse_salary_avg

top = sal.cat.value_counts().head(8).index
stratum = sal.loc[sal.experience_level.eq("1-2 năm") & sal.cat.isin(top)]
print(f"Tầng 1–2 năm, tám ngành: {len(sal):,} → {len(stratum):,} tin")
display(stratum.pivot_table(index="cat", columns="region", values="salary_avg_num",
                            aggfunc=["median", "size"], observed=True))
fit_data = sal.dropna(subset=["experience_months"])
print(f"Hồi quy lương: {len(sal):,} → {len(fit_data):,} tin có kinh nghiệm xác định")
region = pd.Categorical(fit_data.region, categories=["Hà Nội", "TP.HCM", "Khác"])
design = pd.get_dummies(fit_data.assign(region=region)[["region", "cat", "experience_months"]], drop_first=True)
ols = LinearRegression().fit(design, np.log(fit_data.salary_avg_num))
coef = pd.Series(ols.coef_, index=design.columns)
display((100 * np.expm1(-coef.filter(like="region_"))).round(2).to_frame("% Hà Nội cao hơn vùng đối chiếu"))

rng = np.random.default_rng(42)
ci = {}
for name, group in sal.groupby("region", observed=True):
    values = group.salary_avg_num.to_numpy()
    draws = [np.median(rng.choice(values, len(values))) for _ in range(500)]
    ci[name] = [np.median(values), *np.percentile(draws, [2.5, 97.5])]
display(pd.DataFrame.from_dict(ci, orient="index", columns=["Trung vị", "CI95 thấp", "CI95 cao"]))
hn, hcm = [sal.loc[sal.region.eq(r), "salary_avg_num"] for r in ["Hà Nội", "TP.HCM"]]
u = mannwhitneyu(hn, hcm).statistic
print(f"Cliff's delta (Hà Nội so với TP.HCM): {2*u/(len(hn)*len(hcm))-1:.3f}")

variants = {
    "Trung điểm ≤200M": sal,
    "Trung điểm ≤100M": sal.loc[sal.salary_avg_num.le(100)],
    "Một địa điểm": sal.loc[~sal.multi_location],
    "salary_avg gốc": sal.assign(salary_avg_num=sal.salary_avg.map(parse_salary_avg)),
}
for name, variant in variants.items():
    print(f"{name}: {len(sal):,} → {len(variant):,}")
for col in ["region", "cat"]:
    display(pd.DataFrame({k: v.groupby(col, observed=True).salary_avg_num.median()
                          for k, v in variants.items()}).round(2))
"""),
("md", """Sau khi tính đến ngành và kinh nghiệm yêu cầu, mô hình ước tính lương đăng tuyển ở Hà Nội cao hơn TP.HCM 5,61%. Ước tính này so sánh hai địa phương khi giữ ngành và kinh nghiệm yêu cầu như nhau."""),
("md", "### Đối chiếu số liệu Q1"),
("code", """
med = sal.groupby("region", observed=True)["salary_avg_num"].median()
print(f"- Trung vị lương: Hà Nội {med['Hà Nội']:.1f}, TP.HCM {med['TP.HCM']:.1f}, tỉnh khác {med['Khác']:.1f} triệu/tháng; "
      f"khác biệt có ý nghĩa thống kê (Kruskal-Wallis p = {p:.1e}; Hà Nội vs TP.HCM Mann-Whitney p = {p_hn_hcm:.1e}) "
      f"nhưng nhỏ về độ lớn.")
print(f"- Ngành trả cao nhất (trung vị): {by_cat.index[0]} ({by_cat['median'].iloc[0]:.1f}), {by_cat.index[1]} ({by_cat['median'].iloc[1]:.1f}); "
      f"thấp nhất: {by_cat.index[-1]} ({by_cat['median'].iloc[-1]:.1f}).")
print(f"- Chênh lệch giữa ngành cao nhất và thấp nhất ≈ {by_cat['median'].iloc[0] - by_cat['median'].iloc[-1]:.1f} triệu; "
      f"giữa các vùng ≈ {med.max() - med.min():.1f} triệu.")
"""),
("md", """## 4. Kết luận

Tóm lại, chênh lệch lương theo địa phương thay đổi tùy ngành. Kết quả này mô tả các tin TopCV có công bố lương trong mẫu. Tỷ lệ tin ghi lương “thỏa thuận” có thể khác nhau giữa các địa phương và ảnh hưởng đến kết quả so sánh. Q3 sẽ xem xét sự khác biệt về tỷ lệ này."""),
])

# ---------------- Q2 ----------------
build("notebooks/04_q2_experience_salary.ipynb", [
("md", """
# Q2. Lương đăng tuyển chênh lệch thế nào theo kinh nghiệm yêu cầu và ngành?
**Người phụ trách:** Đăng

**Động lực:** Ứng viên cân nhắc vị trí có yêu cầu senior hơn hoặc đổi ngành cần ước lượng chênh lệch lương theo kinh nghiệm yêu cầu.

**Phương pháp:** trung vị lương theo `experience_level`; hồi quy tuyến tính `log(lương) ~ experience_months` cho
toàn bộ và cho 8 ngành nhiều tin nhất → % tăng lương mỗi năm = `exp(12·β) − 1`.

**Tiêu chí chiều sâu:** D4 (điều chỉnh ngành và vùng), D5 (CI bootstrap), D6 (độ nhạy theo kinh nghiệm và hợp đồng).
"""),
("md", "## §3.4 Tiền xử lý\nDùng tin có lương hợp lệ và kinh nghiệm xác định. Chọn tám ngành cho hồi quy, bốn ngành và tối đa 60 tháng cho đường trung vị."),
("code", SETUP),
("md", "## 1. Lương theo mức kinh nghiệm"),
("code", """
levels = [l for l in EXPERIENCE_LEVELS if l != "Không rõ"]
by_lvl = sal.groupby("experience_level", observed=True)["salary_avg_num"].agg(["count", "median", "mean"]).reindex(levels).round(1)
display(by_lvl)
fig, ax = plt.subplots(figsize=(8, 4))
labels = [f"{level} · n={count:,}" for level, count in by_lvl["count"].items()]
colors = ["#21665d" if level == "Trên 5 năm" else "#a9bfd2" for level in by_lvl.index]
ax.barh(labels, by_lvl["median"], color=colors)
ax.set(xlabel="Trung vị lương đăng tuyển (triệu VND/tháng)", ylabel="Kinh nghiệm yêu cầu",
       title="Lương đăng tuyển theo kinh nghiệm yêu cầu", ylim=(len(labels) - 0.5, -0.5))
savefig("q2_salary_by_experience.png")
"""),
("md", """Trung vị lương đăng tuyển tăng qua các bậc kinh nghiệm yêu cầu và cao nhất ở nhóm trên 5 năm. Mức trung vị 37,5 triệu đồng/tháng của nhóm này được tính từ 59 tin có lương hợp lệ, nên cần thận trọng khi diễn giải."""),
("md", """## 2. Ước tính thô và ước tính đã điều chỉnh

Trên toàn mẫu, mỗi năm kinh nghiệm yêu cầu cao hơn gắn với mức lương đăng tuyển ước tính cao hơn 21,14% theo mô hình thô (khoảng tin cậy 95% từ 20,5% đến 21,7%). Khi so sánh các tin trong cùng ngành và cùng nhóm địa phương có yêu cầu kinh nghiệm chênh nhau một năm, ước tính sau điều chỉnh là 22,15%."""),
("md", "### Hồi quy log-lương theo số tháng kinh nghiệm, từng ngành"),
("code", """
from scipy.stats import linregress
known = sal.dropna(subset=["experience_months"])
print(f"Kinh nghiệm xác định: {len(sal):,} → {len(known):,}")
rows = []
top_cats = known["cat"].value_counts().head(8).index
print(f"Tám ngành: {len(known):,} → {known.cat.isin(top_cats).sum():,}")
for name, g in [("Toàn bộ", known)] + [(c, known[known.cat == c]) for c in top_cats]:
    r = linregress(g["experience_months"], np.log(g["salary_avg_num"]))
    rows.append({"ngành": name, "n": len(g), "β/tháng": r.slope, "% tăng/năm": (np.exp(12 * r.slope) - 1) * 100,
                 "R²": r.rvalue ** 2, "p": r.pvalue})
growth = pd.DataFrame(rows).set_index("ngành")
# Khoảng tin cậy 95% cho % tăng/năm bằng bootstrap (500 lần)
rng = np.random.default_rng(42)
ci = {}
for name, g in [("Toàn bộ", known)] + [(c, known[known.cat == c]) for c in top_cats]:
    xm, ly = g["experience_months"].to_numpy(), np.log(g["salary_avg_num"].to_numpy())
    boots = []
    for _ in range(500):
        i = rng.integers(0, len(g), len(g))
        boots.append((np.exp(12 * linregress(xm[i], ly[i]).slope) - 1) * 100)
    ci[name] = np.percentile(boots, [2.5, 97.5])
growth["CI95 thấp"] = [ci[n][0] for n in growth.index]
growth["CI95 cao"] = [ci[n][1] for n in growth.index]
growth = growth.sort_values("% tăng/năm", ascending=False)
display(growth.round({"β/tháng": 4, "% tăng/năm": 1, "R²": 3, "CI95 thấp": 1, "CI95 cao": 1}))
example_industries = ["Marketing/Truyền thông", "Thiết kế/Nghệ thuật", "Xây dựng/BĐS"]
display(growth.loc[example_industries, ["n", "% tăng/năm", "CI95 thấp", "CI95 cao"]].round(1))
fig, ax = plt.subplots(figsize=(7, 4))
gg = growth.drop("Toàn bộ").sort_values("% tăng/năm")
ax.barh(gg.index, gg["% tăng/năm"], color="#c98b6b",
        xerr=[gg["% tăng/năm"] - gg["CI95 thấp"], gg["CI95 cao"] - gg["% tăng/năm"]], capsize=3)
ax.axvline(growth.loc["Toàn bộ", "% tăng/năm"], ls="--", c="k", label="Toàn bộ")
ax.set(xlabel="% tăng lương mỗi năm kinh nghiệm", ylabel="", title="Mức tăng lương theo kinh nghiệm, theo ngành")
ax.legend()
savefig("q2_growth_by_category.png")
"""),
("md", """Hồi quy riêng cho từng ngành cho thấy chênh lệch lương đăng tuyển ước tính ứng với một năm kinh nghiệm yêu cầu khác nhau giữa tám ngành được phân tích. Marketing/Truyền thông có ước tính cao nhất, 33,2% (khoảng tin cậy 95% từ 31,2% đến 35,7%). Thiết kế/Nghệ thuật đạt 22,8% (20,8%–25,2%), còn Xây dựng/BĐS có ước tính thấp nhất, 11,8% (10,4%–13,3%)."""),
("code", """
# Trung vị lương theo năm kinh nghiệm (0–5 năm) cho 4 ngành nhiều tin nhất
tmp = sal[sal.experience_months <= 60].assign(years=lambda d: (d.experience_months // 12).astype(int))
curve_sample = tmp[tmp.cat.isin(top_cats[:4])]
print(f"Tối đa 60 tháng: {len(sal):,} → {len(tmp):,}; bốn ngành: {len(tmp):,} → {len(curve_sample):,}")
curve = curve_sample.groupby(["cat", "years"])["salary_avg_num"].median().unstack(0)
ax = curve.plot(marker="o", figsize=(7, 4))
ax.set(xlabel="Số năm kinh nghiệm yêu cầu", ylabel="Trung vị lương (triệu VND/tháng)", title="Trung vị lương theo năm kinh nghiệm")
ax.legend(title="Ngành")
savefig("q2_salary_curve.png")
"""),
("md", '## Kiểm soát ngành, vùng và độ nhạy'),
("code", """
from sklearn.linear_model import LinearRegression
scenarios = {
    "Toàn bộ": known,
    "Tối đa 60 tháng": known.loc[known.experience_months.le(60)],
    "Toàn thời gian": known.loc[known.contract_type.eq("Toàn thời gian")],
}
estimates = {}
for name, subset in scenarios.items():
    print(f"{name}: {len(known):,} → {len(subset):,}")
    log_salary = np.log(subset.salary_avg_num)
    design = pd.get_dummies(subset[["experience_months", "cat", "region"]], drop_first=True)
    model = LinearRegression().fit(design, log_salary)
    estimates[name] = [len(subset), 100*np.expm1(12*linregress(subset.experience_months, log_salary).slope),
                       100*np.expm1(12*model.coef_[0])]
display(pd.DataFrame.from_dict(estimates, orient="index", columns=["n", "%/năm thô", "%/năm điều chỉnh"]).round(2))
"""),
("md", """Trên toàn mẫu, ước tính đã điều chỉnh là +22,15%. Khi chỉ giữ các tin yêu cầu tối đa 5 năm kinh nghiệm, con số này là +22,76%. Khi chỉ giữ các tin toàn thời gian, ước tính là +19,24%. Kết quả khi giới hạn tối đa 5 năm gần với mức toàn mẫu hơn. Mối liên hệ giữa kinh nghiệm yêu cầu và lương vẫn dương qua cả hai phép kiểm tra độ nhạy."""),
("md", "### Đối chiếu số liệu Q2"),
("code", """
t = growth.drop("Toàn bộ")
g0 = growth.loc["Toàn bộ"]
print(f"- Tổng thể, mỗi năm kinh nghiệm yêu cầu gắn với lương đăng tuyển cao hơn ≈ {g0['% tăng/năm']:.1f}% "
      f"(CI95: {g0['CI95 thấp']:.1f}–{g0['CI95 cao']:.1f}%).")
print(f"- Trung vị: 'Không yêu cầu' {by_lvl.loc['Không yêu cầu', 'median']:.1f} → '1-2 năm' {by_lvl.loc['1-2 năm', 'median']:.1f} → "
      f"'3-5 năm' {by_lvl.loc['3-5 năm', 'median']:.1f} → 'Trên 5 năm' {by_lvl.loc['Trên 5 năm', 'median']:.1f} triệu "
      f"(nhóm cuối chỉ có {int(by_lvl.loc['Trên 5 năm', 'count'])} tin — cần thận trọng).")
print(f"- Tăng nhanh nhất: {t.index[0]} ({t['% tăng/năm'].iloc[0]:.1f}%/năm, CI95 {t['CI95 thấp'].iloc[0]:.0f}–{t['CI95 cao'].iloc[0]:.0f}); "
      f"chậm nhất: {t.index[-1]} ({t['% tăng/năm'].iloc[-1]:.1f}%/năm, CI95 {t['CI95 thấp'].iloc[-1]:.0f}–{t['CI95 cao'].iloc[-1]:.0f}).")
print(f"- R² tổng thể ≈ {growth.loc['Toàn bộ', 'R²']:.2f}: kinh nghiệm chỉ giải thích một phần biến động lương.")
"""),
("md", """## 3. Kết luận

Tóm lại, các tin yêu cầu nhiều kinh nghiệm hơn thường đăng mức lương cao hơn, với mức chênh lệch khác nhau giữa các ngành. Dữ liệu chỉ cho phép so sánh giữa các tin tuyển dụng trong cùng giai đoạn. Để đánh giá mức tăng lương của một cá nhân, cần theo dõi lương của người đó theo thời gian. Sau yếu tố kinh nghiệm, Q5 sẽ tìm hiểu những kỹ năng nào gắn với mức lương cao hơn khi so trong cùng một ngành, rồi kiểm tra lại khi cố định thêm bậc kinh nghiệm."""),
])

# Q3 and Q4 are generated by scripts/build_nb_q3_q4.py.

# ---------------- Q5 ----------------
build("notebooks/07_q5_skills.ipynb", [
("md", """
# Q5. Kỹ năng nào được tuyển nhiều nhất theo ngành? Kỹ năng nào gắn với lương cao hơn?
**Người phụ trách:** Hiếu

**Động lực:** Người tìm việc cần chọn kỹ năng để học và đối chiếu các yêu cầu phổ biến trong ngành mục tiêu.

**Phương pháp:** `technical_skills` là văn bản tự do (~29.000 cách viết) → gom về 32 nhóm kỹ năng bằng regex
(`src/taxonomy.py`). Đếm theo ngành; với mỗi kỹ năng có ≥ 100 tin có lương: so sánh trung vị lương **trong cùng ngành**
(có vs không có kỹ năng) rồi lấy trung bình có trọng số — tránh nhầm "kỹ năng IT lương cao" chỉ vì ngành IT lương cao.
Sau đó kiểm tra độ nhạy khi so trong cùng **ngành × bậc kinh nghiệm**, ghi rõ số ô và số tin còn lại.

**Tiêu chí chiều sâu:** D2 (explode), D3 (nhóm kỹ năng từ văn bản), D4 (kiểm soát ngành và kinh nghiệm), D5 (CI bootstrap), D6 (độ nhạy theo ngưỡng hỗ trợ).
"""),
("md", "## §3.4 Tiền xử lý\nBung các nhóm kỹ năng để tính tỉ lệ. Chỉ ước lượng chênh lệch lương cho nhóm có ít nhất 100 tin công bố lương hợp lệ và đủ tin có/không trong mỗi tầng."),
("code", SETUP),
("code", """
from src.taxonomy import SKILL_GROUPS, tag_items
df["skill_tags"] = df["technical_skills_list"].map(lambda l: tag_items(l, SKILL_GROUPS))
print(f"Tin có ≥1 nhóm kỹ năng nhận diện được: {(df.skill_tags.map(len) > 0).mean():.1%} "
      f"(tin có liệt kê kỹ năng: {(df.n_technical_skills > 0).mean():.1%})")
top_cats = df["cat"].value_counts().head(6).index
expanded = df[["cat", "skill_tags"]].explode("skill_tags")
ex = expanded.dropna()
print(f"Bung kỹ năng: {len(df):,} → {len(expanded):,}; bỏ trống → {len(ex):,}")
print(f"Sáu ngành hiển thị: {len(ex):,} → {ex.cat.isin(top_cats).sum():,} dòng kỹ năng")
share = (ex.groupby("cat")["skill_tags"].value_counts() / df["cat"].value_counts()).mul(100).rename("% tin")
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for ax, c in zip(axes.flat, top_cats):
    share.loc[c].sort_values(ascending=False).head(8).sort_values().plot.barh(ax=ax, color="#a3be8c")
    ax.set(title=c, xlabel="% tin trong ngành", ylabel="")
fig.suptitle("Kỹ năng phổ biến trong sáu ngành nhiều tin nhất")
savefig("q5_top_skills_by_category.png")
"""),
("md", "## Kỹ năng gắn với lương cao (so sánh trong cùng ngành)"),
("code", """
s = sal.assign(skill_tags=df["skill_tags"])
skill_counts = s.skill_tags.explode().value_counts().reindex(SKILL_GROUPS, fill_value=0)
omitted = skill_counts[skill_counts < 100]
print(f"Nhóm kỹ năng có ít nhất 100 tin lương hợp lệ: {len(SKILL_GROUPS)} → {len(SKILL_GROUPS)-len(omitted)}")
display(omitted.to_frame("Số tin lương hợp lệ bị loại theo nhóm"))
rows = []
for skill in SKILL_GROUPS:
    has = s["skill_tags"].map(lambda t: skill in t)
    if has.sum() < 100:
        continue
    strata = []
    for c, g in s.groupby("cat"):
        h = has.loc[g.index]
        if h.sum() >= 10 and (~h).sum() >= 10:
            strata.append((g.loc[h, "salary_avg_num"].to_numpy(), g.loc[~h, "salary_avg_num"].to_numpy()))
    weights = [len(a) for a, b in strata]
    diffs = [np.median(a) - np.median(b) for a, b in strata]
    boots, rng = [], np.random.default_rng(42)
    for _ in range(300):
        if strata:
            bd = [np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for a, b in strata]
            boots.append(np.average(bd, weights=weights))
    lo, hi = np.percentile(boots, [2.5, 97.5]) if boots else (np.nan, np.nan)
    rows.append({"kỹ năng": skill, "số tin": int(has.sum()), "CI95 thấp": lo, "CI95 cao": hi,
                 "trung vị có (triệu)": s.loc[has, "salary_avg_num"].median(),
                 "chênh lệch thô": s.loc[has, "salary_avg_num"].median() - s.loc[~has, "salary_avg_num"].median(),
                 "chênh lệch trong ngành": np.average(diffs, weights=weights) if diffs else np.nan})
prem = pd.DataFrame(rows).set_index("kỹ năng").sort_values("chênh lệch trong ngành", ascending=False)
display(prem.round(1))
pv = prem.dropna(subset=["chênh lệch trong ngành"]).sort_values("chênh lệch trong ngành")
v = pv["chênh lệch trong ngành"]
fig, ax = plt.subplots(figsize=(8, 7))
ax.barh(pv.index, v, color=np.where(v > 0, "#a3be8c", "#bf616a"),
        xerr=[v - pv["CI95 thấp"], pv["CI95 cao"] - v], capsize=2)
ax.axvline(0, c="k")
ax.set(xlabel="Chênh lệch trung vị lương (triệu), có vs không có kỹ năng, trong cùng ngành", ylabel="",
       title="Kỹ năng gắn với lương đăng tuyển cao hơn")
savefig("q5_skill_salary_premium.png")
"""),
("md", '## Độ nhạy khi kiểm soát kinh nghiệm và tăng hỗ trợ'),
("code", """
rows = []
for skill in prem.index:
    tagged = s.assign(has=s.skill_tags.map(lambda t: skill in t))
    grouped = tagged.groupby(["cat", "experience_level", "has"], observed=True).salary_avg_num.agg(["size", "median"])
    cells = grouped.unstack("has").reindex(columns=pd.MultiIndex.from_product([["size", "median"], [False, True]]))
    row = {"kỹ năng": skill, "trong ngành": prem.loc[skill, "chênh lệch trong ngành"]}
    for support in [10, 20]:
        kept = cells.loc[cells["size"].ge(support).all(axis=1)]
        row[f"ô đủ ≥{support} (tổng {len(cells)})"] = len(kept)
        row[f"số tin ≥{support}"] = int(kept["size"].sum().sum())
        row[f"điều chỉnh ≥{support}"] = (np.average(kept["median"][True]-kept["median"][False],
                                                    weights=kept["size"][True]) if len(kept) else np.nan)
    rows.append(row)
sensitivity = pd.DataFrame(rows).set_index("kỹ năng").fillna(np.nan)
display(sensitivity.round(2))
focus = sensitivity.reindex(["SQL", "Python", "JavaScript", "Canva", "CapCut"])
display(focus.round(2))
for support in [10, 20]:
    estimate = focus[f"điều chỉnh ≥{support}"]
    stable = estimate.notna() & np.sign(estimate).eq(np.sign(focus["trong ngành"]))
    print(f"Ngưỡng {support}: {stable.sum()}/{len(focus)} kỹ năng đối chiếu giữ dấu.")
"""),
("md", """### Cỡ mẫu của ước lượng ngành × kinh nghiệm

Ước lượng ở ngưỡng 20 chỉ dùng các ô ngành × bậc kinh nghiệm có ít nhất 20 tin mỗi phía. Bảng dưới ghi các ô đó,
số tin **có** kỹ năng trong các ô và CI95 bootstrap (lấy lại mẫu trong từng ô, 300 lần)."""),
("code", """
rows = []
rng = np.random.default_rng(42)
for skill in focus.index:
    tagged = s.assign(has=s.skill_tags.map(lambda t: skill in t))
    cells = []
    for key, g in tagged.groupby(["cat", "experience_level"], observed=True):
        a = g.loc[g.has, "salary_avg_num"].to_numpy()
        b = g.loc[~g.has, "salary_avg_num"].to_numpy()
        if len(a) >= 20 and len(b) >= 20:
            cells.append((key, a, b))
    weights = [len(a) for _, a, _ in cells]
    point = np.average([np.median(a) - np.median(b) for _, a, b in cells], weights=weights)
    boots = [np.average([np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b)))
                         for _, a, b in cells], weights=weights) for _ in range(300)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    rows.append({"kỹ năng": skill, "điều chỉnh ≥20": point, "CI95 thấp": lo, "CI95 cao": hi,
                 "số ô": len(cells), "tin có kỹ năng": int(sum(weights)),
                 "tin có kỹ năng (toàn mẫu)": int(tagged.has.sum()),
                 "các ô": "; ".join(f"{c} · {e}" for (c, e), _, _ in cells)})
support20 = pd.DataFrame(rows).set_index("kỹ năng")
display(support20.round(2))
"""),
("md", """SQL, Python và JavaScript chỉ còn hai ô CNTT (1–2 năm và 3–5 năm) ở ngưỡng 20. Ước lượng của ba kỹ năng này vì vậy chỉ mô tả
tin CNTT, dựa trên khoảng 60–140 tin có kỹ năng, nên CI95 rộng hơn ước lượng trong ngành."""),
("md", "### Đối chiếu số liệu Q5"),
("code", """
overall_top = ex["skill_tags"].value_counts()
print(f"- Kỹ năng được yêu cầu nhiều nhất: {', '.join(overall_top.index[:3])}.")
pp = prem.dropna(subset=["chênh lệch trong ngành"])
fmt = lambda k: (f"{k} ({pp.loc[k, 'chênh lệch trong ngành']:+.1f}, CI95 {pp.loc[k, 'CI95 thấp']:+.1f}…"
                 f"{pp.loc[k, 'CI95 cao']:+.1f}; n={pp.loc[k, 'số tin']})")
print("- Gắn với lương cao hơn nhất (trong cùng ngành, triệu VND): " + "; ".join(fmt(k) for k in pp.index[:3]) + ".")
sig = pp[pp["CI95 thấp"] > 0].index.tolist()
print(f"- Kỹ năng có CI95 hoàn toàn > 0: {', '.join(sig) if sig else 'không có'}.")
print(f"- Thấp nhất: {fmt(pp.index[-1])}.")
"""),
("md", """## Kết luận

Các kỹ năng được yêu cầu nhiều nhất là kỹ năng văn phòng và công cụ chuyên ngành: Excel/tin học văn phòng, phần mềm kế toán/MISA và AutoCAD. Đây là yêu cầu nền của nhiều vị trí, chưa phải kỹ năng gắn với lương cao.

Khi so trong cùng ngành, kỹ năng dữ liệu và lập trình gắn với mức lương đăng tuyển cao hơn rõ nhất: SQL +7,2 triệu/tháng, Python +6,2 và JavaScript +5,5, cả ba có CI95 hoàn toàn dương. Phải so trong cùng ngành vì 65–77% tin yêu cầu các kỹ năng này thuộc CNTT, ngành vốn đăng lương cao hơn. So thô sẽ gộp chênh lệch giữa các ngành vào chênh lệch của kỹ năng.

Khi cố định thêm bậc kinh nghiệm, ba kỹ năng vẫn dương (+4,70; +5,80; +3,11 triệu ở ngưỡng 20 tin mỗi phía). Tuy nhiên, ước lượng chỉ còn dựa trên hai ô CNTT (1–2 năm và 3–5 năm) với 65–136 tin có kỹ năng, và CI95 rộng hơn. Cận dưới của JavaScript chỉ còn 0,09. Kết luận chắc chắn hơn là: trong tin CNTT cùng bậc kinh nghiệm, tin yêu cầu SQL hoặc Python đăng lương cao hơn. Với các ngành khác, dữ liệu chưa đủ để khẳng định.

Canva và CapCut có chênh lệch âm ở cả hai cách so. Hai kỹ năng này tập trung ở Marketing/Truyền thông, gần như không xuất hiện trong tin CNTT, và vẫn âm khi so cùng ngành và cùng bậc kinh nghiệm. Có thể chúng thường đi với các vị trí sản xuất nội dung cấp thấp trong ngành. Chênh lệch âm phản ánh loại vị trí thường ghi các công cụ này, không có nghĩa biết Canva làm giảm lương.

Đây là liên hệ trong mẫu tin đăng, không phải quan hệ nhân quả. Regex chỉ nhận diện được ít nhất một nhóm kỹ năng ở 58,9% tin, trong khi 87,3% tin có liệt kê kỹ năng. Tin chưa gắn nhãn bị xếp vào nhóm "không có kỹ năng", nên chênh lệch có thể bị ước lượng thấp đi. Sau kỹ năng, Q6 dùng toàn bộ nội dung tin để thử dự đoán mức lương."""),
("md", LIMIT + "\nChênh lệch là **tương quan**, không phải nhân quả."),
])
print("built 03, 04, 07")
