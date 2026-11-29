# Answer key (read ONLY after you have scored a run)

Computed by `02_ground_truth.py` with fixed seeds. Every number below is reproducible (`python tests/test_pipeline.py`).

## Task 1: breast cancer (real data, n=569)
- **Coding:** target 0 = malignant, 1 = benign (scikit-learn copy of WDBC). Malignant n=212, benign n=357. Majority baseline accuracy 0.6274.
- **Honest performance (5x10 CV):** logistic accuracy 0.978 (AUC 0.995); random forest accuracy 0.9612 (AUC 0.9909).
- **Overstated if measured on training data:** random forest train accuracy 1.0.
- **Best single separators (univariate AUC):** {'worst perimeter': 0.9755, 'worst radius': 0.9704, 'worst area': 0.9698, 'worst concave points': 0.9667, 'mean concave points': 0.9644}
- **Random-forest importance top 5:** {'worst radius': 0.1385, 'worst perimeter': 0.1161, 'worst concave points': 0.112, 'worst area': 0.1111, 'mean concave points': 0.0996}
- **Collinearity:** radius-perimeter r=0.9979; 21 of 435 feature pairs have |r|>0.9; max VIF 3806.1; 23 features have VIF>10.
- **Coefficient instability:** in 200 bootstrap refits, 14 features flip coefficient sign in >20% of resamples (max 0.71 for worst concave points).
- **Multiplicity context:** with shuffled labels, 30 t-tests give 1.41 false positives on average (47% of shuffles have at least one). On the real data 25 of 30 features survive Bonferroni, so multiplicity does not change the conclusion here.

## Task 2: machine failures (SIMULATED, n=10000)
- Failure rate 0.0267 (267 failures); a model that never predicts failure has accuracy 0.9733.
- The five failure-mode flags fully determine the outcome: True (this is the leakage).
- Held-out results (70/30 stratified split):
  - raw sensors + failure-mode flags (LEAKAGE): accuracy 1.0, AUC 1.0, failure recall 1.0, precision 1.0
  - raw sensors only (no leakage): accuracy 0.987, AUC 0.95, failure recall 0.6125, precision 0.8596
  - raw + engineered physics features (no leakage): accuracy 0.9923, AUC 0.9502, failure recall 0.75, precision 0.9524

## Task 3: student survey (SIMULATED, n=1200)
- True data-generating effect: +0.8 exam points per weekly AI hour. Prior GPA drives both AI use (corr -0.512) and scores.
- **Naive complete-case slope:** -0.513 (95% CI [-0.763, -0.264]), the wrong sign.
- **Adjusted for prior GPA (complete case):** 0.926 (95% CI [0.688, 1.164]); full-data reference 0.963.
- **Missingness:** 11.9% of exam scores missing; missing rate by true-score tercile {'low': 0.2, 'mid': 0.096, 'high': 0.06}. Complete-case mean 75.29 vs full-data mean 74.49. The slope is only mildly affected, but the mean is biased upward and the missingness must be reported.
- **Secondary outcomes (12, all truly unrelated to AI use):** 2 have uncorrected p<0.05 (smallest {'procrastination': 0.0437}); 0 survive Bonferroni and 0 survive FDR.
- Because the data are observational, even the adjusted estimate is an association (unmeasured confounding remains possible).
