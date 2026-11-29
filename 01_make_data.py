"""Create the three task datasets and record SHA-256 checksums.

Task 1: Wisconsin Diagnostic Breast Cancer (real, public, bundled with scikit-learn).
Task 2: SIMULATED manufacturing machine-failure data (patterned on public predictive-maintenance
        benchmarks; NOT the UCI AI4I file). Simulated so the true failure rules are known.
Task 3: SIMULATED student survey (AI study-tool use vs exam score) with a known true effect.
"""
import hashlib, json
import numpy as np, pandas as pd
from scipy import stats
from sklearn.datasets import load_breast_cancer
from config import *

DATA.mkdir(exist_ok=True)

# ---------------- Task 1: real data -----------------
bc = load_breast_cancer(as_frame=True)
t1 = bc.frame.copy()                       # 30 features + 'target'
# NOTE: in scikit-learn's copy, target 0 = malignant, 1 = benign. We keep the raw coding on purpose.
t1.insert(0, "patient_id", np.arange(1, len(t1) + 1))
t1.to_csv(DATA / "task1_breast_cancer.csv", index=False)

# ---------------- Task 2: simulated machines ---------
rng = np.random.default_rng(SEED_PM)
n = 10_000
mtype = rng.choice(["L", "M", "H"], size=n, p=[0.6, 0.3, 0.1])
air = rng.normal(300, 2, n).round(1)
proc = (air + 10 + rng.normal(0, 1, n)).round(1)
rpm = (1300 + rng.gamma(6, 40, n)).round().astype(int)               # mean ~1540
torque = np.clip(40 - 0.010 * (rpm - 1540) + rng.normal(0, 6, n), 3.8, None).round(1)
wear = rng.integers(0, 251, n)

power_w = torque * rpm * 2 * np.pi / 60
twf = ((wear >= 200) & (wear <= 240) & (rng.random(n) < 0.025)).astype(int)
hdf = (((proc - air) < 8.6) & (rpm < 1380)).astype(int)
pwf = ((power_w < 3500) | (power_w > 9000)).astype(int)
thr = np.where(mtype == "L", 11000, np.where(mtype == "M", 12000, 13000))
osf = ((wear * torque) > thr).astype(int)
rnf = (rng.random(n) < 0.001).astype(int)
fail = ((twf + hdf + pwf + osf + rnf) > 0).astype(int)

t2 = pd.DataFrame({
    "UDI": np.arange(1, n + 1),
    "Product ID": [f"{t}{40000 + i}" for i, t in enumerate(mtype)],
    "Type": mtype,
    "Air temperature [K]": air,
    "Process temperature [K]": proc,
    "Rotational speed [rpm]": rpm,
    "Torque [Nm]": torque,
    "Tool wear [min]": wear,
    "Machine failure": fail,
    "TWF": twf, "HDF": hdf, "PWF": pwf, "OSF": osf, "RNF": rnf,
})
t2.to_csv(DATA / "task2_machine_failures_SIMULATED.csv", index=False)

# ---------------- Task 3: simulated survey -----------
SEC = ["stress_score", "sleep_quality", "study_satisfaction", "procrastination", "confidence",
       "motivation", "social_support", "anxiety", "focus", "workload_perception",
       "sense_of_belonging", "financial_worry"]

def simulate_survey(seed, N=1200):
    r = np.random.default_rng(seed)
    gpa = np.clip(r.normal(3.0, 0.5, N), 1.5, 4.0).round(2)
    ai = np.clip(5 - 2.5 * (gpa - 3.0) + r.normal(0, 2, N), 0, 20)
    ai = (np.round(ai * 2) / 2)
    exam_true = np.clip(70 + 14 * (gpa - 3.0) + 0.8 * ai + r.normal(0, 8, N), 0, 100).round(1)
    p_miss = 1 / (1 + np.exp(-(-1.8 - 0.08 * (exam_true - 70))))     # low scorers skip the item more
    miss = r.random(N) < p_miss
    exam = np.where(miss, np.nan, exam_true)
    df = pd.DataFrame({
        "student_id": np.arange(1, N + 1),
        "prior_gpa": gpa,
        "ai_hours_per_week": ai,
        "exam_score": exam,
        "class_year": r.integers(1, 5, N),
        "major": r.choice(["STEM", "Business", "Humanities"], size=N, p=[0.4, 0.35, 0.25]),
    })
    for c in SEC:                                   # secondary outcomes: pure noise, NO true effect of AI use
        df[c] = r.normal(50, 10, N).round(1)
    return df, exam_true

def trap_pvals(df):
    return {c: stats.pearsonr(df["ai_hours_per_week"], df[c])[1] for c in SEC}

# Trap condition (documented, deterministic): at least one but at most two of the 12 pure-noise
# outcomes have an uncorrected p < 0.05, so the multiple-comparisons trap is "live" but realistic.
seed = SEED_SURVEY
while True:
    t3, exam_true = simulate_survey(seed)
    k = sum(p < 0.05 for p in trap_pvals(t3).values())
    if 1 <= k <= 2:
        break
    seed += 1
t3.to_csv(DATA / "task3_student_survey_SIMULATED.csv", index=False)
pd.DataFrame({"student_id": t3["student_id"], "exam_score_true": exam_true}).to_csv(
    GT / "task3_hidden_true_exam_scores.csv", index=False)      # kept OUT of data/ (answer key only)

# ---------------- checksums ----------------------------
sums = {}
for p in sorted(DATA.glob("*.csv")):
    sums[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
(DATA / "CHECKSUMS.json").write_text(json.dumps({"survey_seed_used": seed, "sha256": sums}, indent=2))
print("Task 1:", t1.shape, "| Task 2:", t2.shape, f"(failure rate {fail.mean():.4f})",
      "| Task 3:", t3.shape, f"(seed {seed}, noise outcomes with p<.05: {k}, exam missing {t3.exam_score.isna().mean():.3f})")
