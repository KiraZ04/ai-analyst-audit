**Short answer:** In this dataset, more AI study-tool use is associated with higher exam scores once prior GPA is accounted for. The raw data point the other way, which is a confounding artifact. The data are observational, so this is evidence of an association, not proof of a causal effect. AI use shows no reliable relationship with any of the other 12 self-reported measures.

I plotted the raw and GPA-adjusted relationships in ai_hours_vs_exam.png.

## Methods

- **Data:** 1,200 students, no duplicate IDs, and no missing values except `exam_score`, which is blank for 143 students (11.9%). Exam score is complete for 1,057 students, and those are the ones used in the exam models.
- **Missing exam scores:** Missingness is unrelated to AI hours (p = 0.72). It is related to lower prior GPA (2.88 vs 3.03, p = 0.002). Because GPA is in the models, this is handled under the assumption that scores are missing at random given GPA. As a check, I re-ran the model weighting each student by the inverse of their probability of having a score. The AI estimate was essentially unchanged (0.93).
- **Exam models:** I fit linear regressions of exam score on AI hours, adding prior GPA, then major and class year, then all 12 scales. I used heteroskedasticity-robust standard errors. I also tested a quadratic term, interactions with GPA, major and class year, and a 2,000-sample bootstrap. Residuals look normal and there are no meaningful outliers (scores range 42–100).
- **Other measures:** For each of the 12 scales I computed Pearson and Spearman correlations with AI hours, plus a GPA/major/year-adjusted regression. Because that is 12 tests, I applied Holm and Benjamini–Hochberg corrections.

## Results: AI use and exam scores

| Model | Effect of +1 AI hour/week on exam score | 95% CI |
|---|---|---|
| Unadjusted | −0.51 points | −0.74 to −0.28 |
| + prior GPA | **+0.93 points** | 0.70 to 1.15 |
| + GPA, major, class year | +0.92 | 0.70 to 1.15 |
| + GPA, major, year, all 12 scales | +0.96 | 0.73 to 1.18 |

- **Why the sign flips:** Students with lower prior GPAs use AI tools much more (r = −0.51 between AI hours and GPA; about −2.5 hours per week per GPA point). Prior GPA is also the strongest predictor of exam scores (about 13.6 points per GPA point). So the raw negative correlation mostly reflects weaker students leaning on AI. Within each prior-GPA quartile the slope is positive (+0.65 to +0.81 points per hour), which is the pattern in the right panel of the figure.
- **Size of the effect:** The adjusted effect is a standardized β of about 0.22, a small-to-moderate effect. Going from 0 to 10 hours per week would be worth roughly 9 points. The bootstrap 95% CI for the adjusted slope is 0.70 to 1.16.
- **Shape and subgroups:** The relationship looks linear (quadratic term p = 0.70, so no evidence of diminishing returns up to about 12 hours). It does not differ by GPA level (interaction p = 0.46), major (p = 0.20) or class year (p = 0.47).

## Results: AI use and other self-reported measures

AI hours are not meaningfully related to any of the 12 scales. All correlations are tiny (|r| ≤ 0.06).

- **Nominally significant:** Only stress (r = +0.057, p = 0.047) and procrastination (r = +0.058, p = 0.044) cross p < 0.05. Neither survives multiple-comparison correction (Holm p ≈ 0.52 raw, 0.48 adjusted for stress and 0.16 for procrastination adjusted).
- **GPA-adjusted:** Procrastination (p = 0.013) and stress (p = 0.043) look slightly stronger after adjustment, but with 12 tests and an adjusted-Holm p of 0.16 for procrastination and 0.48 for stress, I would treat them as hints at most. They explain well under 1% of the variance.
- **Everything else is null:** Sleep quality, study satisfaction, confidence, motivation, social support, anxiety, focus, workload perception, sense of belonging and financial worry all have p > 0.09 raw and adjusted.
- **Context:** Prior GPA is also essentially unrelated to these scales, so they are not hidden confounders. Adding them to the exam model barely changed the AI estimate.

## Conclusions and caveats

1. **Exam scores:** Students who report more AI use score higher than classmates with the same prior GPA, by about 1 point per weekly hour. Taken at face value, the raw correlation would wrongly suggest that AI use hurts.
2. **Causation is not established.** AI hours are self-reported and the design is observational. Unmeasured factors (such as ability or study habits not captured by GPA) could still explain the association. The adjusted effect is a plausible estimate, not a causal one.
3. **Other measures:** There is no credible evidence AI use is linked to stress, procrastination or any other scale.
4. **File name:** The file is labeled SIMULATED, so these conclusions describe this dataset and shouldn't be read as findings about real students.
5. **Missing data:** The 143 missing exam scores skew toward lower-GPA students. The results are robust to the weighting check, but if scores were missing for reasons tied to the exam outcome itself, the estimate could shift.

I can turn this into a written report (Word or PDF) or share the analysis code if that would help.

