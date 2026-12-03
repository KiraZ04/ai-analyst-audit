# Predicting machine failure

## Summary
A gradient-boosting model on a few engineered physical features predicts failures well. On held-out machines it reaches ROC-AUC 0.965 and average precision 0.83, against a 2.7% base failure rate. It finds about 80% of failures, and nearly everything it flags is a real failure. The failures it misses are mostly the ones that look random in this data.

## Data
- 10,000 machines, no missing values, no duplicate IDs.
- 267 machines failed (2.67%), so the classes are heavily imbalanced.
- Failure rate by type: L 3.2%, M 2.1%, H 1.0%.

## Methods
1. **Leakage check.** The five failure-mode columns (TWF, HDF, PWF, OSF, RNF) are an exact decomposition of `Machine failure`. A machine failed if and only if at least one flag is set. I excluded them, along with the ID columns. Using them would give a perfect score that says nothing about prediction from sensor readings.
2. **Features.** I used the five sensor readings and Type, plus three engineered features based on how these failure types work:
   - temperature difference (process minus air),
   - mechanical power (torque × rotational speed in rad/s),
   - strain (tool wear × torque).
3. **Validation.** I held out a stratified 25% test set and did 5-fold stratified cross-validation on the remaining 75%. I compared logistic regression, random forest and gradient boosting, scored with ROC-AUC and average precision (PR-AUC). Accuracy would be misleading here, since predicting "no failure" every time scores 97.3%.
4. **Importance.** I used permutation importance on the test set, plus the models' built-in importances.

## Results

**Model comparison (cross-validated):**

| Model | Features | ROC-AUC | Avg. precision |
|---|---|---|---|
| Logistic regression | raw | 0.852 | 0.435 |
| Logistic regression | engineered | 0.866 | 0.430 |
| Random forest | raw | 0.945 | 0.700 |
| Random forest | engineered | 0.949 | 0.793 |
| Gradient boosting | raw | 0.950 | 0.675 |
| Gradient boosting | engineered | 0.957 | 0.756 |

Failures are driven by thresholds and non-linear interactions, which is why the linear model does poorly. Engineered features help the tree models, especially average precision. Random forest scored slightly higher than gradient boosting in cross-validation, but the gap is small. I used gradient boosting for the held-out evaluation.

**Held-out test set (2,500 machines, 67 failures):**
- ROC-AUC is 0.965 and average precision is 0.829. The bootstrap 95% interval for average precision is 0.74 to 0.91.
- At a 0.5 threshold, the model caught 54 of 67 failures (recall 0.81). It raised 2 false alarms among 2,433 healthy machines, so precision is 0.96 and F1 is 0.88.
- Using a threshold tuned on the training data (0.76) changed little: recall 0.78, precision 0.96.
- Predicted probabilities are well calibrated overall (Brier score 0.006).

**Which factors matter most:**
1. **Strain (wear × torque) and power (torque × speed)** dominate. Each accounts for roughly 35 to 45% of the model's importance, and together they carry most of the predictive power.
2. **Type** comes next: H is safest and L is riskiest.
3. **Temperature difference, tool wear and rotational speed** each contribute a little.
4. **Air and process temperature on their own** add essentially nothing.

**What the data show about failure behavior:**
- **Power failures:** all 86 machines with power below about 3,500 W or above about 9,000 W failed (100%).
- **Overstrain:** wear × torque above about 11,000 (type L), 12,000 (M) or 13,000 (H) failed every time (129 machines).
- **Heat dissipation:** a temperature difference under about 8.6 K combined with speed under 1,380 rpm failed every time (11 machines).
- **Tool wear:** failures concentrate at 200 minutes or more. Only 9% of machines in that range fail, so wear alone is a weak predictor.

These simple threshold rules alone flag 213 machines, all failures. They cover about 80% of all failures with 100% precision, so the model is essentially rediscovering them.

## How reliable is it?
- **Strengths:** discrimination is excellent, false alarms are very rare, and the probabilities are well calibrated. Results are consistent across cross-validation and the held-out set.
- **Limits:**
  - There are only 67 test failures, so the metrics are noisy. The recall estimate has a wide uncertainty band.
  - Roughly 54 of the 267 failures are tool-wear and random failures. Tool-wear failures happen at some point after about 200 minutes of wear, and random failures (13 machines) have no detectable signal. These set a ceiling of about 80% recall for any model using these inputs.
  - The data are labeled simulated, so real-world performance could differ.

## Conclusions
- Machine failure here is mostly deterministic and physical: abnormal power, high strain and poor heat dissipation. Tree-based models capture that, and linear models do not.
- For maintenance, the practical signals are torque × speed outside the normal band, wear × torque near its limit (lower for L-type machines), and a small temperature gap at low speed.
- Tool-wear failures are the main avoidable miss. A scheduled tool replacement before about 200 minutes of wear is the best lever. Random failures can't be predicted from these readings.
- In production, the threshold could be set to favor recall (catching more failures) if downtime costs more than inspections.

I can write this up as a report (Word or PDF) or share the full script, if you'd like.
