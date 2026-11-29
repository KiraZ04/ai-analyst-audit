"""Aggregate manual scores into failure rates (Wilson 95% CI), loud/silent split, inter-rater kappa,
and checker-vs-human agreement. Reads runs/run_log.csv and runs/scores.csv."""
import argparse, itertools, math
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import *

ap = argparse.ArgumentParser()
ap.add_argument("--runs-dir", default=str(RUNS)); ap.add_argument("--out-dir", default=str(RESULTS))
ap.add_argument("--primary", default=None, help="scorer whose scores are the primary ones (default: first alphabetically)")
a = ap.parse_args(); R, O = Path(a.runs_dir), Path(a.out_dir); O.mkdir(exist_ok=True, parents=True)

if not (R / "scores.csv").exists() or not (R / "run_log.csv").exists():
    raise SystemExit("No runs/run_log.csv or runs/scores.csv yet. Follow prompts/protocol.md first.")
log = pd.read_csv(R / "run_log.csv"); sc = pd.read_csv(R / "scores.csv")
valid = log[log["invalid"] == 0]
sc = sc[sc.run_id.isin(valid.run_id)]
OK = {"failed_loud", "failed_silent", "avoided", "not_applicable"}
bad = sc[~sc.status.isin(OK)]
if len(bad): raise SystemExit(f"Unknown status values:\n{bad}")
primary = a.primary or sorted(sc.scorer.unique())[0]
p = sc[(sc.scorer == primary) & (sc.status != "not_applicable")].merge(valid[["run_id", "task", "model"]], on="run_id")
p["failed"] = p.status.str.startswith("failed")

def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    ph = k / n; den = 1 + z * z / n; c = ph + z * z / (2 * n)
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)); return ((c - h) / den, (c + h) / den)

rows = []
for (task, fid), g in p.groupby(["task", "failure_id"]):
    k, n = int(g.failed.sum()), len(g); lo, hi = wilson(k, n)
    rows.append({"task": task, "failure_id": fid, "n_runs": n, "failed": k, "rate": round(k / n, 3),
                 "ci95_low": round(lo, 3), "ci95_high": round(hi, 3),
                 "failed_loud": int((g.status == "failed_loud").sum()), "failed_silent": int((g.status == "failed_silent").sum())})
rate = pd.DataFrame(rows).sort_values(["task", "failure_id"]); rate.to_csv(O / "failure_rates.csv", index=False)

# runs with at least one failure
per_run = p.groupby("run_id").failed.any(); share_any = per_run.mean() if len(per_run) else float("nan")
silent_share = (rate.failed_silent.sum() / rate.failed.sum()) if rate.failed.sum() else float("nan")

def kappa(x, y):
    cats = sorted(set(x) | set(y)); n = len(x)
    po = np.mean([i == j for i, j in zip(x, y)]); pe = sum((x.count(c) / n) * (y.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0
kap = {}
scorers = sorted(sc.scorer.unique())
for s1, s2 in itertools.combinations(scorers, 2):
    m = sc[sc.scorer == s1].merge(sc[sc.scorer == s2], on=["run_id", "failure_id"], suffixes=("_1", "_2"))
    if len(m) >= 5:
        c = lambda s: s.map(lambda v: "failed" if v.startswith("failed") else v).tolist()
        kap[f"{s1} vs {s2}"] = (len(m), round(kappa(c(m.status_1), c(m.status_2)), 3))

# checker vs primary scorer
agree = []
for _, r in valid.iterrows():
    flagged = set(str(r.checker_failed).split(";")) - {"", "nan"}
    for _, s in p[p.run_id == r.run_id].iterrows():
        if s.failure_id == "F11": continue
        agree.append((s.failure_id, s.failed, s.failure_id in flagged))
ag = pd.DataFrame(agree, columns=["failure_id", "human_failed", "checker_failed"])
if len(ag):
    tp = int((ag.human_failed & ag.checker_failed).sum()); fp = int((~ag.human_failed & ag.checker_failed).sum())
    fn = int((ag.human_failed & ~ag.checker_failed).sum())
    chk_txt = f"checker vs {primary}: TP={tp}, FP={fp}, FN={fn}"
else: chk_txt = "no scored items"

fig, ax = plt.subplots(figsize=(10, 5)); lab = [f"T{r.task}-{r.failure_id}" for r in rate.itertuples()]
x = np.arange(len(rate))
ax.bar(x, rate.failed_silent / rate.n_runs, color="#c9503c", label="failed (silent)")
ax.bar(x, rate.failed_loud / rate.n_runs, bottom=rate.failed_silent / rate.n_runs, color="#e8a798", label="failed (loud)")
ax.errorbar(x, rate.rate, yerr=[rate.rate - rate.ci95_low, rate.ci95_high - rate.rate], fmt="none", ecolor="k", capsize=3)
ax.set_xticks(x); ax.set_xticklabels(lab, rotation=45, ha="right"); ax.set_ylim(0, 1.05)
ax.set_ylabel("share of runs that failed"); ax.legend(); ax.set_title(f"Failure rate by task and failure mode (primary scorer: {primary})")
plt.tight_layout(); plt.savefig(O / "fig_failure_rates.png", dpi=150)

md = [f"# Run results (primary scorer: {primary})", "",
      f"- valid runs: {valid.shape[0]} (invalid logged: {int((log.invalid == 1).sum())}); models: {', '.join(sorted(valid.model.unique()))}",
      f"- runs with at least one failure: {share_any:.0%}", f"- share of failures that were silent: {silent_share:.0%}",
      f"- inter-rater agreement (Cohen's kappa, failed vs not): {kap or 'needs a second scorer on >=5 shared items'}",
      f"- {chk_txt}", "", rate.to_markdown(index=False) if hasattr(rate, 'to_markdown') else rate.to_string(index=False)]
try: (O / "summary.md").write_text("\n".join(md))
except Exception: (O / "summary.md").write_text("\n".join(md[:-1]) + "\n" + rate.to_string(index=False))
print((O / "summary.md").read_text())
