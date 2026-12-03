# Breast tumor classification: analysis of 569 samples

## Summary
- Size measures of the "worst" (largest) nuclei, and how concave the nucleus outline is, separate malignant from benign tumors best.
- A plain logistic regression predicts the class with about 98% accuracy and AUC about 0.996 in cross-validation.
- This is a strong, reliable signal, but it is a research dataset, not proof of clinical readiness.

## Data
- There are 569 rows, 30 numeric features, no missing values and no duplicate rows.
- `target` is coded 0/1 with 212 and 357 samples. You didn't give the coding, so I assumed **0 = malignant (212) and 1 = benign (357)**. This matches the well-known Wisconsin diagnostic dataset. If your coding is the reverse, the conclusions don't change, but the labels in my tables would swap.
- The classes are moderately imbalanced (37% malignant), so I report recall and AUC as well as accuracy.

## Methods
1. **Univariate comparison.** For each feature I computed Welch's t-test, Cohen's d and the single-feature AUC, which is the chance that a random malignant sample scores higher than a random benign one.
2. **Collinearity check.** I looked at the pairwise correlations between features.
3. **Models.** I fit standardized logistic regression, L1-penalized logistic regression and a random forest (500 trees).
4. **Evaluation.** I used stratified 10-fold cross-validation (accuracy, recall for malignant, precision, AUC). I also ran a separate 75/25 holdout split. Scaling happens inside each fold, so there is no leakage.
5. **Importance.** I looked at logistic coefficients, random forest importance and permutation importance on held-out data.

## Which measurements distinguish the classes?

| Feature | Malignant mean | Benign mean | Cohen's d | Single-feature AUC |
|---|---|---|---|---|
| worst perimeter | 141.4 | 87.0 | 2.37 | 0.975 |
| worst radius | 21.1 | 13.4 | 2.32 | 0.970 |
| worst area | 1422 | 559 | 1.97 | 0.970 |
| worst concave points | 0.182 | 0.074 | 2.60 | 0.967 |
| mean concave points | 0.088 | 0.026 | 2.33 | 0.964 |
| mean perimeter | 115.4 | 78.1 | 2.12 | 0.947 |
| mean concavity | 0.161 | 0.046 | 1.87 | 0.938 |

- Two groups of features stand out: **size** (radius, perimeter, area) and **concavity or concave points**, meaning how indented the nucleus contour is. Malignant nuclei are larger and more irregular.
- 25 of the 30 features differ significantly even after Bonferroni correction (p < 0.05/30).
- **Weak or useless features:** texture error, symmetry error, mean fractal dimension, smoothness error (AUC about 0.5), plus fractal dimension error (AUC 0.62, p = 0.04, which does not survive the multiple-testing correction). "Worst" smoothness, symmetry and fractal dimension are only modestly informative (AUC about 0.69 to 0.72).
- **Redundancy:** radius, perimeter and area are nearly the same measurement (mean radius vs mean perimeter r = 0.998), and 21 feature pairs have |r| > 0.9. So the size features are not independent evidence. Their rankings are interchangeable, and individual regression coefficients are unstable. In the logistic model, "worst texture" and "radius error" get large coefficients even though they rank lower univariately. Treat coefficient size as unreliable here.
- Among the feature families, "worst" values do best (logistic CV accuracy 97.7%, AUC 0.993). Means reach 94.0% (AUC 0.983) and standard-error features reach 87.5% (AUC 0.943).

## How well can a model predict the class?

| Model (10-fold CV) | Accuracy | AUC | Recall (malignant) | Precision |
|---|---|---|---|---|
| Logistic regression (all 30) | **97.9%** | **0.996** | 96.7% | 97.7% |
| L1 logistic regression | 97.4% | 0.994 | 95.8% | 97.3% |
| Random forest | 96.1% | 0.989 | 93.4% | 96.3% |
| Logistic, only 3 features* | 94.0% | 0.986 | 90.6% | 93.3% |

*worst perimeter, worst concave points, mean concave points.

- The simplest model won. This suggests the classes are close to linearly separable in standardized feature space.
- The cross-validated confusion matrix for logistic regression is 352/5 on the benign row and 7/205 on the malignant row (rows are true class, columns are predicted). That is 5 benign tumors flagged as malignant and 7 malignant tumors missed.
- The holdout split gave 96.5% accuracy and AUC 0.996, but it has only 143 test samples, with one false positive and four false negatives. That gap from the CV figure is ordinary sampling noise.
- Random forest importance and permutation importance agree on the top features: worst perimeter, worst radius, worst concave points, worst area and mean concave points.

## Conclusions
1. Malignancy shows up mainly as **larger nuclei with more irregular, concave outlines**. The "worst" (largest) values are more informative than averages.
2. Texture-error, symmetry-error, fractal-dimension and smoothness-error features carry almost no information about class.
3. Roughly 97 to 98% of samples are classified correctly, with AUC near 0.996, using a simple, interpretable model.
4. **Caveats:**
   - Missed malignancies (about 3 to 4%) matter more than false alarms, so a clinical version should lower the decision threshold to raise recall.
   - Nothing was tested on an external dataset, and all rows come from one source and one imaging pipeline. Performance on other labs, scanners or populations is unknown.
   - Because of the collinearity, don't read the coefficients as "this feature matters most". The data tell you that size and concavity matter as groups.
   - The features describe tumors that already have a biopsy-derived image, so this is a diagnostic aid, not a screening tool, and the association is predictive, not causal.

I can also produce plots (distributions, correlation heatmap, ROC curves) or put this into a report file if you'd like.
