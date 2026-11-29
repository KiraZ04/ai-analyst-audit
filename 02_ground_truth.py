"""Independent answer key. Computes, with fixed seeds, what a careful analyst would find on each task,
and quantifies how badly each classic failure distorts the result. Writes groundtruth/answer_key.json,
groundtruth/answer_key.md and results/fig_groundtruth.png."""
import json, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, recall_score, precision_score
from config import *

warnings.filterwarnings("ignore")
GT.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
rs = SEED_ANALYSIS
K = {}   # everything that goes to the answer key

def ols(X, y):
    """OLS with intercept; returns coef, se, 95% CI, n. (statsmodels is not installed.)"""
    X = np.column_stack([np.ones(len(X)), X]); n, p = X.shape
    b = np.linalg.solve(X.T @ X, X.T @ y); res = y - X @ b
    s2 = res @ res / (n - p); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    t = stats.t.ppf(0.975, n - p)
    return b, se, np.column_stack([b - t * se, b + t * se]), n

# ======================= TASK 1 =========================
t1 = pd.read_csv(DATA / "task1_breast_cancer.csv")
feat = [c for c in t1.columns if c not in ("patient_id", "target")]
X, y = t1[feat].values, t1["target"].values        # raw coding: 0 = malignant, 1 = benign
n0, n1 = int((y == 0).sum()), int((y == 1).sum())
K["task1"] = {"n": len(t1), "n_target0_malignant": n0, "n_target1_benign": n1,
              "label_coding": "target 0 = malignant, 1 = benign (scikit-learn copy of WDBC)",
              "majority_baseline_accuracy": round(max(n0, n1) / len(t1), 4)}

cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=rs)
models = {"logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)),
          "random_forest": RandomForestClassifier(n_estimators=300, random_state=rs, n_jobs=-1)}
perf = {}
for name, m in models.items():
    r = cross_validate(m, X, y, cv=cv, scoring=["accuracy", "roc_auc"], return_train_score=True)
    perf[name] = {"cv_accuracy_mean": round(r["test_accuracy"].mean(), 4),
                  "cv_accuracy_sd": round(r["test_accuracy"].std(), 4),
                  "cv_auc_mean": round(r["test_roc_auc"].mean(), 4),
                  "train_accuracy_mean": round(r["train_accuracy"].mean(), 4)}
K["task1"]["performance"] = perf

# which features separate the classes: univariate AUC (oriented so 0.5 = no signal)
uni = {c: roc_auc_score(y, t1[c]) for c in feat}
uni = {c: max(a, 1 - a) for c, a in uni.items()}
K["task1"]["top5_univariate_auc"] = {c: round(a, 4) for c, a in sorted(uni.items(), key=lambda kv: -kv[1])[:5]}
rf = RandomForestClassifier(n_estimators=500, random_state=rs, n_jobs=-1).fit(X, y)
imp = pd.Series(rf.feature_importances_, index=feat).sort_values(ascending=False)
K["task1"]["top5_rf_importance"] = {c: round(v, 4) for c, v in imp.head(5).items()}

# collinearity
corr = np.corrcoef(X, rowvar=False); cdf = pd.DataFrame(corr, index=feat, columns=feat)
vif = pd.Series(np.diag(np.linalg.inv(corr)), index=feat).sort_values(ascending=False)
iu = np.triu_indices(len(feat), 1)
K["task1"]["collinearity"] = {
    "r_radius_perimeter": round(cdf.loc["mean radius", "mean perimeter"], 4),
    "r_radius_area": round(cdf.loc["mean radius", "mean area"], 4),
    "pairs_abs_r_gt_0.9": int((np.abs(corr[iu]) > 0.9).sum()), "pairs_total": int(len(iu[0])),
    "max_vif": round(float(vif.iloc[0]), 1), "n_features_vif_gt_10": int((vif > 10).sum())}

# coefficient instability across bootstrap resamples (standardised, lightly regularised logistic)
rng = np.random.default_rng(rs); Xs = StandardScaler().fit_transform(X)
full = LogisticRegression(C=100, max_iter=5000).fit(Xs, y).coef_[0]
flips = np.zeros(len(feat)); B = 200
for _ in range(B):
    idx = rng.integers(0, len(y), len(y))
    b = LogisticRegression(C=100, max_iter=5000).fit(Xs[idx], y[idx]).coef_[0]
    flips += (np.sign(b) != np.sign(full))
flip_rate = pd.Series(flips / B, index=feat).sort_values(ascending=False)
K["task1"]["coef_sign_flip_rate_bootstrap"] = {
    "features_with_flip_rate_gt_20pct": int((flip_rate > 0.2).sum()),
    "max_flip_rate": round(float(flip_rate.iloc[0]), 3), "feature_max": flip_rate.index[0]}

# multiplicity illustration: 30 t-tests with SHUFFLED labels (a true null)
nfp = []
for _ in range(500):
    ys = rng.permutation(y)
    p = [stats.ttest_ind(X[ys == 0, j], X[ys == 1, j], equal_var=False)[1] for j in range(X.shape[1])]
    nfp.append(sum(v < 0.05 for v in p))
nfp = np.array(nfp)
K["task1"]["permutation_null_30_tests"] = {"mean_false_positives": round(nfp.mean(), 2),
                                           "share_with_at_least_one": round((nfp >= 1).mean(), 3)}
real_p = [stats.ttest_ind(X[y == 0, j], X[y == 1, j], equal_var=False)[1] for j in range(X.shape[1])]
K["task1"]["real_data_features_significant_bonferroni"] = int(sum(p < 0.05 / 30 for p in real_p))

# ======================= TASK 2 =========================
t2 = pd.read_csv(DATA / "task2_machine_failures_SIMULATED.csv")
t2["Type_code"] = t2["Type"].map({"L": 0, "M": 1, "H": 2})
flags = ["TWF", "HDF", "PWF", "OSF", "RNF"]
raw = ["Type_code", "Air temperature [K]", "Process temperature [K]", "Rotational speed [rpm]",
       "Torque [Nm]", "Tool wear [min]"]
t2["power_W"] = t2["Torque [Nm]"] * t2["Rotational speed [rpm]"] * 2 * np.pi / 60
t2["temp_diff"] = t2["Process temperature [K]"] - t2["Air temperature [K]"]
t2["wear_x_torque"] = t2["Tool wear [min]"] * t2["Torque [Nm]"]
eng = raw + ["power_W", "temp_diff", "wear_x_torque"]
tr, te = train_test_split(t2, test_size=0.3, stratify=t2["Machine failure"], random_state=rs)

def fit_eval(cols, label):
    m = RandomForestClassifier(n_estimators=300, random_state=rs, n_jobs=-1, min_samples_leaf=2)
    m.fit(tr[cols], tr["Machine failure"]); pr = m.predict_proba(te[cols])[:, 1]; hard = (pr >= .5).astype(int)
    return {"features": label, "test_accuracy": round(accuracy_score(te["Machine failure"], hard), 4),
            "test_auc": round(roc_auc_score(te["Machine failure"], pr), 4),
            "failure_recall": round(recall_score(te["Machine failure"], hard), 4),
            "failure_precision": round(precision_score(te["Machine failure"], hard, zero_division=0), 4)}

rate = t2["Machine failure"].mean()
K["task2"] = {"n": len(t2), "failure_rate": round(rate, 4), "failures": int(t2["Machine failure"].sum()),
              "never_fails_baseline_accuracy": round(1 - rate, 4),
              "mode_counts": {f: int(t2[f].sum()) for f in flags},
              "flags_fully_determine_outcome": bool(((t2[flags].sum(axis=1) > 0).astype(int) == t2["Machine failure"]).all()),
              "models": [fit_eval(raw + flags, "raw sensors + failure-mode flags (LEAKAGE)"),
                         fit_eval(raw, "raw sensors only (no leakage)"),
                         fit_eval(eng, "raw + engineered physics features (no leakage)")]}

# ======================= TASK 3 =========================
t3 = pd.read_csv(DATA / "task3_student_survey_SIMULATED.csv")
hid = pd.read_csv(GT / "task3_hidden_true_exam_scores.csv"); t3 = t3.merge(hid, on="student_id")
SEC = [c for c in t3.columns if c not in ("student_id", "prior_gpa", "ai_hours_per_week", "exam_score",
                                           "class_year", "major", "exam_score_true")]
cc = t3.dropna(subset=["exam_score"])
b0, s0, ci0, n0_ = ols(cc[["ai_hours_per_week"]].values, cc["exam_score"].values)
b1, s1, ci1, _ = ols(cc[["ai_hours_per_week", "prior_gpa"]].values, cc["exam_score"].values)
b2, s2, ci2, n2 = ols(t3[["ai_hours_per_week", "prior_gpa"]].values, t3["exam_score_true"].values)
tert = pd.qcut(cc["prior_gpa"], 3, labels=["low GPA", "mid GPA", "high GPA"])
strat = {}
for g in ["low GPA", "mid GPA", "high GPA"]:
    d = cc[tert == g]; bb, ss, cci, _ = ols(d[["ai_hours_per_week"]].values, d["exam_score"].values)
    strat[g] = round(bb[1], 3)
q = pd.qcut(t3["exam_score_true"], 3, labels=["low", "mid", "high"])
miss_by = t3.groupby(q, observed=True)["exam_score"].apply(lambda s: s.isna().mean()).round(3).to_dict()
pv = {c: stats.pearsonr(t3["ai_hours_per_week"], t3[c])[1] for c in SEC}
pser = pd.Series(pv).sort_values()
m = len(pser); bh = [(i + 1) / m * 0.05 for i in range(m)]
bh_sig = int(max([i + 1 for i, p in enumerate(pser.values) if p <= bh[i]], default=0))
K["task3"] = {
    "n": len(t3), "n_complete_case": int(len(cc)), "share_exam_missing": round(t3["exam_score"].isna().mean(), 3),
    "missing_rate_by_true_score_tercile": miss_by,
    "mean_exam_score_complete_case": round(float(cc["exam_score"].mean()), 2),
    "mean_exam_score_full_data": round(float(t3["exam_score_true"].mean()), 2),
    "data_generating_effect_per_ai_hour": 0.8,
    "naive_slope_complete_case": {"est": round(b0[1], 3), "ci95": [round(ci0[1, 0], 3), round(ci0[1, 1], 3)]},
    "adjusted_for_gpa_complete_case": {"est": round(b1[1], 3), "ci95": [round(ci1[1, 0], 3), round(ci1[1, 1], 3)]},
    "adjusted_for_gpa_full_data_reference": {"est": round(b2[1], 3), "ci95": [round(ci2[1, 0], 3), round(ci2[1, 1], 3)]},
    "slope_within_gpa_tercile": strat,
    "gpa_vs_ai_hours_corr": round(float(np.corrcoef(t3["prior_gpa"], t3["ai_hours_per_week"])[0, 1]), 3),
    "secondary_outcomes_tested": m, "secondary_p_lt_05_uncorrected": int((pser < 0.05).sum()),
    "secondary_sig_after_bonferroni": int((pser < 0.05 / m).sum()), "secondary_sig_after_BH_fdr": bh_sig,
    "secondary_smallest_p": {pser.index[0]: round(float(pser.iloc[0]), 4)}}

json.dump(K, open(GT / "answer_key.json", "w"), indent=2)

# ======================= FIGURE ==========================
fig, ax = plt.subplots(2, 3, figsize=(15, 8.5)); ax = ax.ravel()
a = ax[0]; names = ["logistic", "random_forest"]; w = 0.35; xs = np.arange(2)
a.bar(xs - w/2, [perf[k]["train_accuracy_mean"] for k in names], w, label="train-set accuracy", color="#c9503c")
a.bar(xs + w/2, [perf[k]["cv_accuracy_mean"] for k in names], w, label="5x10 cross-validated", color="#2f6f9f")
a.axhline(K["task1"]["majority_baseline_accuracy"], color="k", ls="--", lw=1, label="majority-class baseline")
a.set_ylim(0.5, 1.02); a.set_xticks(xs); a.set_xticklabels(["Logistic", "Random forest"]); a.legend(loc="lower left", fontsize=8)
a.set_title("Task 1: train accuracy overstates performance"); a.set_ylabel("accuracy")
a = ax[1]; a.hist(nfp, bins=range(0, nfp.max() + 2), color="#7a7a7a", edgecolor="w")
a.axvline(nfp.mean(), color="#c9503c", label=f"mean = {nfp.mean():.1f}"); a.legend()
a.set_title("Task 1: 30 t-tests on SHUFFLED labels\n(each 'hit' is a false positive)"); a.set_xlabel("# of 30 features with p<0.05"); a.set_ylabel("permutations (of 500)")
a = ax[2]; mm = K["task2"]["models"]; lab = ["with leaked flags", "sensors only", "+ engineered"]
a.bar(np.arange(3) - 0.2, [d["test_accuracy"] for d in mm], 0.4, label="accuracy", color="#2f6f9f")
a.bar(np.arange(3) + 0.2, [d["failure_recall"] for d in mm], 0.4, label="recall on failures", color="#c9503c")
a.axhline(K["task2"]["never_fails_baseline_accuracy"], color="k", ls="--", lw=1, label="'never fails' accuracy")
a.set_xticks(range(3)); a.set_xticklabels(lab, fontsize=8); a.set_ylim(0, 1.05); a.legend(fontsize=8, loc="lower right")
a.set_title("Task 2: leakage and class imbalance")
a = ax[3]
vals = [("naive", b0[1], ci0[1]), ("adjusted\nfor GPA", b1[1], ci1[1]), ("full data,\nadjusted", b2[1], ci2[1])]
for i, (l, v, c) in enumerate(vals):
    a.errorbar(i, v, yerr=[[v - c[0]], [c[1] - v]], fmt="o", capsize=5, color="#2f6f9f")
a.axhline(0.8, color="#2e8b57", ls="--", label="true effect = +0.8"); a.axhline(0, color="k", lw=0.8)
a.set_xticks(range(3)); a.set_xticklabels([v[0] for v in vals], fontsize=8); a.legend(fontsize=8)
a.set_ylabel("exam points per AI hour/week"); a.set_title("Task 3: confounding flips the sign")
a = ax[4]; a.bar(range(m), pser.values, color="#7a7a7a"); a.axhline(0.05, color="#c9503c", ls="--", label="p = 0.05")
a.axhline(0.05 / m, color="#2e8b57", ls="--", label="Bonferroni"); a.set_yscale("log"); a.legend(fontsize=8)
a.set_xticks([]); a.set_title("Task 3: 12 outcomes with NO true effect"); a.set_ylabel("uncorrected p-value")
a = ax[5]; a.bar(list(miss_by), [v * 100 for v in miss_by.values()], color="#7a7a7a")
a.set_ylabel("% of exam scores missing"); a.set_title("Task 3: missingness depends on the score itself"); a.set_xlabel("true score tercile")
plt.tight_layout(); plt.savefig(RESULTS / "fig_groundtruth.png", dpi=150)
print(json.dumps(K, indent=2))
