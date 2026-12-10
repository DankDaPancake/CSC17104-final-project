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
"""),
("code", SETUP),
("md", "## 1. Phân bố lương theo vùng"),
("code", """
by_region = sal.groupby("region", observed=True)["salary_avg_num"].describe()[["count", "25%", "50%", "75%", "mean"]].round(1)
display(by_region)
fig, ax = plt.subplots(figsize=(7, 4))
sns.boxplot(data=sal, x="region", y="salary_avg_num", order=REGIONS, showfliers=False, ax=ax, color="#7aa6c2")
ax.set(xlabel="Vùng", ylabel="Lương trung bình (triệu VND/tháng)", title="Lương đăng tuyển theo vùng (ẩn điểm ngoại lai)")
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
("md", "## 2. Lương theo ngành"),
("code", """
by_cat = sal.groupby("cat")["salary_avg_num"].agg(["count", "median", "mean"]).sort_values("median", ascending=False).round(1)
display(by_cat)
order = by_cat.index
fig, ax = plt.subplots(figsize=(8, 6))
sns.boxplot(data=sal, y="cat", x="salary_avg_num", order=order, showfliers=False, ax=ax, color="#9cc59a")
ax.set(ylabel="", xlabel="Lương trung bình (triệu VND/tháng)", title="Lương đăng tuyển theo ngành")
savefig("q1_salary_by_category.png")
"""),
("md", "## 3. Ngành × vùng"),
("code", """
pivot = sal.pivot_table(index="cat", columns="region", values="salary_avg_num", aggfunc="median", observed=True).loc[order]
counts = sal.pivot_table(index="cat", columns="region", values="salary_avg_num", aggfunc="count", observed=True).loc[order]
pivot = pivot.where(counts >= 30)  # ô < 30 tin không đủ tin cậy
fig, ax = plt.subplots(figsize=(7, 7))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Blues", ax=ax, cbar_kws={"label": "Trung vị lương (triệu)"})
ax.set(xlabel="", ylabel="", title="Trung vị lương theo ngành × vùng (ô < 30 tin bị ẩn)")
savefig("q1_heatmap_category_region.png")
gap = (pivot["Hà Nội"] - pivot["Khác"]).dropna().sort_values(ascending=False)
gap.to_frame("Chênh lệch Hà Nội − tỉnh khác (triệu)").round(1)
"""),
("md", "## 4. Kết luận"),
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
("md", LIMIT + AUTO),
])

# ---------------- Q2 ----------------
build("notebooks/04_q2_experience_salary.ipynb", [
("md", """
# Q2. Mỗi năm kinh nghiệm làm tăng lương bao nhiêu? Có khác giữa các ngành?
**Người phụ trách:** Đăng

**Phương pháp:** trung vị lương theo `experience_level`; hồi quy tuyến tính `log(lương) ~ experience_months` cho
toàn bộ và cho 8 ngành nhiều tin nhất → % tăng lương mỗi năm = `exp(12·β) − 1`.
"""),
("code", SETUP),
("md", "## 1. Lương theo mức kinh nghiệm"),
("code", """
levels = [l for l in EXPERIENCE_LEVELS if l != "Không rõ"]
by_lvl = sal.groupby("experience_level", observed=True)["salary_avg_num"].agg(["count", "median", "mean"]).reindex(levels).round(1)
display(by_lvl)
fig, ax = plt.subplots(figsize=(8, 4))
sns.boxplot(data=sal, x="experience_level", y="salary_avg_num", order=levels, showfliers=False, ax=ax, color="#e3b778")
ax.set(xlabel="Kinh nghiệm yêu cầu", ylabel="Lương trung bình (triệu VND/tháng)", title="Lương theo kinh nghiệm yêu cầu")
savefig("q2_salary_by_experience.png")
"""),
("md", "## 2. Hồi quy log-lương theo số tháng kinh nghiệm, từng ngành"),
("code", """
from scipy.stats import linregress
rows = []
top_cats = sal["cat"].value_counts().head(8).index
for name, g in [("Toàn bộ", sal)] + [(c, sal[sal.cat == c]) for c in top_cats]:
    r = linregress(g["experience_months"], np.log(g["salary_avg_num"]))
    rows.append({"ngành": name, "n": len(g), "β/tháng": r.slope, "% tăng/năm": (np.exp(12 * r.slope) - 1) * 100,
                 "R²": r.rvalue ** 2, "p": r.pvalue})
growth = pd.DataFrame(rows).set_index("ngành")
# Khoảng tin cậy 95% cho % tăng/năm bằng bootstrap (500 lần)
rng = np.random.default_rng(42)
ci = {}
for name, g in [("Toàn bộ", sal)] + [(c, sal[sal.cat == c]) for c in top_cats]:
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
fig, ax = plt.subplots(figsize=(7, 4))
gg = growth.drop("Toàn bộ").sort_values("% tăng/năm")
ax.barh(gg.index, gg["% tăng/năm"], color="#c98b6b",
        xerr=[gg["% tăng/năm"] - gg["CI95 thấp"], gg["CI95 cao"] - gg["% tăng/năm"]], capsize=3)
ax.axvline(growth.loc["Toàn bộ", "% tăng/năm"], ls="--", c="k", label="Toàn bộ")
ax.set(xlabel="% tăng lương mỗi năm kinh nghiệm", ylabel="", title="Mức tăng lương theo kinh nghiệm, theo ngành")
ax.legend()
savefig("q2_growth_by_category.png")
"""),
("code", """
# Trung vị lương theo năm kinh nghiệm (0–5 năm) cho 4 ngành nhiều tin nhất
tmp = sal[sal.experience_months <= 60].assign(years=lambda d: (d.experience_months // 12).astype(int))
curve = tmp[tmp.cat.isin(top_cats[:4])].groupby(["cat", "years"])["salary_avg_num"].median().unstack(0)
ax = curve.plot(marker="o", figsize=(7, 4))
ax.set(xlabel="Số năm kinh nghiệm yêu cầu", ylabel="Trung vị lương (triệu)", title="Trung vị lương theo năm kinh nghiệm")
savefig("q2_salary_curve.png")
"""),
("md", "## 3. Kết luận"),
("code", """
t = growth.drop("Toàn bộ")
g0 = growth.loc["Toàn bộ"]
print(f"- Tổng thể, mỗi năm kinh nghiệm yêu cầu gắn với lương đăng tuyển cao hơn ≈ {g0['% tăng/năm']:.1f}% "
      f"(CI95: {g0['CI95 thấp']:.1f}–{g0['CI95 cao']:.1f}%).")
print(f"- Trung vị: 'Không yêu cầu' {by_lvl.loc['Không yêu cầu', 'median']:.0f} → '1-2 năm' {by_lvl.loc['1-2 năm', 'median']:.0f} → "
      f"'3-5 năm' {by_lvl.loc['3-5 năm', 'median']:.0f} → 'Trên 5 năm' {by_lvl.loc['Trên 5 năm', 'median']:.0f} triệu "
      f"(nhóm cuối chỉ có {int(by_lvl.loc['Trên 5 năm', 'count'])} tin — cần thận trọng).")
print(f"- Tăng nhanh nhất: {t.index[0]} ({t['% tăng/năm'].iloc[0]:.1f}%/năm, CI95 {t['CI95 thấp'].iloc[0]:.0f}–{t['CI95 cao'].iloc[0]:.0f}); "
      f"chậm nhất: {t.index[-1]} ({t['% tăng/năm'].iloc[-1]:.1f}%/năm, CI95 {t['CI95 thấp'].iloc[-1]:.0f}–{t['CI95 cao'].iloc[-1]:.0f}).")
print(f"- R² tổng thể ≈ {growth.loc['Toàn bộ', 'R²']:.2f}: kinh nghiệm chỉ giải thích một phần biến động lương.")
"""),
("md", LIMIT + "\nKinh nghiệm ở đây là kinh nghiệm **yêu cầu** trong tin, không phải kinh nghiệm thực của ứng viên." + AUTO),
])

# Q3, Q4: xem scripts/build_nb_q3_q4.py

# ---------------- Q5 ----------------
build("notebooks/07_q5_skills.ipynb", [
("md", """
# Q5. Kỹ năng nào được tuyển nhiều nhất theo ngành? Kỹ năng nào gắn với lương cao hơn?
**Người phụ trách:** Hiếu

**Phương pháp:** `technical_skills` là văn bản tự do (~29.000 cách viết) → gom về 32 nhóm kỹ năng bằng regex
(`src/taxonomy.py`). Đếm theo ngành; với mỗi kỹ năng có ≥ 100 tin có lương: so sánh trung vị lương **trong cùng ngành**
(có vs không có kỹ năng) rồi lấy trung bình có trọng số — tránh nhầm "kỹ năng IT lương cao" chỉ vì ngành IT lương cao.
"""),
("code", SETUP),
("code", """
from src.taxonomy import SKILL_GROUPS, tag_items
df["skill_tags"] = df["technical_skills_list"].map(lambda l: tag_items(l, SKILL_GROUPS))
print(f"Tin có ≥1 nhóm kỹ năng nhận diện được: {(df.skill_tags.map(len) > 0).mean():.1%} "
      f"(tin có liệt kê kỹ năng: {(df.n_technical_skills > 0).mean():.1%})")
top_cats = df["cat"].value_counts().head(6).index
ex = df[["cat", "skill_tags"]].explode("skill_tags").dropna()
share = (ex.groupby("cat")["skill_tags"].value_counts() / df["cat"].value_counts()).mul(100).rename("% tin")
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for ax, c in zip(axes.flat, top_cats):
    share.loc[c].sort_values(ascending=False).head(8).sort_values().plot.barh(ax=ax, color="#a3be8c")
    ax.set(title=c, xlabel="% tin trong ngành", ylabel="")
savefig("q5_top_skills_by_category.png")
"""),
("md", "## Kỹ năng gắn với lương cao (so sánh trong cùng ngành)"),
("code", """
s = df[~df.salary_negotiable & ~df.salary_outlier]
rows = []
for skill in SKILL_GROUPS:
    has = s["skill_tags"].map(lambda t: skill in t)
    if has.sum() < 100:
        continue
    diffs, weights = [], []
    for c, g in s.groupby("cat"):
        h = has.loc[g.index]
        if h.sum() >= 10 and (~h).sum() >= 10:
            diffs.append(g.loc[h, "salary_avg_num"].median() - g.loc[~h, "salary_avg_num"].median())
            weights.append(h.sum())
    # bootstrap CI95 cho chênh lệch trong ngành (300 lần, lấy mẫu lại trong từng ngành)
    boots, rng = [], np.random.default_rng(42)
    for _ in range(300):
        bd, bw = [], []
        for c, g in s.groupby("cat"):
            h = has.loc[g.index].to_numpy()
            if h.sum() >= 10 and (~h).sum() >= 10:
                v = g["salary_avg_num"].to_numpy()
                bd.append(np.median(rng.choice(v[h], h.sum())) - np.median(rng.choice(v[~h], (~h).sum())))
                bw.append(h.sum())
        if bd:
            boots.append(np.average(bd, weights=bw))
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
("md", "## Kết luận"),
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
("md", LIMIT + "\nChênh lệch là **tương quan**, không phải nhân quả." + AUTO),
])
print("built 03-07")
