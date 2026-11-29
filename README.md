# AI Analyst Audit: how do AI-written data analyses fail, and can simple checks catch it?

A small, fully reproducible audit harness. It gives an AI tool three realistic analysis tasks, scores its responses against an independently computed answer key using a pre-defined failure rubric, and tests an automated "oversight" checker.

## Status: what is done and verified vs. what is still yours to do

| Part | Status |
|---|---|
| 3 task datasets (1 real, 2 simulated with known truth), checksummed | Done, reproducible byte-for-byte |
| Independent answer key (`groundtruth/answer_key.md`, `results/fig_groundtruth.png`) | Done, deterministic |
| Failure rubric (11 modes) + loud/silent definition (`rubric/`) | Done |
| Neutral task prompts + run protocol + randomized run order (`prompts/`, `runs/run_order.csv`) | Done |
| Automated checker (`03_checker.py`) validated on 12 labelled fixtures | Done (see limits) |
| Run logger, scoring/aggregation code, tests | Done, tested |
| **The 15 AI runs and their scores** | **Not done. Needs you** |

**Why the runs are not included:** the analysis environment I built this in cannot call an independent AI model, and I know the answer key and traps, so any "run" I wrote myself would not be a valid measurement. Writing fake runs would make the results meaningless. Instead, everything needed to execute and score real runs is ready.

## What you do (about 4-6 hours)
1. `pip install -r requirements.txt`
2. Follow `prompts/protocol.md`: 15 runs (3 tasks x 5), fresh chat each, prompts pasted verbatim, order in `runs/run_order.csv`.
3. Log each run: `python 05_log_run.py --task 2 --model "<exact model>" --interface "<app>" --code-exec yes --response response.md`
4. Score each run in `runs/scores.csv` (template: `runs/scores_TEMPLATE.csv`) **before** reading `groundtruth/answer_key.md`.
5. Have a second person re-score at least 5 runs (kappa is reported).
6. `python 06_score_runs.py` produces `results/failure_rates.csv`, `results/fig_failure_rates.png`, `results/summary.md`.

You can also paste the responses into a chat with me and I'll score them against the rubric for a second opinion (note: if the audited model is Claude, say so; same-family scoring is a limitation).

## What is already established (reproducible: `python tests/test_pipeline.py`)
- **Overfit evaluation:** random forest train accuracy 1.00 vs 0.961 cross-validated (Task 1).
- **Leakage:** failure-mode flags give a perfect score (AUC 1.00); without them failure recall is 0.61, and 0.75 with engineered physics features (Task 2). A never-fails model is 97.3% accurate.
- **Confounding:** naive slope -0.51 vs +0.93 adjusted for GPA (true effect +0.8, inside the 95% CI) (Task 3).
- **Multiplicity:** 2 of 12 truly null outcomes reach p<0.05 uncorrected; 0 survive Bonferroni/FDR. With shuffled labels, 30 tests yield ~1.4 false positives; 47% of shuffles produce at least one.
- **Missingness:** 11.9% missing, concentrated in low scorers; complete-case mean 75.29 vs true 74.49.
- **Checker** (`results/checker_validation.csv`): on 12 hand-written fixtures (51 scored items) the first pass had precision 0.95 and recall 0.90 (`checker_validation_firstpass_before_fixes.csv`); after two generic regex fixes, precision 1.00 and recall 0.95. The one miss is a deliberate case where leakage enters implicitly through `select_dtypes`, which a text checker cannot see.

## Limits you should state honestly
- Tasks 2 and 3 are **simulated** on purpose so the true answer is known. Task 2 is patterned on public predictive-maintenance benchmarks but is not the UCI AI4I file. Task 3's seed was chosen so the multiple-comparison trap is live (documented in `01_make_data.py`). Traps are designed, so failure rates describe these tasks, not AI analysis in general.
- The checker and fixtures have the same author and the checker was refined after seeing fixture errors, so its numbers are optimistic. Its accuracy on real AI responses is unknown until you run `06_score_runs.py` (it reports checker-vs-human agreement).
- 5 runs per task is a pilot: report rates with the Wilson intervals provided, and do not generalize across models or versions.
- F11 (unsupported numbers) is manual-only.
- Scoring requires judgment. Report kappa.

## What you can truthfully say now vs. later
- **Now:** "I built a reproducible audit harness with known-truth benchmarks, a failure rubric, and a rule-based checker validated on labelled fixtures."
- **After you complete the runs:** add the failure rates, the loud/silent split, and the checker-vs-human agreement.

## Files
`01_make_data.py` data | `02_ground_truth.py` answer key | `03_checker.py` oversight checker | `04_validate_checker.py` | `05_log_run.py` | `06_score_runs.py` | `make_fixtures.py` | `GUIDE_small_organizations.md` | `tests/` | `environment.txt`
