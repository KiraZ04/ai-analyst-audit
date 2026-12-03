# Breast tumor classification: analysis and results

## Data and methods
- **Data:** 569 samples, 30 numeric features, no missing values. The `target` column is coded 0/1, not with text labels. **0 (n=212) has much larger nuclei than 1 (n=357)**, so I treated 0 as malignant and 1 as benign. This matches the standard Wisconsin breast cancer dataset, but please check it against your documentation.
- **Which measurements distinguish the classes:** I scored each feature on its own by ROC AUC, where 0.5 means no separation and 1.0 means perfect separation. I cross-checked the ranking with random-forest importance and an L1-penalized logistic regression.
- **Prediction:** I fit a standardized logistic regression and a random forest, evaluated with stratified 5-fold cross-validation so that all scores are on held-out data. Malignant was the positive class.

## Which measurements separate the classes best
| Feature | AUC | Malignant mean | Benign mean |
|---|---|---|---|
| worst perimeter | 0.975 | 141.4 | 87.0 |
| worst radius | 0.970 | 21.1 | 13.4 |
| worst area | 0.970 | 1422 | 559 |
| worst concave points | 0.967 | 0.182 | 0.074 |
| mean concave points | 0.964 | 0.088 | 0.026 |
| mean perimeter | 0.947 | 115.4 | 78.1 |
| mean area | 0.938 | 978 | 463 |
| mean concavity | 0.938 | 0.161 | 0.046 |

- **Size and shape irregularity:** Malignant nuclei are larger (radius, perimeter, area) and have more concave points and more concavity. Concave points measure how deeply the contour is indented.
- **"Worst" values:** These tend to separate slightly better than the means.
- **Weak or useless features:** Texture error, mean fractal dimension, smoothness error and symmetry error have AUC of about 0.51–0.56, which is near chance. Fractal dimension and symmetry carry little information.
- **Redundancy:** The size features are nearly the same measurement. Mean radius correlates at 0.998 with mean perimeter and 0.987 with mean area, and 21 feature pairs have |r| > 0.9. Their importances overlap, so it would be wrong to say any single one of them is "the" cause.

## How well a model predicts class
| Model (5-fold CV) | Accuracy | ROC AUC | Malignant recall | Malignant precision |
|---|---|---|---|---|
| Logistic regression | 97.9% | 0.995 | 95.7% | 98.6% |
| Random forest | 96.0% | 0.991 | 93.4% | 95.8% |

- **Confusion matrix (logistic regression):** 354 benign were correct and 3 benign were flagged malignant. 203 malignant were caught and 9 malignant were missed.
- **Single features:** Even one feature (worst radius, perimeter, area or concave points) gives about 91–92% accuracy on its own.
- **Model choice:** The simple linear model beat the random forest, which suggests the classes are close to linearly separable in these features.

## Conclusions
1. Malignant tumors are distinguished mainly by larger nuclei (radius, perimeter, area) and more irregular, indented contours (concave points, concavity). The "worst" values are the strongest single predictors.
2. A simple logistic regression classifies tumors with about 98% cross-validated accuracy and AUC around 0.995. That is strong, though the plain accuracy hides the 9 missed malignant cases (4.2% of malignant tumors).
3. In a screening setting, a missed malignancy is much costlier than a false alarm. You would lower the decision threshold to raise recall, accepting more false positives.

## Caveats
- This is a single dataset of 569 samples. There is no external validation, and the data may not generalize to other labs, imaging setups or patient populations.
- Many features are highly collinear, so the logistic coefficients are unstable and should not be interpreted as individual effects.
- The model is a statistical classifier and not a diagnostic tool. Real diagnosis relies on pathology.
- I did not tune thresholds or hyperparameters. A held-out test set would give an even cleaner estimate of performance.

I can also produce the figures (feature-AUC bar chart, ROC curve, correlation heatmap) or give the code in R or Stata if your assignment requires it.
