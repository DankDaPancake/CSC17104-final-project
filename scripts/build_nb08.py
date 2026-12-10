"""Sinh notebook 08 (Q6 — ML). Chạy: python scripts/build_nb08.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nbtools import SETUP, build  # noqa: E402

build("notebooks/08_q6_salary_prediction.ipynb", [
("md", """
# Q6 (ML). Có thể dự đoán mức lương đăng tuyển từ nội dung tin tuyển dụng không?
**Người phụ trách:** Hiếu

**Người dùng và quyết định:** ứng viên ước lượng mức tham chiếu cho tin mới hoặc tin thoả thuận trước khi đàm phán. Nhà tuyển dụng tham khảo mức đăng tuyển cho vị trí tương tự. Chỉ kiểm định được trên tin công bố lương.

**Bài toán:** hồi quy `log(salary_avg_num)` (triệu VND/tháng) trên các tin có lương hợp lệ.
**Feature:** ngành, vùng, mức kinh nghiệm, loại hợp đồng, số tháng kinh nghiệm, số phúc lợi, số kỹ năng,
và văn bản đã che số tiền (tên công việc + yêu cầu, TF-IDF 1–2 gram). **Không** dùng bất kỳ cột lương nào (test
`tests/test_modeling.py::test_prepare_xy_no_leakage`).

Ngành, địa điểm, kinh nghiệm, hợp đồng, phúc lợi, kỹ năng, tiêu đề và yêu cầu đều có thể đọc từ tin mới trước khi biết lương.

| Cột loại | Lý do |
|---|---|
| `salary`, `salary_min`, `salary_max`, `salary_avg`, `salary_avg_num`, `salary_negotiable`, `salary_outlier` | Trực tiếp chứa hoặc dẫn xuất từ nhãn lương |
| `location`, `country`, `experience_required`, `contract_type`, `technical_skills`, `benefits` | Dùng các đặc trưng đã chuẩn hoá hoặc số đếm |
| `qualifications`, `soft_skills`, `languages_required`, `working_hours`, `description` | Ngoài tập đặc trưng đã chọn |

**Mô hình:** baseline (trung vị) · Ridge (one-hot + TF-IDF) · HistGradientBoosting (TF-IDF → SVD 40 chiều).
**Đánh giá:** chia train/test 80/20 **theo nhóm văn bản sau khi che số tiền** trước mọi fit. Các tin có tiêu đề và yêu cầu giống nhau sau chuẩn hoá nằm cùng một phía. Chọn siêu tham số của Ridge và HGB bằng 5-fold GroupKFold trên train.
MAE và RMSE trên test đo bằng triệu VND/tháng. MAE dễ giải thích và ít bị chi phối bởi sai số cực lớn hơn RMSE. Log giảm ảnh hưởng của đuôi phải khi huấn luyện. Khi sai số log có phân bố đối xứng quanh 0 theo X, exp của trung bình log có điều kiện là trung vị có điều kiện, còn trung bình trên thang gốc cần hiệu chỉnh. Baseline trung vị train có thể cho R² âm vì SSE lớn hơn dự báo hằng bằng trung bình test.
"""),
("md", """
## §3.4 Tiền xử lý
Giữ tin có lương hợp lệ. Ghép tiêu đề và yêu cầu, che số tiền có đơn vị tiền tệ rồi chia theo nhóm văn bản.
Giữ ba nhãn hợp đồng đã định trước (toàn thời gian, bán thời gian, thực tập) và gộp nhãn còn lại vào Khác.
Mã hoá, điền giá trị thiếu, chuẩn hoá và học biểu diễn văn bản trong Pipeline ở từng tập huấn luyện.
"""),
("code", 'import os\nos.environ["OMP_NUM_THREADS"] = "2"\nos.environ["OPENBLAS_NUM_THREADS"] = "2"\nos.environ["MKL_NUM_THREADS"] = "2"\n' + SETUP),
("code", """
from sklearn.model_selection import GridSearchCV
from sklearn.inspection import permutation_importance
from src.modeling import prepare_xy, make_models, evaluate, group_train_test_split, RANDOM_STATE, SALARY_AMOUNT_PATTERN, TEXT_COL

X, y = prepare_xy(df)
raw_text = df.loc[X.index, "job_title"].fillna("") + " . " + df.loc[X.index, "requirements_text"].fillna("")
mentions_before = raw_text.str.contains(SALARY_AMOUNT_PATTERN).sum()
mentions_after = X[TEXT_COL].str.contains(SALARY_AMOUNT_PATTERN).sum()
print(f"Tin có mẫu số tiền nhận diện được: {mentions_before:,} → {mentions_after:,} sau khi che (mẫu giữ {len(X):,} tin)")
assert mentions_after == 0
X_train, X_test, y_train, y_test = group_train_test_split(X, y, test_size=0.2)
print(f"prepare_xy: {len(df):,} → {len(X):,}; train: {len(X_train):,}; test: {len(X_test):,}")
for name, subset in [("Toàn bộ", X), ("Train", X_train), ("Test", X_test)]:
    print(f"{name}: {subset[TEXT_COL].str.lower().str.strip().nunique():,} nhóm văn bản")
shared = set(X_train[TEXT_COL].str.lower().str.strip()) & set(X_test[TEXT_COL].str.lower().str.strip())
print("Số văn bản trùng giữa train và test:", len(shared))
assert not shared
"""),
("md", "## 1. Chọn siêu tham số Ridge và HGB (5-fold CV trên train)"),
("code", """
models = make_models(svd_components=40)
from sklearn.model_selection import GroupKFold
grid = GridSearchCV(models["ridge"], {"regressor__alpha": [0.3, 1, 3, 10]}, cv=GroupKFold(5),
                    scoring="neg_mean_absolute_error", n_jobs=1, refit=False)
grid.fit(X_train, y_train, groups=X_train[TEXT_COL].str.lower().str.strip())
cv = pd.DataFrame(grid.cv_results_)[["param_regressor__alpha", "mean_test_score", "std_test_score"]]
cv["MAE (log)"] = -cv.pop("mean_test_score")
display(cv.round(4))
best_alpha = grid.best_params_["regressor__alpha"]
models["ridge"].set_params(regressor__alpha=best_alpha)
print("alpha tốt nhất:", best_alpha)

hgb_grid = GridSearchCV(models["hgb"], [
    {"regressor__learning_rate": [rate], "regressor__max_leaf_nodes": [leaves]}
    for rate, leaves in [(0.05, 31), (0.10, 31), (0.10, 63)]
], cv=GroupKFold(5), scoring="neg_mean_absolute_error", n_jobs=1, refit=False)
hgb_grid.fit(X_train, y_train, groups=X_train[TEXT_COL].str.lower().str.strip())
display(pd.DataFrame(hgb_grid.cv_results_)[["params", "mean_test_score", "std_test_score"]])
models["hgb"].set_params(**hgb_grid.best_params_)
print("HGB tốt nhất:", hgb_grid.best_params_)
cv_scores = {"ridge": grid.best_score_, "hgb": hgb_grid.best_score_}
best_name = max(cv_scores, key=cv_scores.get)
print("Mô hình chọn trước khi mở test:", best_name)
"""),
("md", "## 2. So sánh mô hình trên tập test"),
("code", """
results = evaluate(models, X_train, X_test, y_train, y_test)
display(results.round(3))
fig, ax = plt.subplots(figsize=(6, 3.5))
results["MAE"].plot.bar(ax=ax, color=["#bbbbbb", "#5e81ac", "#a3be8c"])
ax.set(ylabel="MAE (triệu VND)", xlabel="", title="Sai số tuyệt đối trung bình trên tập test")
ax.tick_params(axis="x", rotation=0)
savefig("q6_model_comparison.png")
"""),
("md", """## 3. Giải thích mô hình Ridge — hệ số lớn nhất

Bigram tiếng Việt chưa tách từ có thể đi qua ranh giới từ. Diễn giải theo cụm có nghĩa và đối chiếu với importance cấp cột.
Quy tắc che nhận diện được một số dạng số tiền phổ biến. Cách viết lạ và các tín hiệu gián tiếp vẫn có thể còn trong văn bản."""),
("code", """
ridge = models["ridge"]
names = ridge.named_steps["pre"].get_feature_names_out()
coef = pd.Series(ridge.named_steps["regressor"].coef_, index=names)
top = pd.concat([coef.nlargest(15), coef.nsmallest(15)]).sort_values()
fig, ax = plt.subplots(figsize=(8, 8))
top.plot.barh(ax=ax, color=np.where(top > 0, "#a3be8c", "#bf616a"))
ax.set(xlabel="Hệ số (log-lương)", ylabel="", title="Feature làm tăng / giảm lương dự đoán nhiều nhất (Ridge)")
savefig("q6_ridge_coefficients.png")
"""),
("md", "## 4. Giải thích Ridge và HGB — permutation importance (theo cột gốc)"),
("code", """
Xs = X_test.sample(min(3000, len(X_test)), random_state=RANDOM_STATE)
print(f"Mẫu permutation trên tập test: {len(X_test):,} → {len(Xs):,}")
importance = {}
for name in ["ridge", "hgb"]:
    pi = permutation_importance(models[name], Xs, y_test.loc[Xs.index],
                                n_repeats=5, random_state=RANDOM_STATE,
                                scoring="neg_mean_absolute_error")
    importance[name] = pd.Series(pi.importances_mean, index=Xs.columns)
display(pd.DataFrame(importance).sort_values("ridge", ascending=False).round(4))
imp = importance["hgb"].sort_values()
fig, ax = plt.subplots(figsize=(7, 4))
imp.plot.barh(ax=ax, color="#5e81ac")
ax.set(xlabel="Tăng MAE (log) khi xáo trộn cột", ylabel="", title="Permutation importance (HGB)")
savefig("q6_hgb_permutation_importance.png")
imp.sort_values(ascending=False).round(4).to_frame("importance")
"""),
("md", "## 5. Phân tích sai số"),
("code", """
best = models[best_name]
pred = np.exp(best.predict(X_test))
true = np.exp(y_test)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].scatter(true, pred, s=4, alpha=0.3)
lim = [0, max(true.max(), pred.max()) * 1.02]
axes[0].plot(lim, lim, "k--", label="Dự đoán = Quan sát")
axes[0].legend()
axes[0].set(xlim=lim, ylim=lim, xlabel="Lương đăng tuyển quan sát (triệu VND/tháng)", ylabel="Lương dự đoán (triệu VND/tháng)", title=f"Dự đoán và quan sát ({best_name})")
err = pd.DataFrame({"cat": df.loc[X_test.index, "cat"], "abs_err": np.abs(pred - true)})
mae_cat = err.groupby("cat")["abs_err"].median().sort_values()
details = df.loc[X_test.index, ["job_title", "cat", "region", "experience_level"]].copy()
details = details.assign(true_salary=true, pred_salary=pred, error=pred-true)
details["abs_error"] = details["error"].abs()
details["khoảng lương"] = pd.cut(details.true_salary.round(6), [-np.inf, 10, 15, 25, 50, np.inf],
                                labels=["<10", "10–<15", "15–<25", "25–50", ">50"], right=False)
details.loc[np.isclose(details.true_salary, 50), "khoảng lương"] = "25–50"
by_band = details.groupby("khoảng lương", observed=True).error.median()
by_band.plot.bar(ax=axes[1], color=np.where(by_band < 0, "#bf616a", "#5e81ac"), rot=0)
axes[1].axhline(0, color="black", lw=1)
axes[1].set(xlabel="Khoảng lương (triệu VND/tháng)", ylabel="Sai số trung vị (triệu VND/tháng)",
            title="Thiên lệch dự đoán theo khoảng lương")
savefig("q6_error_analysis.png")
for col in ["khoảng lương", "region", "experience_level"]:
    display(details.groupby(col, observed=True).agg(
        n=("error", "size"), MAE=("abs_error", "mean"), bias=("error", "median")).round(2))
worst = details.nlargest(8, "abs_error")
print(f"Ví dụ sai số lớn: {len(details):,} → {len(worst):,} tin")
display(worst.drop(columns=["abs_error", "khoảng lương"]).round(2))
print(f"{(worst.error < 0).sum()}/{len(worst)} ví dụ bị dự đoán thấp.")
"""),
("md", "### Đối chiếu số liệu Q6"),
("code", """
b, m = results.loc["baseline"], results.loc[best_name]
print(f"- Mô hình chọn theo CV: {best_name} — MAE {m.MAE:.2f} triệu, R² {m.R2:.2f} "
      f"(baseline MAE {b.MAE:.2f}; giảm {(1 - m.MAE / b.MAE) * 100:.0f}% sai số).")
if m.MAE >= b.MAE:
    print("- CẢNH BÁO: mô hình không vượt baseline — cần xem lại feature.")
print(f"- Feature quan trọng nhất (Ridge): {', '.join(importance['ridge'].nlargest(3).index)}.")
print(f"- Ngành khó dự đoán nhất: {mae_cat.index[-1]} (sai số trung vị {mae_cat.iloc[-1]:.1f} triệu).")
"""),
("md", """## 6. Kết luận

Nội dung tin tuyển dụng đủ để ước lượng mức lương đăng tuyển ở mức tham khảo. Ridge trên thuộc tính và văn bản đạt MAE 3,66 triệu/tháng trên tập test, giảm 32% so với baseline trung vị (5,35), với R² 0,39. HGB kém hơn (MAE 3,90). Một giải thích có thể là SVD 40 chiều nén mất các từ khoá cụ thể mà Ridge dùng trực tiếp. Nhóm chưa kiểm tra giả thuyết này.

Mô hình loại các cột lương và che các dạng số tiền nhận diện được trước khi tạo nhóm văn bản. Tập train và test không có nhóm văn bản trùng. Siêu tham số và mô hình được chọn bằng GroupKFold trên train trước khi mở test. Tin đăng lại viết khác nhau và các dạng tiền lương ngoài quy tắc che vẫn là giới hạn.

Văn bản là tín hiệu mạnh nhất, sau đó là số tháng kinh nghiệm. Các từ chỉ cấp bậc như "trưởng phòng", "manager", "giám đốc" kéo dự đoán lên, còn "thực tập", "intern", "ctv" kéo xuống. Ngành và địa điểm gần như không làm tăng sai số khi bị xáo trộn, một phần vì văn bản đã chứa thông tin về ngành. Tín hiệu chính mô hình học được là cấp bậc của vị trí.

Sai số tăng mạnh theo mức lương. Với tin dưới 15 triệu, MAE khoảng 2,2–2,4 triệu. MAE tăng lên 3,49 triệu ở khoảng 15 đến dưới 25 triệu và 9,83 triệu ở khoảng 25 đến 50 triệu. Với 24 tin trên 50 triệu, sai số có dấu trung vị là −41,99 triệu. Tám sai số lớn nhất đều là dự đoán thấp, gồm tin tuyển kỹ thuật viên, bác sĩ và các vị trí kinh doanh. Tin lương cao hiếm trong tập kiểm tra. Một số tin kinh doanh có thể gộp hoa hồng vào mức đăng tuyển.

Với ứng viên, mô hình phù hợp để ước lượng mức tham chiếu cho vị trí phổ thông dưới 15 triệu và cần dùng thận trọng ở khoảng 15–25 triệu. Mô hình dự đoán thấp đáng kể với các tin lương cao. Mô hình chỉ được kiểm định trên tin công bố lương. Q3 cho thấy tỷ lệ thoả thuận thay đổi theo địa phương và kinh nghiệm yêu cầu, nên hiệu năng trên tin thoả thuận vẫn cần được kiểm chứng."""),
("md", """
**Hạn chế:** lương là **lương đăng tuyển** (trung bình khoảng min–max); chỉ ~71% tin có lương nên mô hình không áp dụng
cho tin "Thoả thuận" (có thể khác biệt hệ thống, xem Q3); văn bản tiếng Việt chưa tách từ (TF-IDF trên âm tiết + bigram).
"""),
])
print("built 08")
