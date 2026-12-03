# Predicting machine failure: methods, results, conclusions

The model is a random forest. On a held-out test set it correctly flags about 3 in 4 real failures, and about 9 in 10 of its alarms are genuine. The figure `model_results.png` shows the ROC curve, the precision–recall curve and the feature importances.

## 1. Data and preparation
- The file has 10,000 machines, with no missing values and no duplicate rows or IDs.
- **Only 267 machines failed (2.67%).** Always predicting "no failure" would be 97.3% accurate, so accuracy is a misleading metric here. I used ROC-AUC, PR-AUC (average precision), recall and precision instead.
- **I excluded TWF, HDF, PWF, OSF and RNF from the model.** They are the *reasons* for a failure. Every failed machine has at least one flag set, so using them would predict failure with perfect accuracy but no real foresight. I also dropped UDI and Product ID, which are identifiers.
- Predictors were Type, air temperature, process temperature, rotational speed, torque and tool wear.
- I added three engineered features suggested by the physics of the failure modes (the failure-mode rows differ visibly on these variables):
  - temperature difference = process − air;
  - power = torque × angular speed;
  - strain = tool wear × torque.

## 2. Method
- The data was split 80/20 with stratification: 8,000 training rows (214 failures) and 2,000 test rows (53 failures). The test set was used once, at the end.
- I compared logistic regression, random forest and gradient boosting using 5-fold stratified cross-validation on the training data only.
- I chose the decision threshold (0.44) from cross-validated predictions on the training data, not from the test set.

| Model (5-fold CV) | ROC-AUC | PR-AUC |
|---|---|---|
| Logistic, raw features | 0.867 | 0.48 |
| Random forest, raw features | 0.948 | 0.74 |
| Random forest, + engineered features | 0.955 | 0.81 |
| Gradient boosting, + engineered features | 0.958 | 0.80 |

Logistic regression is clearly worse because failures depend on non-linear thresholds and interactions. The random forest and gradient boosting were statistically indistinguishable, so I kept the random forest.

## 3. How reliable is it? (held-out test set)
- **ROC-AUC is 0.965 (95% bootstrap CI 0.93–0.99).**
- **PR-AUC is 0.85 (CI 0.75–0.93)**, against a base rate of 0.027.
- At the 0.44 threshold, the confusion matrix is:

| | Predicted failure | Predicted OK |
|---|---|---|
| **Actually failed** | 40 | 13 |
| **Actually OK** | 6 | 1,941 |

- Recall is 75% and precision is 87%.
- The predicted probabilities are reasonably calibrated (Brier score 0.0087). The top-risk group had a predicted risk of about 31% against an observed 24%, so the model slightly over-predicts at the top.
- Missing a failure is probably costlier than a false alarm. Lowering the threshold would raise recall at the price of more false alarms, and the right balance depends on your costs.

**By failure mode in the test set** (the counts are small):
- OSF (overstrain): 29 of 29 caught.
- PWF (power): 12 of 14.
- TWF (tool wear): 2 of 6.
- HDF (heat dissipation): 0 of 4.
- RNF (random): 0 of 3.

Random failures are unpredictable by definition, and I would not draw conclusions from the 4 HDF cases.

## 4. Which factors matter most
Permutation importance on the test set, measured as the drop in PR-AUC when a feature is shuffled:

| Feature | Importance |
|---|---|
| Strain (wear × torque) | 0.45 |
| Power (torque × speed) | 0.17 |
| Type | 0.13 |
| Rotational speed | 0.03 |
| Temperature difference | 0.02 |
| Tool wear | 0.01 |
| Air / process temperature | ≈ 0 |

The raw data shows the same story:
- **Tool wear** matters mainly above about 200 min. The failure rate is about 1% below 200 min and **9.2%** above it.
- **Torque** matters above about 50 Nm. The failure rate is **24%** there, against about 1–2% in the 30–50 Nm range.
- **Speed and power** matter at the extremes. The failure rate is 8% above 1,800 rpm and 4.8% below 1,400 rpm, and power failures cluster at unusually high or low power.
- **Type** matters through its interaction with strain. Low-quality (L) machines fail most (3.2%), then M (2.1%) and H (1.0%), which is consistent with higher-quality types tolerating more strain.
- **Air and process temperature** are essentially irrelevant on their own, and they are highly correlated with each other (r = 0.89). The temperature *difference* matters slightly.

Importances of correlated or engineered features are shared between them. Torque and wear look unimportant in the engineered model only because strain captures them. In the raw-feature model they rank first and second.

## 5. Limitations
- With 53 test failures, all the test-set figures are imprecise, as the wide confidence intervals show.
- The dataset is labelled simulated. Real machines might show different thresholds, and the model should be validated on real data before use.
- Without timestamps I could not test whether the model predicts *future* failures. The split is random, not chronological.
- The engineered features came from domain reasoning and from looking at the failure modes. They are plausible, but they add some risk of optimism, so the raw-feature model (test AUC 0.956, PR-AUC 0.75) is a useful conservative reference.

## Conclusions
1. Machine failure is predictable. The model has about 0.96 ROC-AUC and finds roughly three-quarters of failures with few false alarms.
2. The main drivers are high mechanical strain (long tool use combined with high torque), extreme power or speed, and low product quality (L).
3. Practical rules of thumb: replace tools before about 200 minutes of wear, and avoid running at high torque (above about 50 Nm) with worn tools, especially on L-type products.
4. Temperature readings add little. The temperature difference adds a small signal, and the failure-mode flags must not be used as inputs.

I can export the full script or write this up as a report if you'd like.
