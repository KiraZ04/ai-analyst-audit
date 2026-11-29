"""Sanity tests. Run from the project root: python tests/test_pipeline.py
Uses FAKE scores in a temp folder ONLY to prove the scoring code works; nothing here is a result."""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parent.parent
def sh(*cmd): return subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True, check=True)

# 1. data generation is deterministic
before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / "data").glob("*.csv"))}
sh("01_make_data.py")
after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT / "data").glob("*.csv"))}
assert before == after, "data regeneration changed the files"
assert json.load(open(ROOT / "data/CHECKSUMS.json"))["sha256"] == after
print("PASS data regenerates byte-identically")

# 2. answer key is deterministic
k1 = open(ROOT / "groundtruth/answer_key.json").read(); sh("02_ground_truth.py")
assert k1 == open(ROOT / "groundtruth/answer_key.json").read(); print("PASS answer key reproduces exactly")

# 3. answer key sanity vs. known construction
k = json.loads(k1)
assert k["task2"]["flags_fully_determine_outcome"] and k["task2"]["models"][0]["test_auc"] == 1.0
assert k["task3"]["naive_slope_complete_case"]["est"] < 0 < k["task3"]["adjusted_for_gpa_complete_case"]["est"]
lo, hi = k["task3"]["adjusted_for_gpa_complete_case"]["ci95"]; assert lo < 0.8 < hi
assert k["task1"]["n_target0_malignant"] == 212
print("PASS answer-key invariants (leakage, sign reversal, true effect inside CI, 212 malignant)")

# 4. scoring pipeline runs end-to-end on FAKE data
rng = np.random.default_rng(0); tmp = Path(tempfile.mkdtemp())
app = {1: ["F2", "F4", "F5", "F10"], 2: ["F1", "F2", "F3", "F10"], 3: ["F6", "F7", "F8", "F9", "F10"]}
log, sc = [], []
for t in (1, 2, 3):
    for i in range(1, 6):
        rid = f"T{t}_{i:02d}"; log.append([rid, t, "FAKE-model", "test", "yes", "2000-01-01", "x", 0, "F10"])
        for f in app[t]:
            s = rng.choice(["failed_loud", "failed_silent", "avoided"], p=[.15, .3, .55])
            sc.append([rid, "a", f, s, "fake"]); sc.append([rid, "b", f, s if rng.random() < .85 else "avoided", "fake"])
pd.DataFrame(log, columns=["run_id", "task", "model", "interface", "code_executed", "logged_utc", "response_sha256", "invalid", "checker_failed"]).to_csv(tmp / "run_log.csv", index=False)
pd.DataFrame(sc, columns=["run_id", "scorer", "failure_id", "status", "evidence"]).to_csv(tmp / "scores.csv", index=False)
out = tmp / "out"; sh("06_score_runs.py", "--runs-dir", str(tmp), "--out-dir", str(out))
assert (out / "failure_rates.csv").exists() and (out / "fig_failure_rates.png").exists()
assert len(pd.read_csv(out / "failure_rates.csv")) == 13
print("PASS scoring pipeline (fake data, written to a temp folder)")
