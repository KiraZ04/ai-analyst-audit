# Breast tumor classification: analysis report

## Data and assumptions

The file has 569 samples, 30 numeric features, no missing values and no duplicate IDs. `target` is coded 0/1 rather than with labels. I treated **0 (n = 212) as malignant** and **1 (n = 357) as benign**, which matches the standard Wisconsin breast cancer dataset (37% malignant). Please check this against your data dictionary. If the coding is reversed, the conclusions hold but the class names swap.

## Methods

1. **Univariate screening.** For each feature I computed the means by class, Cohen's d, the single-feature ROC AUC (how well that feature alone ranks malignant above benign), and a Mann-Whitney U test with Bonferroni correction for 30 tests.
2. **Redundancy check.** I looked at pairwise correlations, since size features are geometrically linked.
3. **Prediction.** I compared three models using stratified 10-fold cross-validation, with scaling done inside each fold so there is no leakage:
   - logistic regression
   - RBF-kernel SVM
   - random forest
4. **Independent check.** I ran a stratified 75/25 hold-out split with logistic regression.
5. **Importance.** I looked at random-forest permutation importance, L1-regularized logistic regression, and small feature subsets.

## Which measurements separate the classes?

| Feature | Malignant mean | Benign mean | Single-feature AUC |
|---|---|---|---|
| worst perimeter | 141.4 | 87.0 | 0.976 |
| worst radius | 21.1 | 13.4 | 0.970 |
| worst area | 1422 | 559 | 0.970 |
| worst concave points | 0.182 | 0.074 | 0.967 |
| mean concave points | 0.088 | 0.026 | 0.964 |
| mean perimeter | 115.4 | 78.1 | 0.947 |
| mean concavity | 0.161 | 0.046 | 0.938 |

- **Size and concavity separate the classes best.** Malignant nuclei are larger (radius, perimeter, area) and have more concave contour indentations (concavity, concave points). The "worst" (largest) values separate slightly better than the means.
- **Concave points has the largest effect size** (Cohen's d ≈ 2.6 for the worst value). The size measures have higher AUC but lower d.
- **Weak or no signal:** texture error, smoothness error, symmetry error and mean fractal dimension are not significant after correction. Fractal dimension, smoothness and symmetry are only weakly informative overall.
- **Many features differ significantly.** 26 of 30 remain significant after Bonferroni correction, so significance alone does not identify the best features. Effect size and AUC are more informative.
- **Heavy redundancy.** Radius, perimeter and area (mean and worst) correlate at 0.96–0.998, and there are 15 feature pairs above r = 0.95. They are essentially one "nucleus size" signal measured several ways, so they should not be counted as independent evidence.

## How well can a model predict the class?

| Model (10-fold CV) | Accuracy | AUC | Sensitivity (malignant) | Precision |
|---|---|---|---|---|
| Logistic regression | 97.9% ± 1.5 | 0.996 | 96.7% | 97.7% |
| SVM (RBF) | 97.7% ± 0.8 | 0.996 | 96.2% | 97.8% |
| Random forest | 96.1% ± 2.1 | 0.989 | 93.4% | 96.3% |

- **Logistic regression errors.** Its cross-validated confusion matrix has 5 benign tumors flagged as malignant and 7 malignant tumors missed, out of 569. That is a specificity of about 98.6% and a sensitivity of about 96.7%.
- **Hold-out check.** On the 143 held-out samples, logistic regression reached 96.5% accuracy and AUC 0.996, with 92% sensitivity and 99% specificity. That is 4 missed malignant cases out of 53, so the sensitivity estimate is noisy.
- **Simple models are enough.** The linear model matches or beats the SVM and the random forest, which suggests the classes are close to linearly separable in this feature space.
- **A few features carry most of the signal.** Worst perimeter alone gives about 92% accuracy. Worst radius, worst concave points and worst texture together reach 96.1% accuracy (AUC 0.992). Adding worst area and worst smoothness gives 96.8%. The full 30-feature model adds only about one more point.
- **Importance rankings agree.** Random-forest permutation importance, L1 logistic regression and the univariate ranking all favor worst concave points, worst perimeter/radius/area and worst texture. Texture adds information beyond size and shape.

## Conclusions

- Malignant nuclei are larger, with more irregular contours (more and deeper concavities). Nuclear size and concavity are the main discriminators, and texture adds some independent information.
- Because of the redundancy, the number of significant features overstates how much independent information there is. A compact model with 3–5 features performs almost as well as the full one.
- Classification accuracy is high, about 97–98% with an AUC near 0.996, and a regularized logistic regression is the best choice. It is also the most interpretable model.

## Caveats

- **Sensitivity matters most.** In a screening context, missing a malignancy (about 3–4% of malignant cases here) costs far more than a false alarm. The decision threshold could be lowered to raise sensitivity, at the cost of more false positives. I used the default 0.5 threshold.
- **Single dataset.** I validated by cross-validation and one hold-out split, with no external dataset. Performance on other scanners, labs or patient populations may be lower. Samples may also share patients, which would inflate the estimates. I can't tell from `patient_id` alone.
- **Association only.** These measurements are image-derived. The analysis shows they predict the label, not that they cause malignancy.
- **Not a diagnostic tool.** This is an analytical result, not a clinical one.
- **Feature selection.** I chose the small subsets after seeing the univariate ranking. Doing that on the whole dataset can bias their scores slightly upward, so treat their numbers as approximate.

I can also produce plots (ROC curves, class distributions, correlation heatmap), a threshold analysis for a target 
sensitivity, or a reproducible script or notebook.

