The numbers are in. A plotting call failed on a matplotlib version difference, so I'm fixing that to produce the figure.

## Analysis of the breast tumor data (n = 569)

Malignant tumors are well separated from benign ones, mainly by nucleus size and by how irregular the nucleus outline is. A logistic regression on all 30 measurements classifies about 97–98% of tumors correctly. The figures are in `breast_cancer_figures.png`.

### Data and methods
- **Data:** 569 samples, 30 numeric measurements, no missing values and no duplicate rows. `target` is coded 0/1 with no key. I treated **0 = malignant (212)** and **1 = benign (357)**, which matches the standard Wisconsin dataset's class counts. The malignant group also has much larger nuclei, which supports this coding. Below I report the malignant class as the "positive" one.
- **Single measurements:** for each of the 30 I computed Cohen's d (standardized mean difference) and the single-variable AUC. I also ran Mann-Whitney tests with a Bonferroni correction for 30 comparisons.
- **Models:** I compared logistic regression with standardized inputs, a random forest, a depth-3 decision tree, and a 3-feature logistic regression. I scored them with 5-fold stratified cross-validation repeated 10 times, and checked them on a separate stratified 25% hold-out set (143 tumors).

### Which measurements distinguish the classes best
| Measurement | Single-variable AUC | Cohen's d |
|---|---|---|
| worst perimeter | 0.976 | 2.37 |
| worst radius | 0.970 | 2.32 |
| worst area | 0.970 | 1.97 |
| worst concave points | 0.967 | 2.60 |
| mean concave points | 0.964 | 2.33 |
| mean perimeter / area / radius / concavity | 0.94–0.95 | 1.9–2.1 |

- **Size:** radius, perimeter and area are larger in malignant tumors. These three are almost the same variable (mean radius vs. perimeter r = 0.998, vs. area r = 0.987). Treat them as one signal, not three.
- **Shape irregularity:** concave points and concavity are much higher in malignant nuclei. Worst concave points has the largest effect size of all 30 (d = 2.6). It is also less correlated with size, so it adds independent information.
- **Worst vs. mean vs. error:** the "worst" values are the most informative (average AUC 0.86), then "mean" (0.83), then "error" (0.72). Only size-type error terms such as area error (AUC 0.93) are strong.
- **Weak measurements:** mean fractal dimension, texture error and smoothness error do not differ between classes. Symmetry error is not significant after Bonferroni correction. In all, 26 of the 30 measurements differ significantly after correction.
- **Collinearity:** 21 pairs of measurements correlate above 0.9, so many features are redundant.

### How well a model predicts the class
| Model | CV accuracy | CV AUC | CV sensitivity (malignant) |
|---|---|---|---|
| Logistic regression, all 30 | **0.976** | 0.995 | 0.956 |
| Random forest | 0.959 | 0.991 | 0.933 |
| Logistic regression, 3 features* | 0.940 | 0.987 | 0.904 |
| Decision tree (depth 3) | 0.925 | 0.934 | 0.891 |

*worst concave points, worst perimeter, mean concave points.

- **Hold-out test set:** logistic regression got 96.5% accuracy (AUC 0.996), with 49 of 53 malignant and 89 of 90 benign correct. Random forest got 97.2% (AUC 0.997), with 49 of 53 malignant and 90 of 90 benign correct.
- **Cross-validated errors (logistic regression):** 9 malignant tumors were called benign and 3 benign tumors were called malignant, out of 569.
- **Variable importance:** random forest importance and permutation importance on the test set agree with the univariate results. Worst perimeter, worst radius, worst concave points, worst area and mean concave points lead.
- **Logistic coefficients:** the largest coefficients (for example worst texture and radius error) don't match the univariate ranking. This is because the predictors are so collinear. Use the univariate results and the forest importances to say which measurements matter, not the individual coefficients.

### Conclusions
1. Malignant nuclei are larger and have more irregular outlines (more and deeper concave points). Texture, smoothness and symmetry help only a little, and fractal dimension adds almost nothing.
2. A simple linear model works as well as or better than the random forest here, so the classes are close to linearly separable. Three measurements alone give about 94% accuracy.
3. The weak spot is missed cancers. Roughly 4–7% of malignant tumors were classified as benign in cross-validation, against about 1% of benign tumors called malignant. In a clinical setting you would lower the decision threshold to favor sensitivity, accepting more false alarms.

### Limitations
- These are measurements from images that already contain a tumor, so this shows the measurements are informative, not that the model is a screening tool.
- The hold-out set is small (53 malignant cases), so its accuracy has a margin of a few percentage points. The repeated cross-validation figures are more stable.
- This is one dataset from one source. Performance on other hospitals' images could be lower.
- The 0 = malignant coding is my assumption from the class counts and group means. If your data documentation says otherwise, swap the labels in the sensitivity and specificity statements.
