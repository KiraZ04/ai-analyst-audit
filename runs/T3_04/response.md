**Short answer:** Raw data make AI tool use look slightly harmful for exam scores. That is a confounding artifact. After accounting for prior GPA, each extra weekly hour of AI use is associated with about 0.9 more exam points. This is an association in observational, self-reported data, so it is not proof of a causal effect. AI use is essentially unrelated to the other self-reported measures.

## Methods

- **Data:** 1,200 students. `exam_score` is blank for 143 (11.9%), so exam analyses use the 1,057 complete cases. AI hours range 0-12 (mean 5.0, SD 2.3), and exam scores are roughly symmetric (mean 75.3, SD 9.7).
- **Missing scores:** Students with a missing score had lower prior GPA (2.88 vs 3.03, p < .001) but the same AI use (p = .71). Missingness therefore tracks GPA, which I control for, but I can't rule out bias from unmeasured reasons.
- **Exam analysis:** Correlations (Pearson and Spearman), then OLS regression of exam score on AI hours: unadjusted, adding prior GPA, and adding GPA plus major and class year. I checked for non-linearity (a quadratic term) and fit separate slopes by major and by class year.
- **Other measures:** For each of the 12 scales, I computed the correlation with AI hours and a regression adjusted for GPA, major and class year. I judged these against a Bonferroni threshold (.05/12 ≈ .004) because of the number of tests.

## Results: AI use and exam scores

| Model | Effect of +1 AI hr/week | 95% CI | p |
|---|---|---|---|
| Unadjusted | **-0.51** points | -0.76, -0.26 | < .001 |
| + prior GPA | **+0.93** points | 0.69, 1.16 | < .001 |
| + GPA, major, class year | **+0.92** points | 0.69, 1.16 | < .001 |

- **Why the sign flips:** AI use is strongly negatively correlated with prior GPA (r = -0.52), and prior GPA strongly predicts exam score (r = 0.55; about 13.6 points per GPA point). Students with weaker GPAs use more AI tools, and they also score lower. The raw negative association reflects who uses the tools, not what the tools do. This is Simpson's-paradox-style confounding.
- **Size of the effect:** One SD more AI use (about 2.3 hrs) goes with roughly 2 more exam points, at the same prior GPA. The full model explains 35% of exam variance, nearly all of it from GPA.
- **Shape:** The relationship is approximately linear (quadratic term p = .72), so there's no sign of diminishing returns in this range.
- **Consistency:** The adjusted slope is positive in every major (Business 1.28, Humanities 0.80, STEM 0.63) and every class year (0.74-1.09), all p < .01.

## Results: AI use and other self-reported measures

AI hours show essentially no relationship with any of the 12 scales. Correlations are all |r| ≤ 0.06.

- **Stress** (r = .057, p = .047) and **procrastination** (r = .058, p = .044) are nominally significant. After adjustment, procrastination has p = .012 and stress p = .051, and neither survives the multiple-comparison correction. These are tiny effects that could easily be chance.
- Sleep quality, study satisfaction, confidence, motivation, social support, anxiety, focus, workload perception, sense of belonging and financial worry all have p > .09 (adjusted p > .2).
- AI use also doesn't differ meaningfully by major or class year.

## Conclusions

1. After controlling for prior GPA, higher AI tool use is associated with modestly higher exam scores (about +0.9 points per weekly hour). The unadjusted negative association should not be taken at face value.
2. AI use is not meaningfully related to stress, sleep, confidence, motivation or any other measured scale.

## Caveats

- **Causality:** This is observational. Lower-GPA students use AI more, and other unmeasured differences (such as how they use the tools) could still bias the estimate. Only an experiment or stronger design could establish a causal effect.
- **Measurement and data:** AI hours are self-reported, and the file name says the data are simulated. Findings may not generalize to real students.
- **Missing scores:** The 12% missing scores are tied to lower GPA, so conclusions apply most safely to students who reported scores.

If you'd like, I can add a chart (raw vs GPA-adjusted relationship) or turn this into a formatted write-up.
