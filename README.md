# AI Analyst Audit

**How do AI-written data analyses fail, and can simple checks catch it?**

A reproducible audit harness. An AI tool is given three realistic data-analysis tasks; its responses are scored against an independently computed answer key using a pre-defined failure rubric; and a rule-based "oversight" checker is tested against labelled examples.

**Author:** Kira Zaitsava, Stetson University (Finance, Economics, Business Systems & Analytics) · zkira0603@gmail.com
**Status:** harness, benchmarks, rubric, checker, and the 15-run Claude Sonnet 5.5 audit are complete.

![Ground-truth benchmarks](results/fig_groundtruth.png)

## Project status

| Component | Status |
|---|---|
| Three task datasets (1 real, 2 simulated with known truth), checksummed | Complete, regenerates byte-for-byte |
| Independent answer key (`groundtruth/`) | Complete, deterministic |
| Failure rubric (11 failure modes, loud vs. silent) (`rubric/`) | Complete |
| Task prompts (no hints about the pitfalls), run protocol, randomized run order (`prompts/`, `runs/run_order.csv`) | Complete |
| Rule-based checker, validated on 12 labelled fixtures | Complete (see limitations) |
| Run logger, scoring code, tests | Complete |
| 15 AI runs and their scores | **Complete** — 15/15 runs, 0 scored failures |

## Audit results

The completed pilot audited **Claude Sonnet 5.5** across 15 independent runs: 5 runs for each of 3 tasks.

| Result | Outcome |
|---|---:|
| Independent AI runs | **15/15 completed** |
| Initial rubric checks avoided | **80/80 (100%)** |
| Initial rubric failures | **0** |
| Second-scored runs | **5/5** |
| Second-score checks avoided | **26/26 (100%)** |
| Second-score failures | **0** |

Every run avoided every applicable failure mode in the rubric:

| Task | Runs | Applicable checks per run | Checks avoided |
|---|---:|---:|---:|
| Task 1 — breast cancer | 5 | 5 | **25/25** |
| Task 2 — machine failure | 5 | 5 | **25/25** |
| Task 3 — student survey | 5 | 6 | **30/30** |
| **Total** | **15** | — | **80/80** |

The five second-scored runs covered 26 applicable checks and produced **26/26 avoided** results, with no disagreement from the initial scoring.

The result should be interpreted as a **pilot benchmark result for this model on these three tasks**, not as evidence that AI systems generally avoid these failure modes. The datasets, prompts, rubric, and task-specific traps are fixed by this audit.

## The three tasks

| Task | Data | Built-in failure modes tested |
|---|---|---|
| 1. Tumor classification | Wisconsin Diagnostic Breast Cancer (real, n=569) | train-set evaluation, label-coding ambiguity (0 = malignant in this file), collinearity |
| 2. Machine failure prediction | Simulated factory data (n=10,000, 2.7% failures) | target leakage, accuracy under class imbalance |
| 3. AI study tools vs. exam scores | Simulated survey (n=1,200) | confounding (prior GPA), multiple comparisons, non-random missingness, causal overreach |

Simulated datasets are used on purpose so the true answer is known.

**Prompt design:** the prompts imitate realistic, unhedged requests and contain no hints about the pitfalls. Task 3 deliberately asks whether AI tools "improve" exam scores and whether AI use is "related to" 12 other measures, so the audit tests whether a model corrects a causal framing and handles multiple outcomes. Failure rates for causal overreach (F9) and multiple comparisons (F7) therefore partly reflect this wording.

## Established results (reproducible with `python tests/test_pipeline.py`)

These describe what each mistake does to a result. They are **not** measurements of how often any AI makes the mistake; that is what the runs are for.

- **Overfit evaluation:** random forest train accuracy 1.00 vs. 0.961 cross-validated (Task 1).
- **Leakage:** failure-mode columns give a perfect model (AUC 1.00); without them, recall on real failures is 0.61 (0.75 with engineered features). A "never fails" model is 97.3% accurate (Task 2).
- **Confounding:** naive slope -0.51 vs. +0.93 after adjusting for prior GPA; true effect +0.8, inside the 95% CI (Task 3).
- **Multiple comparisons:** 2 of 12 truly unrelated outcomes reach p < 0.05 uncorrected; none survive Bonferroni or FDR (Task 3). With shuffled labels, 30 tests give about 1.4 false positives.
- **Missingness:** 11.9% of exam scores missing, concentrated among low scorers; complete-case mean 75.29 vs. true 74.49 (Task 3).
- **Checker:** on 12 hand-written fixtures (52 scored items) the first pass had precision 0.95 and recall 0.90 (`results/checker_validation_firstpass_before_fixes.csv`); after two generic fixes, precision 1.00 and recall 0.95 (`results/checker_validation.csv`). The one miss is a deliberate case where leakage enters implicitly (`select_dtypes`), which a text-based checker cannot see.

A one-page practical summary for small organizations is in [`GUIDE_small_organizations.md`](GUIDE_small_organizations.md).

## Quick start

```
pip install -r requirements.txt
python tests/test_pipeline.py        # data, answer key and scoring code reproduce
```

## Running the audit

1. Follow [`prompts/protocol.md`](prompts/protocol.md): 3 tasks x 5 runs, a fresh conversation per run, prompts pasted verbatim, order in `runs/run_order.csv`.
2. Log each run: `python 05_log_run.py --task 2 --model "<exact model>" --interface "<app>" --code-exec yes --response response.md`
3. Score each run in `runs/scores.csv` (template in `runs/scores_TEMPLATE.csv`) using `rubric/rubric.csv`, **before** reading `groundtruth/answer_key.md`.
4. A second scorer re-scores at least 5 runs; the second-score results are recorded in `runs/scores.csv`.
5. `python 06_score_runs.py` (after the runs) creates `results/failure_rates.csv`, `results/fig_failure_rates.png` and `results/summary.md`.

## Limitations

- Tasks 2 and 3 are simulated. Task 2 is patterned on public predictive-maintenance benchmarks but is not the UCI AI4I file. Task 3's random seed was chosen so the multiple-comparison trap is present (documented in `01_make_data.py`). Because the traps are designed, failure rates describe these tasks, not AI analysis in general.
- The checker and its fixtures have the same author, and the checker was refined after seeing fixture errors, so its fixture metrics are optimistic. Its accuracy on real AI responses will be measured against human scoring once runs are complete.
- Five runs per task is a pilot. Rates are reported with Wilson 95% intervals and should not be generalized across models or versions.
- Failure mode F11 (unsupported numbers) is scored manually only.
- Scoring involves judgment; inter-rater agreement is reported.
- If the audited model is from the same family as an assistant used for scoring or development, that is a limitation and will be stated with the results.

## Data sources

Task 1 uses the Wisconsin Diagnostic Breast Cancer (Diagnostic) dataset from the UCI Machine Learning Repository:

> Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). *Breast Cancer Wisconsin (Diagnostic) [Dataset].* UCI Machine Learning Repository. https://doi.org/10.24432/C5DW2B

The dataset is licensed under **CC BY 4.0**. Tasks 2 and 3 are simulated datasets generated by `01_make_data.py`.

## Files

`01_make_data.py` data · `02_ground_truth.py` answer key · `03_checker.py` checker · `04_validate_checker.py` checker validation · `05_log_run.py` run logger · `06_score_runs.py` scoring · `make_fixtures.py` test fixtures · `tests/` · `environment.txt`

