"""Sinh notebook 05 (Q3) và 06 (Q4) — phần của Tiến. Chạy từ thư mục gốc: python scripts/build_nb_q3_q4.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nbtools import SETUP, build  # noqa: E402

LIMIT = """
**Hạn chế chung:** dữ liệu chỉ từ TopCV (2025), là **lương đăng tuyển** (không phải lương thực nhận),
và ~29% tin không công bố lương. Kết luận chỉ mô tả thị trường tin tuyển dụng trên nền tảng này.
"""

# Nhận xét viết tay nằm trong file riêng để không bị ghi đè khi sinh lại notebook
COMMENT_DIR = Path(__file__).parent / "comments"


def comment(name):
    p = COMMENT_DIR / name
    return p.read_text(encoding="utf-8") if p.exists() else "*(chưa viết nhận xét)*"


# ---------------- Q3 ----------------
build("notebooks/05_q3_negotiable_salary.ipynb", [
("md", """
# Q3. Tin để lương "Thoả thuận" tập trung ở đâu?
**Người phụ trách:** Tiến

**Động lực:** tin không công bố lương làm giảm minh bạch cho người tìm việc; biết nhóm nào hay giấu lương giúp
ứng viên chuẩn bị đàm phán. Đây cũng là câu hỏi **nối với Q1**: Q1 chỉ tính trung vị lương trên 70,8% tin *có công bố* lương,
nên nếu việc giấu lương không ngẫu nhiên thì kết quả Q1 có thể lệch (xem mục 5).

**Phương pháp:**
1. Tỉ lệ `salary_negotiable` theo ngành / kinh nghiệm / vùng / loại hợp đồng, **kèm cỡ mẫu từng nhóm và khoảng tin cậy Wilson 95%**.
2. Chi-square độc lập + Cramér's V cho từng biến riêng lẻ.
3. **Hồi quy logistic đa biến** (4 biến cùng lúc) → odds ratio (OR) điều chỉnh, để biết biến nào còn liên hệ khi các biến khác được giữ cố định.
4. Kiểm tra độ nhạy và đối chiếu với Q1.
"""),
("md", """
## §3.4 Tiền xử lý
Dùng toàn bộ tin sạch để giữ cả tin có lương và tin thỏa thuận. Khi hồi quy, giữ các tin có bậc
kinh nghiệm xác định. Mẫu độ nhạy lần lượt giới hạn loại hợp đồng, bậc kinh nghiệm và cỡ mẫu ngành.
"""),
("code", SETUP),
("code", """
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportion_confint

overall = df["salary_negotiable"].mean() * 100
print(f"Tỉ lệ 'Thoả thuận' toàn bộ: {overall:.1f}% ({df.salary_negotiable.sum():,}/{len(df):,} tin)")

def rate_table(col, order=None):
    g = df.groupby(col, observed=True)["salary_negotiable"].agg(k="sum", n="size")
    lo, hi = proportion_confint(g.k, g.n, method="wilson")
    g["tỉ lệ %"], g["CI thấp"], g["CI cao"] = g.k / g.n * 100, lo * 100, hi * 100
    g["n < 100"] = g.n < 100  # nhóm quá nhỏ — không nên diễn giải
    g = g.reindex(order) if order is not None else g.sort_values("tỉ lệ %", ascending=False)
    return g.drop(columns="k")

levels = [l for l in EXPERIENCE_LEVELS if l != "Không rõ"]
r_cat, r_exp = rate_table("cat"), rate_table("experience_level", levels)
r_reg, r_con = rate_table("region", REGIONS), rate_table("contract_group")
display(pd.concat({"ngành": r_cat, "kinh nghiệm": r_exp, "vùng": r_reg, "hợp đồng": r_con}).round(1))
"""),
("md", "## 1. Kiểm định từng biến riêng lẻ (chi-square, Cramér's V)"),
("code", """
tests = []
for col in ["cat", "experience_level", "region", "contract_group"]:
    ct = pd.crosstab(df[col], df["salary_negotiable"])
    ct = ct[ct.sum(axis=1) > 0]
    chi2, p, dof, expected = chi2_contingency(ct)
    cramers_v = np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))
    tests.append({"biến": col, "chi2": chi2, "dof": dof, "p": p, "cramers_v": cramers_v, "min kỳ vọng": expected.min()})
tests = pd.DataFrame(tests).set_index("biến")
tests.round(3)
"""),
("md", "## 2. Tỉ lệ theo nhóm, có khoảng tin cậy"),
("code", """
def barh_ci(ax, r, title):
    r = r.sort_values("tỉ lệ %")
    err = [r["tỉ lệ %"] - r["CI thấp"], r["CI cao"] - r["tỉ lệ %"]]
    ax.barh(r.index, r["tỉ lệ %"], xerr=err, color="#b48ead", ecolor="k", capsize=2)
    ax.axvline(overall, ls="--", c="k")
    for y, n in enumerate(r["n"]):
        ax.text(1, y, f"n={n:,}", va="center", fontsize=8, color="w")
    ax.set(xlabel="% tin để lương 'Thoả thuận' (thanh sai số = CI95 Wilson)", title=title)

fig, ax = plt.subplots(figsize=(8, 6))
barh_ci(ax, r_cat, f"Tỉ lệ tin không công bố lương theo ngành (đường đứt: TB {overall:.0f}%)")
savefig("q3_negotiable_by_category.png")
"""),
("code", """
fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
for ax, (r, t) in zip(axes, [(r_exp, "Kinh nghiệm"), (r_reg, "Vùng"), (r_con, "Loại hợp đồng")]):
    err = [r["tỉ lệ %"] - r["CI thấp"], r["CI cao"] - r["tỉ lệ %"]]
    ax.bar(r.index, r["tỉ lệ %"], yerr=err, color="#b48ead", capsize=3)
    ax.axhline(overall, ls="--", c="k")
    for x, n in enumerate(r["n"]):
        ax.text(x, 2, f"n={n:,}", ha="center", fontsize=8, color="w", rotation=90)
    ax.set(title=t, xlabel="", ylabel="% 'Thoả thuận'")
    ax.tick_params(axis="x", rotation=30)
savefig("q3_negotiable_by_exp_region_contract.png")
"""),
("md", """
## 3. Odds ratio điều chỉnh (hồi quy logistic đa biến)
Các biến này liên quan lẫn nhau (vd. tin CNTT tập trung ở Hà Nội), nên tỉ lệ thô ở mục 2 có thể phản ánh biến khác.
Mô hình: `salary_negotiable ~ kinh nghiệm + vùng + loại hợp đồng + ngành`. Nhóm tham chiếu: *Không yêu cầu kinh nghiệm*,
*Hà Nội*, *Toàn thời gian*, *CNTT*.

**Cách đọc OR:** OR = 1 là không khác biệt so với nhóm tham chiếu; OR = 2 nghĩa là **odds** (xác suất/(1 − xác suất)) giấu lương gấp 2 lần
khi các biến còn lại bằng nhau. OR **không** phải "gấp 2 lần xác suất": với tỉ lệ nền ~29%, OR luôn *lớn hơn* tỉ số xác suất.
Vì vậy bên dưới có thêm **xác suất dự đoán điều chỉnh** (trung bình trên toàn mẫu) để so sánh trực quan hơn.
"""),
("code", """
REF = {"experience_level": "Không yêu cầu", "region": "Hà Nội", "contract_group": "Toàn thời gian", "cat": "CNTT"}
d = df[df.experience_level != "Không rõ"].copy()
print(f"Hồi quy, giữ tin có bậc kinh nghiệm xác định: {len(df):,} → {len(d):,}")
d["y"] = d["salary_negotiable"].astype(int)
for c in REF:
    d[c] = pd.Categorical(d[c].astype(str))

def formula_of(cols):
    return " + ".join(f'C({c}, Treatment("{REF[c]}"))' for c in cols)

def fit(data, cols=tuple(REF)):
    return smf.logit("y ~ " + formula_of(cols), data).fit(disp=0)

def or_table(m):
    ci = np.exp(m.conf_int())
    t = pd.DataFrame({"OR": np.exp(m.params), "CI thấp": ci[0], "CI cao": ci[1], "p": m.pvalues}).drop("Intercept")
    t["biến"] = [n.split("(")[1].split(",")[0] for n in t.index]
    t["nhóm"] = [n.split("[T.")[1].rstrip("]") for n in t.index]
    return t.set_index(["biến", "nhóm"])

m_full = fit(d)
adj = or_table(m_full)
crude = pd.concat([or_table(fit(d, [c])) for c in REF])  # OR thô: mỗi biến một mô hình riêng
cmp_or = adj.join(crude[["OR"]].rename(columns={"OR": "OR thô"}))[["OR thô", "OR", "CI thấp", "CI cao", "p"]]
print(f"n = {int(m_full.nobs):,} tin | pseudo-R² (McFadden) = {m_full.prsquared:.3f}")
display(cmp_or.round(2))
"""),
("code", """
plot = adj.copy()
plot["label"] = [f"{b}: {g}" for b, g in plot.index]
plot = plot.sort_values("OR")
fig, ax = plt.subplots(figsize=(8, 8))
ax.errorbar(plot["OR"], range(len(plot)), xerr=[plot["OR"] - plot["CI thấp"], plot["CI cao"] - plot["OR"]], fmt="o", c="#5e81ac", capsize=3)
ax.axvline(1, c="k", ls="--")
ax.set(yticks=range(len(plot)), yticklabels=plot["label"], xscale="log", xlabel="OR điều chỉnh (thang log, CI95)",
       title="Odds giấu lương so với nhóm tham chiếu (đã điều chỉnh)")
savefig("q3_adjusted_odds_ratio.png")
"""),
("code", """
# Xác suất dự đoán điều chỉnh: gán mọi tin vào từng nhóm của một biến, giữ nguyên các biến còn lại, lấy trung bình
def adjusted_rate(var, groups):
    out = {}
    for g in groups:
        tmp = d.copy()
        tmp[var] = pd.Categorical([g] * len(tmp), categories=d[var].cat.categories)
        out[g] = m_full.predict(tmp).mean() * 100
    return pd.Series(out)

adj_rates = pd.concat({
    "kinh nghiệm": pd.DataFrame({"thô %": r_exp["tỉ lệ %"], "điều chỉnh %": adjusted_rate("experience_level", levels)}),
    "vùng": pd.DataFrame({"thô %": r_reg["tỉ lệ %"], "điều chỉnh %": adjusted_rate("region", REGIONS)}),
})
adj_rates.round(1)
"""),
("md", """
## 4. Kiểm tra độ nhạy
Các nhóm kinh nghiệm/hợp đồng rất nhỏ (xem cột `n` ở mục 2) có thể chi phối kết quả. Ta fit lại mô hình trên tập chỉ gồm
*toàn thời gian*, bỏ nhóm kinh nghiệm *Trên 5 năm* và các ngành có < 500 tin, rồi so OR của kinh nghiệm và vùng.
"""),
("code", """
big_cats = d["cat"].value_counts()[lambda s: s >= 500].index
full_time = d[d.contract_group == "Toàn thời gian"]
experience_sample = full_time[full_time.experience_level != "Trên 5 năm"]
d2 = experience_sample[experience_sample["cat"].isin(big_cats)].copy()
print(f"Chỉ tin toàn thời gian: {len(d):,} → {len(full_time):,}")
print(f"Bỏ nhóm trên 5 năm: {len(full_time):,} → {len(experience_sample):,}")
print(f"Giữ ngành có ít nhất 500 tin trong mẫu hồi quy đầy đủ: {len(experience_sample):,} → {len(d2):,}")
for c in REF:
    d2[c] = d2[c].cat.remove_unused_categories()
m2 = fit(d2, ["experience_level", "region", "cat"])
rút_gọn = or_table(m2).loc[["experience_level", "region"], ["OR", "CI thấp", "CI cao"]].add_suffix(" (rút gọn)")
sens = adj.loc[["experience_level", "region"], ["OR"]].rename(columns={"OR": "OR mô hình đầy đủ"}).join(rút_gọn, how="inner")
print(f"Mô hình rút gọn: n = {int(m2.nobs):,} (đầy đủ: {int(m_full.nobs):,})")
display(sens.round(2))
"""),
("md", """
## 5. Nối với Q1: việc giấu lương có làm lệch kết quả Q1/Q2 không?
Q1 và Q2 chỉ dùng tin có công bố lương. Nếu nhóm "giấu nhiều" khác nhóm "công bố" về cơ cấu kinh nghiệm/vùng thì mẫu Q1 không còn đại diện cho toàn bộ thị trường.
So cơ cấu của **toàn bộ tin** với cơ cấu của **tin có lương**:
"""),
("code", """
def mix(col, order):
    a = df[col].value_counts(normalize=True).reindex(order) * 100
    b = sal[col].value_counts(normalize=True).reindex(order) * 100
    return pd.DataFrame({"toàn bộ %": a, "có lương %": b, "chênh (điểm %)": b - a})

display(pd.concat({"vùng": mix("region", REGIONS), "kinh nghiệm": mix("experience_level", levels)}).round(1))
"""),
("md", "## Tóm tắt số liệu"),
("code", """
best = tests["cramers_v"].idxmax()
e5 = adj.loc[("experience_level", "Trên 5 năm")]
print(f"- {overall:.1f}% tin không công bố lương.")
print("- Cramér's V: " + ", ".join(f"{k} = {v:.3f}" for k, v in tests["cramers_v"].items()) + f" (mạnh nhất: {best}); mọi p < 0.05: {bool((tests.p < 0.05).all())}.")
print(f"- OR điều chỉnh: TP.HCM {adj.loc[('region', 'TP.HCM'), 'OR']:.2f}, Khác {adj.loc[('region', 'Khác'), 'OR']:.2f} (so với Hà Nội); "
      f"Trên 5 năm {e5['OR']:.1f} (CI {e5['CI thấp']:.1f}–{e5['CI cao']:.1f}, n = {int(r_exp.loc['Trên 5 năm', 'n'])}).")
"""),
("md", comment("q3.md")),
("md", LIMIT),
])

# ---------------- Q4 ----------------
build("notebooks/06_q4_benefits.ipynb", [
("md", """
# Q4. Phúc lợi nào phổ biến nhất? Lương cao có đi kèm nhiều phúc lợi hơn?
**Người phụ trách:** Tiến

**Động lực:** Người tìm việc có thể đối chiếu gói phúc lợi trên tin tuyển dụng với các tin ở mức lương tương tự.

**Phương pháp:** phúc lợi là văn bản tự do (~73.000 cách viết) → gom về 16 nhóm chuẩn bằng regex (`src/taxonomy.py`, có test).
1. Tỉ lệ tin có từng nhóm phúc lợi **kèm CI95** và cỡ mẫu.
2. So sánh **từng nhóm phúc lợi** giữa nhóm lương cao nhất (Q4) và thấp nhất (Q1) của tứ phân vị lương: hiệu tỉ lệ, CI95, p đã hiệu chỉnh Holm.
3. Tương quan Spearman giữa **số** nhóm phúc lợi và lương, CI95 bootstrap.
4. **Kiểm tra độ nhạy**: đổi cách đếm phúc lợi, đổi cách chia nhóm lương, kiểm soát ngành/kinh nghiệm/vùng.
"""),
("md", """
## §3.4 Tiền xử lý
Gom các cách viết phúc lợi để mỗi tin được đếm tối đa một lần cho mỗi nhóm. Mức phổ biến được tính trên
toàn bộ tin sạch. Phần so sánh theo lương chỉ giữ tin có lương hợp lệ và ghi số tin ở từng nhóm lương.
Các phép kiểm tra độ nhạy ghi số tin còn lại khi thay đổi điều kiện lọc.
"""),
("code", SETUP),
("code", """
from scipy.stats import norm, spearmanr, rankdata
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint
from src.taxonomy import BENEFIT_GROUPS, tag_items

df["benefit_tags"] = df["benefits_list"].map(lambda l: tag_items(l, BENEFIT_GROUPS))
df["n_benefit_groups"] = df["benefit_tags"].map(len)
print(f"Tin có ít nhất 1 nhóm phúc lợi nhận diện được: {(df.n_benefit_groups > 0).mean():.1%} "
      f"(tin có liệt kê phúc lợi thô: {(df.n_benefits > 0).mean():.1%})")
counts = df["benefit_tags"].explode().value_counts()
lo, hi = proportion_confint(counts, len(df), method="wilson")
share = pd.DataFrame({"n tin": counts, "% tin": counts / len(df) * 100, "CI thấp": lo * 100, "CI cao": hi * 100})
fig, ax = plt.subplots(figsize=(8, 6))
r = share.sort_values("% tin")
ax.barh(r.index, r["% tin"], xerr=[r["% tin"] - r["CI thấp"], r["CI cao"] - r["% tin"]], color="#88c0d0", ecolor="k", capsize=2)
ax.set(xlabel="% tin tuyển dụng có phúc lợi (CI95 Wilson)", title=f"Mức độ phổ biến của các nhóm phúc lợi (n = {len(df):,} tin)")
savefig("q4_benefit_share.png")
share.round(1)
"""),
("md", "## 1. Phúc lợi theo nhóm lương"),
("code", """
s = df[~df.salary_negotiable & ~df.salary_outlier].copy()
s["salary_q"] = pd.qcut(s["salary_avg_num"], 4, labels=["Q1 (thấp)", "Q2", "Q3", "Q4 (cao)"])
print(s.groupby("salary_q", observed=True)["salary_avg_num"].agg(["min", "max", "size"]))
onehot = pd.DataFrame({b: s["benefit_tags"].map(lambda t, b=b: b in t) for b in share.index})
by_q = onehot.groupby(s["salary_q"], observed=True).mean().T * 100
fig, ax = plt.subplots(figsize=(8, 5))
sns.heatmap(by_q.loc[share.index[:10]], annot=True, fmt=".0f", cmap="YlGnBu", ax=ax, cbar_kws={"label": "% tin"})
ax.set(xlabel="Nhóm lương (tứ phân vị)", ylabel="", title="Top 10 phúc lợi theo nhóm lương")
savefig("q4_benefits_by_salary_quartile.png")
"""),
("code", """
# Hiệu tỉ lệ Q4 − Q1 cho cả 16 nhóm: CI95 (Wald) và kiểm định 2 tỉ lệ, hiệu chỉnh Holm cho 16 phép thử
lowq, highq = s["salary_q"] == "Q1 (thấp)", s["salary_q"] == "Q4 (cao)"
n1, n2 = lowq.sum(), highq.sum()
rows = []
for b in share.index:
    p1, p2 = onehot.loc[lowq, b].mean(), onehot.loc[highq, b].mean()
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    pool = (onehot.loc[lowq, b].sum() + onehot.loc[highq, b].sum()) / (n1 + n2)
    z = (p2 - p1) / np.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    rows.append({"phúc lợi": b, "% Q1 (thấp)": p1 * 100, "% Q4 (cao)": p2 * 100, "chênh (điểm %)": (p2 - p1) * 100,
                 "CI thấp": (p2 - p1 - 1.96 * se) * 100, "CI cao": (p2 - p1 + 1.96 * se) * 100, "p": 2 * norm.sf(abs(z))})
diff = pd.DataFrame(rows).set_index("phúc lợi")
diff["p Holm"] = multipletests(diff["p"], method="holm")[1]
diff["CI loại 0"] = (diff["CI thấp"] > 0) | (diff["CI cao"] < 0)
print(f"n nhóm lương thấp = {n1:,}, nhóm lương cao = {n2:,}")
diff = diff.sort_values("chênh (điểm %)")
display(diff.round(3))

fig, ax = plt.subplots(figsize=(8, 6))
ax.errorbar(diff["chênh (điểm %)"], range(len(diff)), xerr=[diff["chênh (điểm %)"] - diff["CI thấp"], diff["CI cao"] - diff["chênh (điểm %)"]],
            fmt="o", c="#5e81ac", capsize=3)
ax.axvline(0, c="k", ls="--")
ax.set(yticks=range(len(diff)), yticklabels=diff.index, xlabel="Chênh lệch tỉ lệ (nhóm lương cao − thấp), điểm %, CI95",
       title="Phúc lợi nào gặp nhiều hơn ở tin lương cao?")
savefig("q4_diff_high_vs_low.png")
"""),
("md", "## 2. Số nhóm phúc lợi và lương"),
("code", """
rho, p = spearmanr(s["n_benefit_groups"], s["salary_avg_num"])
rng = np.random.default_rng(42)
x, y = s["n_benefit_groups"].to_numpy(), s["salary_avg_num"].to_numpy()
boot = []
for _ in range(1000):
    i = rng.integers(0, len(s), len(s))
    boot.append(np.corrcoef(rankdata(x[i]), rankdata(y[i]))[0, 1])
rho_ci = np.percentile(boot, [2.5, 97.5])
print(f"Spearman(số nhóm phúc lợi, lương) = {rho:.3f}, CI95 bootstrap [{rho_ci[0]:.3f}, {rho_ci[1]:.3f}], p = {p:.1e}, n = {len(s):,}")
cmp = df.groupby("salary_negotiable")["n_benefit_groups"].agg(["mean", "size"]).rename({True: "Thoả thuận", False: "Công bố lương"})
display(cmp.round(2))
fig, ax = plt.subplots(figsize=(7, 4))
sns.boxplot(data=s, x="salary_q", y="n_benefit_groups", ax=ax, color="#88c0d0", showfliers=False)
ax.set(xlabel="Nhóm lương", ylabel="Số nhóm phúc lợi", title="Số nhóm phúc lợi theo nhóm lương")
savefig("q4_n_benefits_by_salary.png")
"""),
("md", """
## 3. Kiểm tra độ nhạy
Tương quan ρ ≈ 0,14 có thể do (a) cách đếm phúc lợi, (b) cách chia nhóm lương, hoặc (c) yếu tố thứ ba (ngành/kinh nghiệm/vùng quyết định cả lương lẫn phúc lợi).
Thử từng khả năng:
"""),
("code", """
sens = {"Cơ sở: số nhóm phúc lợi (regex), toàn mẫu": rho}
sens["Đếm phúc lợi thô (n_benefits) thay vì nhóm chuẩn"] = spearmanr(s["n_benefits"], s["salary_avg_num"])[0]
sub = s[s.n_benefit_groups > 0]
print(f"Giữ tin nhận diện được ít nhất 1 nhóm phúc lợi: {len(s):,} → {len(sub):,}")
sens["Bỏ tin không nhận diện được nhóm phúc lợi nào"] = spearmanr(sub["n_benefit_groups"], sub["salary_avg_num"])[0]
sub3 = s[s.n_benefit_groups >= 3]
print(f"Giữ tin có ít nhất 3 nhóm phúc lợi: {len(s):,} → {len(sub3):,}")
sens["Chỉ tin có ≥ 3 nhóm phúc lợi"] = spearmanr(sub3["n_benefit_groups"], sub3["salary_avg_num"])[0]
# trong từng ngành (≥ 100 tin có lương), rồi lấy trung bình có trọng số
within = pd.Series({c: spearmanr(g["n_benefit_groups"], g["salary_avg_num"])[0] for c, g in s.groupby("cat") if len(g) >= 100})
w = s.groupby("cat").size().reindex(within.index)
print(f"Giữ ngành có ít nhất 100 tin: {len(s):,} → {int(w.sum()):,}")
sens[f"Trong từng ngành (TB có trọng số; khoảng {within.min():.2f}…{within.max():.2f})"] = np.average(within, weights=w)
display(pd.Series(sens, name="Spearman ρ").round(3).to_frame())

# Chia 3 nhóm lương thay vì 4: các phúc lợi chênh nhiều nhất ở cách chia 4 nhóm còn chênh không?
t = pd.qcut(s["salary_avg_num"], 3, labels=["thấp", "giữa", "cao"])
display(t.value_counts(sort=False).rename("Số tin theo nhóm lương"))
d3 = onehot.groupby(t, observed=True).mean().T * 100
d3["chênh cao − thấp (3 nhóm)"] = d3["cao"] - d3["thấp"]
top_q4 = diff["chênh (điểm %)"].abs().sort_values(ascending=False).index[:3]
display(diff.loc[top_q4, ["chênh (điểm %)"]].rename(columns={"chênh (điểm %)": "chênh Q4−Q1 (4 nhóm)"}).join(d3[["chênh cao − thấp (3 nhóm)"]]).round(1))
"""),
("code", """
# Kiểm soát ngành + kinh nghiệm + vùng: mỗi nhóm phúc lợi tăng thêm 1 → lương đăng tuyển thay đổi bao nhiêu %?
s2 = s[s.experience_level != "Không rõ"].copy()
print(f"Hồi quy, giữ tin có bậc kinh nghiệm xác định: {len(s):,} → {len(s2):,}")
s2["experience_level"] = s2["experience_level"].astype(str)  # bỏ mức "Không rõ" rỗng (gây ma trận suy biến)
s2["log_sal"] = np.log(s2["salary_avg_num"])
m_raw = smf.ols("log_sal ~ n_benefit_groups", s2).fit(cov_type="HC3")
m_adj = smf.ols("log_sal ~ n_benefit_groups + C(cat) + C(experience_level) + C(region)", s2).fit(cov_type="HC3")
res = []
for name, m in [("Chưa điều chỉnh", m_raw), ("Điều chỉnh ngành + kinh nghiệm + vùng", m_adj)]:
    b, (lo_, hi_) = m.params["n_benefit_groups"], m.conf_int().loc["n_benefit_groups"]
    res.append({"mô hình": name, "% lương / 1 nhóm phúc lợi": (np.exp(b) - 1) * 100,
                "CI thấp": (np.exp(lo_) - 1) * 100, "CI cao": (np.exp(hi_) - 1) * 100, "R²": m.rsquared})
display(pd.DataFrame(res).set_index("mô hình").round(2))
"""),
("md", "## Tóm tắt số liệu"),
("code", """
top3 = share.index[:3]
print("- Phổ biến nhất: " + "; ".join(f"{b} ({share.loc[b, '% tin']:.0f}%, CI {share.loc[b, 'CI thấp']:.0f}–{share.loc[b, 'CI cao']:.0f})" for b in top3) + ".")
print(f"- Spearman ρ = {rho:.2f} (CI95 {rho_ci[0]:.2f}…{rho_ci[1]:.2f}).")
print(f"- Chênh lệch dương lớn nhất (cao − thấp): '{diff.index[-1]}' {diff['chênh (điểm %)'].iloc[-1]:+.1f} điểm % "
      f"(CI {diff['CI thấp'].iloc[-1]:+.1f}…{diff['CI cao'].iloc[-1]:+.1f}); âm lớn nhất: '{diff.index[0]}' {diff['chênh (điểm %)'].iloc[0]:+.1f} điểm %.")
print(f"- {int(diff['CI loại 0'].sum())}/{len(diff)} nhóm phúc lợi có CI95 của chênh lệch loại trừ 0; {int((diff['p Holm'] < 0.05).sum())}/{len(diff)} còn p Holm < 0.05.")
"""),
("md", comment("q4.md")),
("md", LIMIT + "\nPhúc lợi chỉ được đếm khi khớp regex — có thể bỏ sót cách viết hiếm."),
])
