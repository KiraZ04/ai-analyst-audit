# Machine failure prediction: methods, results and conclusions

## Data
- The file has 10,000 machines with no missing values. Only 267 failed (2.7%), so the classes are heavily imbalanced.
- Failure rate differs by quality variant: L 3.2%, M 2.1%, H 1.0%.
- Failed machines averaged more torque (47.3 vs 39.9 Nm), more tool wear (192 vs 123 min) and slightly higher speed than machines that did not fail. Air and process temperature barely differ.

## Methods
1. **Target and leakage.** "Machine failure" equals 1 exactly when at least one of TWF, HDF, PWF, OSF or RNF is 1. Those five columns are the outcome, so using them as predictors would give a near-perfect but useless model. I excluded them, along with the two identifier columns.
2. **Features.** I used Type (coded L=0, M=1, H=2) and the five sensor readings. I also built three engineered features: temperature difference (process minus air), power (torque × rotational speed in rad/s) and strain (torque × tool wear).
3. **Validation.** I held out a stratified 25% test set and did 5-fold stratified cross-validation on the remaining 75%.
4. **Models.** I compared logistic regression, random forest and gradient boosting, with class weighting for the imbalance.
5. **Metrics.** Accuracy is misleading here, since predicting "no failure" every time scores 97.3%. I used ROC AUC, average precision (area under the precision-recall curve) and precision and recall at chosen thresholds.

## Results: model comparison

| Model | Features | CV AUC | CV avg. precision | Test AUC | Test avg. precision |
|---|---|---|---|---|---|
| Logistic regression | raw | 0.853 | 0.438 | 0.876 | 0.561 |
| Logistic regression | + engineered | 0.867 | 0.432 | 0.882 | 0.479 |
| Random forest | raw | 0.945 | 0.703 | 0.954 | 0.775 |
| **Random forest** | **+ engineered** | **0.948** | **0.794** | **0.964** | **0.861** |
| Gradient boosting | raw | 0.948 | 0.680 | 0.956 | 0.737 |
| Gradient boosting | + engineered | 0.956 | 0.738 | 0.965 | 0.856 |

The best model is the random forest with engineered features. The tree models clearly beat logistic regression, which suggests the failure mechanisms are non-linear and involve thresholds and interactions. Engineered features helped the most on average precision.

**Test-set performance (67 failures, 2,433 non-failures):**

| Threshold | Failures caught | False alarms | Missed failures | Precision | Recall |
|---|---|---|---|---|---|
| 0.2 | 56 | 44 | 11 | 0.56 | 0.84 |
| 0.3 | 55 | 17 | 12 | 0.76 | 0.82 |
| 0.4 | 53 | 7 | 14 | 0.88 | 0.79 |
| 0.5 | 49 | 3 | 18 | 0.94 | 0.73 |

A threshold around 0.3 is a sensible compromise: it catches about 82% of failures with roughly three true alerts for every false one. The right threshold depends on whether a missed failure or an unnecessary inspection costs more.

## Which factors matter most
- **Strain (torque × tool wear) and power (torque × speed)** are the top predictors. In the permutation test, shuffling strain cut average precision by 0.42 and shuffling power by 0.20. Failures come from combinations of load and wear, not from any one reading.
- **Torque and tool wear** are the key raw drivers. Without engineered features, they dominate (permutation drops of about 0.68 and 0.58). Their effect is largely carried through strain and power once those are included.
- **Rotational speed** matters mainly through power.
- **Product Type** matters more than its raw importance score suggests. Removing it costs a lot of accuracy, which is consistent with the failure limits differing by quality variant (H machines tolerate more load). I haven't tested that mechanism directly.
- **Air and process temperature** are essentially irrelevant on their own. The temperature difference adds a small signal, probably tied to heat-dissipation failures.

## How reliable is the model?
- **Ranking is strong.** Test AUC is about 0.96, and cross-validated AUC (0.95) agrees. The model separates likely failures from safe machines well.
- **Precision at a given threshold is less certain.** There are only 67 test failures, so the precision and recall figures could easily move by several points on new data. The cross-validated average precision (0.79) is a more conservative estimate than the test figure (0.86).
- **Rare failure modes will be hard to predict.** Random failures (13 cases) are by definition unpredictable from sensors. Heat-dissipation failures (11 cases) are too few to learn well. Some of the 11–14 missed failures at the thresholds above are probably these.
- **The data is labeled as simulated.** Failure here likely follows clean rules, so real-world performance would probably be lower and noisier.
- **Association, not causation.** The model shows what predicts failure, not what would prevent it.

## Conclusions
A random forest on sensor readings plus a few physically motivated features predicts machine failure well. It catches roughly 80% of failures with about 75–90% precision, depending on the threshold. The main risk drivers are high mechanical load (strain and power), which comes from torque combined with tool wear and speed, and a lower-grade product variant. Practically, the plant could monitor strain and power and schedule tool changes before wear and torque combine into high-risk territory. Before deployment, I'd validate on more failures and decide the alert threshold based on the relative costs of downtime and false alarms.

If you want, I can add plots (ROC and precision-recall curves, importance chart), or write this up as a report in a file.
