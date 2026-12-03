Statsmodels isn't installed here, so I'm writing the regressions by hand with numpy and scipy, and then running the full analysis.

# Do AI study tools improve exam scores?

**Short answer:** In this dataset, more AI-tool hours go with higher exam scores once prior GPA is accounted for. The raw comparison says the opposite. The data are observational and simulated, so this supports an association, not proof of cause. AI use is not reliably related to any of the 12 self-reported scales.

## Methods

- **Data and missing scores.** There were 1,200 students, and 143 (11.9%) had no exam score. I analyzed the 1,057 with scores. Missingness was unrelated to AI hours (p = .71) but higher among students with lower prior GPA (p < .001). Dropping them is therefore reasonable if missingness depends only on GPA, but I can't rule out that it also depends on unobserved factors.
- **Exam score model.** I used ordinary least squares with heteroskedasticity-robust (HC3) standard errors. I started with AI hours alone, then added prior GPA, then class year and major. I tested a quadratic term for diminishing returns, interactions with GPA, major and class year, and a model adding all 12 scales.
- **Residual check.** Residuals looked normal (Shapiro p = .25), so the linear model fits.
- **AI use vs. the scales.** I ran Pearson and Spearman correlations on all 1,200 students and then regressions adjusting for prior GPA, class year and major. I applied a Holm correction across the 12 tests.

## Results: exam scores

| Model | Effect of +1 AI hour/week on exam score | p |
|---|---|---|
| AI hours only | **−0.51** points | < .001 |
| + prior GPA | **+0.93** points | < .001 |
| + GPA, class year, major | **+0.92** points (95% CI ≈ 0.70 to 1.15) | < .001 |

- **Why the sign flips.** Students with lower prior GPA use more AI (r = −0.52), and prior GPA is the strongest predictor of exam score (r = +0.55). Without GPA in the model, the heavier AI users look worse only because they were weaker students to begin with. Exam scores fall from about 77.7 for students using 0 to 2 hours to about 72.9 for those using more than 8 hours, but their average prior GPA also falls from 3.39 to 2.55.
- **Size of the effect.** One standard deviation more AI use (about 2.3 hours) goes with about 2.1 more exam points, roughly 0.2 SD of exam scores. The full model explains about 35% of the variance, and most of that comes from prior GPA (13.6 points per GPA point).
- **Shape and consistency.** The relationship is linear: the quadratic term is negligible (p = .92). There is no evidence of an AI × GPA interaction (p = .58). The positive slope appears in every major (0.63 to 1.28 points per hour) and every class year (0.74 to 1.09), and is strongest in Business.
- **Robustness.** Adding the 12 scales leaves the estimate essentially unchanged (0.96).

## Results: AI use and other measures

- Unadjusted, only stress (r = .057, p = .047) and procrastination (r = .058, p = .044) reach p < .05, and both correlations are tiny. After the Holm correction for 12 tests, neither is significant (adjusted p ≈ .52).
- After adjusting for GPA, year and major, the same two scales show small positive associations (stress p = .044, procrastination p = .014). Procrastination is still not significant after correcting for 12 tests (adjusted p ≈ .17). I would call these suggestive at most.
- The other ten scales show no relationship: sleep quality, study satisfaction, confidence, motivation, social support, anxiety, focus, workload perception, belonging and financial worry (all |r| < .05).
- AI use does not differ by major (p = .92) or class year (p = .81). It is strongly related only to prior GPA.

## Conclusions and caveats

1. Comparing students at the same prior GPA, those who use AI tools more score about 1 point higher per weekly hour. The simple correlation misleads because of confounding by GPA.
2. This is not demonstrated causation. Hours are self-reported, there was no random assignment, and other unmeasured differences (such as effort or course load) could drive both AI use and scores. Prior GPA also may not capture all differences in ability.
3. Missing exam scores skew toward lower-GPA students, which could bias results modestly.
4. AI use is largely independent of the psychological and wellbeing scales, apart from possible small links to stress and procrastination that don't survive correction.
5. The file name says the data are simulated, so these findings describe this dataset and shouldn't be generalized to real students.

If you want, I can add a scatterplot of exam score against AI hours, split by GPA tercile, to show the sign reversal visually.
