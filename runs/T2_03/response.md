# Predicting machine failure: methods, results and conclusions

## 1. Data and setup

- **Data:** 10,000 machines, no missing values and no duplicates. Only **267 (2.67%) failed**, so the classes are heavily imbalanced.
- **Leakage check:** the failure-mode columns (TWF, HDF, PWF, OSF, RNF) fully determine `Machine failure`. A machine has failed exactly when at least one of them is 1 (253 with one mode, 14 with two). They describe the outcome rather than predict it, so I **excluded them, along with `UDI` and `Product ID`**. A model using them would score about 100% and be useless for prediction. I used them only to interpret the results.
- **Predictors:** the five sensor readings and `Type` (dummy-coded). I also engineered three physically motivated features:
  - temperature difference = process − air temperature
  - mechanical power = torque × angular speed
  - wear × torque (strain)
- **Split:** 75% train and 25% test (2,500 machines, 67 failures), stratified by outcome. I made all model choices with 5-fold stratified cross-validation on the training set only. The test set was used once at the end.
- **Metrics:** accuracy is misleading here, since predicting "no failure" every time gives 97.3%. I report **ROC-AUC, PR-AUC** (the base rate is 2.7%, so a random model scores about 0.03), precision and recall.

## 2. Model comparison

| Model | CV ROC-AUC | CV PR-AUC | Test ROC-AUC | Test PR-AUC |
|---|---|---|---|---|
| Logistic, raw features | 0.852 | 0.435 | 0.876 | 0.545 |
| Logistic, engineered | 0.866 | 0.430 | 0.883 | 0.471 |
| Random forest, raw | 0.945 | 0.700 | 0.956 | 0.772 |
| **Random forest, engineered** | **0.949** | **0.793** | **0.970** | **0.860** |
| Gradient boosting, raw | 0.950 | 0.675 | 0.937 | 0.713 |
| Gradient boosting, engineered | 0.957 | 0.756 | 0.965 | 0.829 |

The linear model does poorly, which tells us the failure mechanism is non-linear (see section 4). The **random forest with engineered features** has the best cross-validated PR-AUC, so it is the final model. Gradient boosting is close behind.

## 3. How reliable is the model?

I chose the classification threshold (0.51) on cross-validated training predictions, not on the test set. On the held-out test set:

| | Predicted OK | Predicted failure |
|---|---|---|
| **Actually OK** | 2,430 | 3 |
| **Actually failed** | 19 | 48 |

- **Precision is 94%.** When the model raises an alarm, it is almost always right (3 false alarms in 2,433 healthy machines).
- **Recall is 72%.** It catches roughly 7 in 10 failures and misses 19 of 67.
- **Ranking ability is strong.** ROC-AUC is 0.97 and PR-AUC is 0.86, against a 0.03 baseline.
- **There is real uncertainty.** With only 67 test failures, bootstrap 95% intervals are wide: ROC-AUC 0.94–0.99, PR-AUC 0.79–0.93 and recall 0.61–0.82.
- **Trade-off:** lowering the threshold would catch more failures at the cost of more false alarms. The right balance depends on whether an unplanned breakdown or an unnecessary inspection is more expensive. I would let operations set that.

**Caveats:**
- The file name says the data are simulated, so real-world performance could differ.
- The conclusions rest on a single split.
- Some failures (probably the "random failure" mode, about 0.1% of machines) are unpredictable by design. This puts a ceiling on recall.

## 4. Which factors matter most?

I used permutation importance on the test set (drop in PR-AUC when a feature is shuffled). Importance is shared among correlated features, so the engineered features take credit from their components. In the model with raw features only, **torque and tool wear** lead, followed by rotational speed.

| Rank | Factor | Evidence |
|---|---|---|
| 1 | **Wear × torque (strain)** | Failure rate is 4% when it is 10,000–11,000, **60%** at 11,000–12,000 and **90%** above 12,000. Tool wear above 200 min together with torque above 50 Nm fails 67% of the time (109 machines). |
| 2 | **Mechanical power** | Every machine with power below 3,500 W (10) or above 9,000 W (76) failed. The 7,000–9,000 W band fails at 4.5%, against 0.8% in the middle. |
| 3 | **Tool wear** alone | Failure rate is about 1% up to 200 min and **9.4%** above 200 min. |
| 4 | **Torque** alone | Failure rate is **25%** above 50 Nm, against 0.8% at 30–40 Nm. |
| 5 | **Rotational speed** | High speed (>1,700 rpm) is riskier: 6.6%, rising to 15% above 1,900 rpm. |
| 6 | **Product type** | L fails at 3.2%, M at 2.1% and H at 1.0%. The effect is modest. |
| 7 | **Temperature difference** | Minor, though it shows up in the model. |
| – | **Air and process temperature** | Essentially no predictive value on their own. |

## 5. Conclusions

1. **Failures follow a handful of physical operating limits, not general drift.** They concentrate where torque is high, tools are worn and power is out of range. These interactions explain why tree-based models far outperform logistic regression.
2. **A random forest with engineered features predicts failure well** (test ROC-AUC 0.97, precision 94%, recall 72%), but it misses about 28% of failures at the chosen threshold.
3. **Practical advice:**
   - Replace tools before about 200 minutes of wear.
   - Avoid sustained torque above about 50 Nm, especially on worn tools.
   - Monitor power, since both very low and very high values signal failure.
   - Treat L-type products as the most failure-prone.
4. **Next steps:** validate on genuinely new data, fine-tune the threshold against real maintenance costs, and calibrate the probabilities if they will be used for scheduling.

Methods in short: scikit-learn with class-weighted models and fixed random seeds for reproducibility. I can also provide the full script, a feature-importance chart or a write-up in report format if you need it.
