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
và văn bản (tên công việc + yêu cầu, TF-IDF 1–2 gram). **Không** dùng bất kỳ cột lương nào (test
`tests/test_modeling.py::test_prepare_xy_no_leakage`).

Ngành, địa điểm, kinh nghiệm, hợp đồng, phúc lợi, kỹ năng, tiêu đề và yêu cầu đều có thể đọc từ tin mới trước khi biết lương.

| Cột loại | Lý do |
|---|---|
| `salary`, `salary_min`, `salary_max`, `salary_avg`, `salary_avg_num`, `salary_negotiable`, `salary_outlier` | Trực tiếp chứa hoặc dẫn xuất từ nhãn lương |
| `location`, `country`, `experience_required`, `contract_type`, `technical_skills`, `benefits` | Dùng các đặc trưng đã chuẩn hoá hoặc số đếm |
| `qualifications`, `soft_skills`, `languages_required`, `working_hours`, `description` | Ngoài tập đặc trưng đã chọn |

**Mô hình:** baseline (trung vị) · Ridge (one-hot + TF-IDF) · HistGradientBoosting (TF-IDF → SVD 40 chiều).
**Đánh giá:** chia train/test 80/20 **theo nhóm văn bản** (tin đăng lại có văn bản giống hệt nằm cùng một phía) trước mọi fit; chọn siêu tham số của Ridge và HGB bằng 5-fold GroupKFold trên train;
MAE và RMSE trên test đo bằng triệu VND/tháng. MAE dễ giải thích và ít bị chi phối bởi sai số cực lớn hơn RMSE. Log giảm ảnh hưởng của đuôi phải khi huấn luyện. Khi sai số log có phân bố đối xứng quanh 0 theo X, exp của trung bình log có điều kiện là trung vị có điều kiện, còn trung bình trên thang gốc cần hiệu chỉnh. Baseline trung vị train có thể cho R² âm vì SSE lớn hơn dự báo hằng bằng trung bình test.
"""),
("md", "## §3.4 Tiền xử lý\nGiữ tin có lương hợp lệ, ghép tiêu đề và yêu cầu, chia theo nhóm văn bản. Median imputer, scaler và bộ biểu diễn văn bản chỉ học trong từng tập train."),
("code", 'import os\nos.environ["OMP_NUM_THREADS"] = "2"\nos.environ["OPENBLAS_NUM_THREADS"] = "2"\nos.environ["MKL_NUM_THREADS"] = "2"\n' + SETUP),
("code", """
from sklearn.model_selection import GridSearchCV
from sklearn.inspection import permutation_importance
from src.modeling import prepare_xy, make_models, evaluate, group_train_test_split, RANDOM_STATE, TEXT_COL

X, y = prepare_xy(df)
X_train, X_test, y_train, y_test = group_train_test_split(X, y, test_size=0.2)
print(f"prepare_xy: {len(df):,} → {len(X):,}; train: {len(X_train):,}; test: {len(X_test):,}")
for name, subset in [("Toàn bộ", X), ("Train", X_train), ("Test", X_test)]:
    print(f"{name}: {subset[TEXT_COL].str.lower().str.strip().nunique():,} nhóm văn bản")
shared = set(X_train[TEXT_COL].str.lower().str.strip()) & set(X_test[TEXT_COL].str.lower().str.strip())
print("Số văn bản trùng giữa train và test:", len(shared))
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

Bigram tiếng Việt chưa tách từ như `txt__cuối đang` và `txt__sản độ` có thể đi qua ranh giới từ. Diễn giải theo cụm có nghĩa và đối chiếu với importance cấp cột.

*Lưu ý:* một số tin ghi mức lương ngay trong tên/yêu cầu (vd. "Thu nhập upto 20 triệu"). Đó là nội dung thật của tin (ứng viên cũng đọc được), không phải rò rỉ từ cột lương — nhưng giải thích vì sao token như "thu nhập" có hệ số lớn."""),
("code", r"""
mention = X[TEXT_COL].str.contains(r"(?<!\w)\d+(?:[.,]\d+)*\s*(?:triệu\b|tr\b|vnd\b|vnđ\b|đồng\b|₫)", case=False, regex=True)
print(f"Tin có nhắc số tiền trong văn bản: {mention.sum():,} ({mention.mean():.1%})")
mask = ~mention.loc[X_test.index]
ridge_pred = np.exp(models["ridge"].predict(X_test))
print(f"Test không nhắc số tiền: {len(X_test):,} → {mask.sum():,}; "
      f"Ridge MAE: {np.abs(ridge_pred[mask] - np.exp(y_test[mask])).mean():.3f} triệu")
"""),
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
axes[0].plot(lim, lim, "k--", label="Dự đoán = Thực tế")
axes[0].legend()
axes[0].set(xlim=lim, ylim=lim, xlabel="Lương thực tế (triệu VND/tháng)", ylabel="Lương dự đoán (triệu VND/tháng)", title=f"Dự đoán vs thực tế ({best_name})")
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
print(f"{(worst.error < 0).sum()}/{len(worst)} ví dụ bị dự đoán thấp. "
      "Tin lương rất cao ít gặp, trong khi mục tiêu log giảm ảnh hưởng của chúng trong huấn luyện. "
      "Các ví dụ gồm tin sales/BĐS (có thể gộp hoa hồng), quản lý chỉ yêu cầu 1–2 năm và bác sĩ chuyên khoa (tín hiệu chuyên môn hiếm).")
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

Nội dung tin tuyển dụng đủ để ước lượng mức lương đăng tuyển ở mức tham khảo. Ridge trên thuộc tính và văn bản đạt MAE 3,99 triệu/tháng trên tập test, giảm 31% so với baseline trung vị (5,76), với R² 0,33. HGB kém hơn (MAE 4,23). Một giải thích có thể là SVD 40 chiều nén mất các từ khoá cụ thể mà Ridge dùng trực tiếp; nhóm chưa kiểm tra giả thuyết này.

Kết quả này không đến từ rò rỉ. Mô hình không dùng cột lương nào. Tin đăng lại có văn bản giống hệt nằm cùng một phía, nên không có văn bản nào trùng giữa train và test. Siêu tham số và mô hình được chọn bằng GroupKFold trên train trước khi mở test. Khi bỏ 25 tin test có ghi số tiền trong văn bản, MAE gần như không đổi (3,94).

Văn bản là tín hiệu mạnh nhất, sau đó là số tháng kinh nghiệm. Các từ chỉ cấp bậc như "trưởng phòng", "manager", "giám đốc" kéo dự đoán lên, còn "thực tập", "intern", "ctv" kéo xuống. Ngành và địa điểm gần như không làm tăng sai số khi bị xáo trộn, một phần vì văn bản đã chứa thông tin về ngành. Tín hiệu chính mô hình học được là cấp bậc của vị trí.

Sai số tăng mạnh theo mức lương. Với tin dưới 15 triệu, MAE khoảng 2,2–2,5 triệu; từ 15 đến dưới 25 triệu là 3,4; từ 25 đến 50 triệu là 10. Với 59 tin trên 50 triệu, sai số có dấu trung vị là −41 triệu. Tám sai số lớn nhất đều là dự đoán thấp, phần lớn là tin kinh doanh/BĐS và quản lý. Tin lương cao hiếm, và mục tiêu log kéo dự đoán về giữa. Lương sales có thể gộp hoa hồng, nên văn bản tin không đủ để nhận ra.

Với ứng viên, mô hình phù hợp để ước lượng mức tham chiếu cho vị trí phổ thông dưới 15 triệu, dùng thận trọng ở khoảng 15–25 triệu, chưa nên dùng cho vị trí quản lý hoặc lương cao. Mô hình chỉ được kiểm định trên tin công bố lương. Áp cho tin "Thoả thuận" có thể lệch, vì Q3 cho thấy nhóm tin này khác biệt có hệ thống: tỷ lệ thoả thuận cao hơn ở TP.HCM và ở các tin yêu cầu nhiều kinh nghiệm, chính là vùng lương mà mô hình đã dự đoán thấp."""),
("md", """
**Hạn chế:** lương là **lương đăng tuyển** (trung bình khoảng min–max); chỉ ~71% tin có lương nên mô hình không áp dụng
cho tin "Thoả thuận" (có thể khác biệt hệ thống, xem Q3); văn bản tiếng Việt chưa tách từ (TF-IDF trên âm tiết + bigram).
"""),
])
print("built 08")
