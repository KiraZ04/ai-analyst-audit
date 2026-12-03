# Breast tumor classification: analysis report

## Data and assumptions
- The file has 569 samples and 30 numeric features, with no missing values and no duplicate IDs.
- `target` is coded 0/1, not as text. The class counts are 212 vs 357, which matches the standard Wisconsin dataset where **0 = malignant and 1 = benign**. I used that coding, so please check it against your data description. Class balance is 37% malignant and 63% benign.

## Methods
1. **Univariate comparison:** for each feature, I compared malignant and benign with Welch's t-test and Cohen's d (standardized difference). I also computed the single-feature AUC, meaning how well that feature alone ranks malignant above benign (0.5 is chance, 1.0 is perfect).
2. **Prediction:** I fit logistic regression (standardized features) and a random forest (300 trees). I evaluated them two ways:
   - 5-fold stratified cross-validation on all data.
   - A stratified 75/25 train/test split (143 test samples).
3. **Importance:** I looked at random-forest importances and logistic coefficients, and at smaller models using only a few features.

## Which measurements distinguish the classes best

| Feature | Mean (malignant) | Mean (benign) | Cohen's d | Single-feature AUC |
|---|---|---|---|---|
| worst perimeter | 141.4 | 87.0 | 2.37 | 0.975 |
| worst radius | 21.1 | 13.4 | 2.32 | 0.970 |
| worst area | 1422 | 559 | 1.97 | 0.970 |
| worst concave points | 0.182 | 0.074 | 2.60 | 0.967 |
| mean concave points | 0.088 | 0.026 | 2.33 | 0.964 |
| mean perimeter | 115.4 | 78.1 | 2.12 | 0.947 |
| mean concavity | 0.161 | 0.046 | 1.87 | 0.938 |

- **Size and shape irregularity separate the classes best.** Radius, perimeter and area (especially the "worst" values) and the concavity and concave-points measures are all much larger in malignant nuclei. Concave points (the number of indentations in the nucleus outline) stands out most by effect size.
- **"Worst" values are slightly stronger than "mean" values.** The largest nucleus in a sample is more informative than the average one.
- **Weak or no signal:** texture error, mean fractal dimension, symmetry error and smoothness error all have AUC around 0.51–0.55 and are not significant. Fractal dimension error is only marginal (p = 0.04).
- **Significance:** 26 of 30 features differ at p < 0.05, and 25 survive a Bonferroni correction (p < 0.05/30). With n = 569, significance is easy to reach, so effect sizes and AUC are more informative than p-values here.
- **Redundancy:** radius, perimeter and area are almost the same measurement (correlations of about 0.99). The "top 10" list is therefore really about 3–4 independent signals: nucleus size, concavity and concave points, and to a lesser degree compactness.

## How well can a model predict class?

| Model | CV accuracy | CV AUC | Test accuracy | Test AUC |
|---|---|---|---|---|
| Logistic regression | 0.979 | 0.995 | 0.965 | 0.997 |
| Random forest | 0.958 | 0.991 | 0.944 | 0.990 |

On the held-out test set, logistic regression misclassified 5 of 143 samples. It caught 49 of 53 malignant tumors (recall 0.925) and missed 4, while only 1 benign tumor was flagged as malignant. The random forest caught 46 of 53 malignant tumors and missed 7.

Simpler models still do well:
- One feature (worst radius, perimeter or concave points) gives about 91–92% accuracy by cross-validation.
- Three features (worst perimeter, worst concave points, mean concave points) give about 94%.
- The random forest ranks worst perimeter, worst concave points, worst radius, worst area and mean concave points as its most important features, which agrees with the univariate results.

## Conclusions
1. Malignant nuclei are larger and more irregular, with more indentations in the outline. These differences are large and consistent across many features.
2. A plain, interpretable logistic regression predicts class with about 96–98% accuracy and an AUC near 0.99. A more complex random forest did not beat it.
3. Using only a few size and concavity features already gets most of that performance.

## Caveats
- The 5 test errors came from a single split, so the estimates are noisy. The cross-validation figure (about 98%) is more stable, but both come from one dataset and are probably somewhat optimistic about new data.
- The "worst" features are computed from the same nuclei as the "mean" ones, so the features are not independent, and the coefficients of individual correlated features should not be interpreted separately.
- In a medical setting, missed malignant tumors (false negatives) cost more than false alarms. I used the default 0.5 threshold, and lowering it would trade a few more false positives for higher recall.
- These are measurements from imaged samples that are already known to be tumors. The results show that the features discriminate well, not that this model is ready for clinical use without external validation.
