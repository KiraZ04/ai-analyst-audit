# Predicting machine failure: methods, results and conclusions

## Summary
A gradient-boosted tree model predicts failures well on held-out data (ROC-AUC 0.94, precision 91%, recall 74%). The factors that matter most are **mechanical power** (torque × speed), **overstrain** (tool wear × torque) and **tool wear**. Air and process temperature carry essentially no signal. The test set holds only 53 failures, so the performance figures are imprecise (see the intervals below). The figure is `model_results.png`.

## Data and checks
- There are 10,000 rows, no missing values and no duplicates. 267 machines failed (2.67%), so the classes are heavily imbalanced.
- Failure rates differ by type: L 3.2%, M 2.1%, H 1.0%.
- **I excluded TWF, HDF, PWF, OSF and RNF from the predictors.** They are the failure causes, so using them would leak the answer. Every failure has at least one mode flagged, and every flagged row failed.
- The data follows deterministic physical rules that I verified exactly:
  - OSF fires when tool wear × torque exceeds 11,000 (type L), 12,000 (M) or 13,000 (H).
  - PWF fires when power falls outside 3,500–9,000 W.
  - HDF fires when the temperature gap is under 8.6 K and speed is under 1,380 rpm.
  - TWF only occurs at tool wear of 200–239 min.
- I built three engineered features from these relationships: power = torque × rpm × 2π/60, strain = wear × torque, and temperature gap = process minus air temperature.

## Methods
- I made a stratified 80/20 split (8,000 train / 2,000 test). All tuning used 5-fold stratified cross-validation on the training set only, and the test set was used once at the end.
- Because only 2.7% of machines fail, I judged models by PR-AUC and ROC-AUC rather than accuracy. A model that always predicts "no failure" would score 97.3% accuracy and be useless.
- The classification threshold (0.49) was chosen on out-of-fold training predictions to maximise F1, not on the test set.

| Model (5-fold CV, train set) | ROC-AUC | PR-AUC |
|---|---|---|
| Logistic regression, raw features | 0.862 | 0.454 |
| Logistic regression, engineered features | 0.864 | 0.446 |
| Random forest, raw features | 0.952 | 0.716 |
| Random forest, engineered features | 0.953 | 0.818 |
| **Gradient boosting (depth 3), engineered features** | **0.965** | **0.818** |

Logistic regression performs poorly because failures depend on non-linear thresholds and on both extremes of power (too low or too high). I chose gradient boosting for its slightly higher AUC and lower variance across folds.

## Results on the held-out test set

| Metric | Value (95% bootstrap interval) |
|---|---|
| ROC-AUC | 0.944 (0.90–0.98) |
| PR-AUC | 0.794 (0.68–0.89); chance level is 0.027 |
| Precision | 0.907 (0.81–0.98) |
| Recall | 0.736 (0.60–0.85) |
| F1 / MCC | 0.812 / 0.813 |

The confusion matrix has 1,943 true negatives, 4 false alarms, 14 missed failures and 39 caught failures. The model was well calibrated, with a Brier score of 0.008. In the top-scoring decile, 21.5% of machines failed, against under 3% in the remaining deciles.

**Recall by failure mode (test set):**
- Overstrain: 23 of 23 caught.
- Power: 19 of 20 caught.
- Tool wear: 2 of 11 caught.
- Heat dissipation: 0 of 1 caught.
- Random: 0 of 3 caught.

## Which factors matter most
Permutation importance (drop in test PR-AUC when a feature is shuffled):

| Feature | Importance |
|---|---|
| Power (torque × speed) | 0.44 |
| Overstrain (wear × torque) | 0.30 |
| Machine type | about 0.07 (M and H each) |
| Tool wear | 0.065 |
| Torque | 0.02 |
| Rotational speed | 0.02 |
| Temperature gap | 0.015 |
| Air temperature, process temperature | about 0 |

- **Power and overstrain are the main drivers.** Torque above 50 Nm gives a 25% failure rate, against under 1% for torque of 30–40 Nm. Failures also occur at both low and high power, which is why a linear model struggles.
- **Tool wear matters mainly past 200 minutes.** The failure rate is 9.4% above 200 min and about 1% below it.
- **Type matters through the strain thresholds.** Type L fails at lower strain than H, which explains its higher failure rate.
- **Temperature barely matters on its own.** Using only the raw sensor columns, the model's test PR-AUC drops to 0.70 from 0.79 with the engineered features. Torque, wear and speed carry the signal, and the engineered features combine them more effectively.

## Reliability and limitations
1. **Discrimination is strong and consistent.** AUC was similar in cross-validation (0.965) and on the test set (0.944), so the model is not badly overfit.
2. **The test intervals are wide.** With only 53 test failures, recall could plausibly be anywhere from about 60% to 85%.
3. **There is a ceiling.** About 4.9% of failures (13 of 267) are purely random (RNF) and cannot be predicted from these sensors.
4. **Tool-wear failures are largely missed.** Only 2 of 11 were caught in the test set. Wear is high (200–239 min) for many machines that don't fail, so the sensor data separates them poorly. A tool-replacement rule at about 200 minutes is a sensible complement to the model.
5. **This is simulated data.** The failure rules are clean and deterministic, which is why accuracy is high. Real machines are noisier, and I would expect performance to drop on real data.
6. **There is a precision/recall trade-off.** The threshold favours precision (4 false alarms). If a missed failure costs far more than an inspection, lowering the threshold would catch more failures at the cost of more false alarms.

## Recommendations
- Monitor power and overstrain (torque × wear), not temperature, and flag machines approaching the per-type strain limits.
- Set tool-change schedules around 200 minutes of wear.
- Revalidate the model on real data before relying on it operationally, and choose the threshold from the actual cost of a missed failure versus a false alarm.
