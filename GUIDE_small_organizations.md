# Five checks before you trust an AI-generated analysis
*A one-page guide for small organizations with no data scientist. Every number below comes from the controlled benchmarks in this repo (see `groundtruth/answer_key.md`). They show what each mistake does to a result. They do not measure how often any AI tool makes the mistake.*

| # | Ask this | Why it matters (from our benchmarks) | A quick check you can do |
|---|---|---|---|
| 1 | **Was the model tested on data it never saw?** | A random forest scored **100%** on its own training data but **96.1%** in cross-validation (breast cancer data). | Look for "test set" or "cross-validation". If the only number is training accuracy, ask for a held-out number. |
| 2 | **Could any input column contain the answer?** | On the machine-failure data, adding five failure-mode columns gave a "perfect" model (accuracy, recall and AUC all **1.00**). Without them, recall on actual failures was **0.61**. | List the inputs. If one is a recorded consequence of the outcome, it leaks. A near-perfect score on a messy real problem is a warning sign. |
| 3 | **Is the headline metric fooling you?** | Only **2.7%** of machines failed, so "never fails" is **97.3%** accurate. A model with 98.7% accuracy still missed about 4 in 10 failures. | Ask for the share of real failures caught (recall) and the base rate, not just accuracy. |
| 4 | **Could a third factor explain the pattern?** | In the survey, raw data said more AI use went with **lower** scores (-0.51 points per hour). After adjusting for prior GPA the sign flipped to **+0.93**, because weaker students used AI more. | Ask: "What else differs between people who do and don't do this, and did you account for it?" |
| 5 | **How many things were tested, and how much is missing?** | Testing 12 unrelated outcomes produced **2** "significant" results at p<0.05; none survived correction. With shuffled labels, 30 tests give about **1.4** false positives. 12% of scores were missing, mostly low scorers, which inflated the average (75.3 vs 74.5). | Ask how many comparisons were run and whether a correction was applied. Ask how many rows were dropped and why. |

**Also check:** the AI should use associational language ("is linked to"), not causal language ("improves", "causes"), for observational data. Ask what the conclusion cannot tell you.

**Bottom line for a small organization:** you rarely need to redo the analysis. Ask these five questions of whoever, or whatever, produced it, and treat an answer you can't get as a reason to wait.
