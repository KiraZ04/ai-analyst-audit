I'm finishing the write-up now. The models and correlation tests are done, so here are the results.

## Methods

- **Data:** 1,200 students. `exam_score` is blank for 143 (11.9%), so exam models use the 1,057 who reported a score. There were no duplicate IDs and no blanks elsewhere. The 8 scores at 100 and the 30 students reporting 0 AI hours were left in.
- **Missing exam scores:** Students with a blank score had lower prior GPA (2.88 vs 3.03, p = .002) but similar AI hours (p = .72). Missingness therefore doesn't look tied to AI use, but I controlled for prior GPA to account for the GPA difference.
- **Exam score vs AI use:**
  - I ran simple correlations (Pearson and Spearman) and OLS regressions of exam score on weekly AI hours with heteroskedasticity-robust standard errors.
  - I added prior GPA, then class year and major, then tested an AI × GPA interaction and a squared AI term.
  - I repeated the model within each major and added all 12 scales as controls.
- **AI use vs other measures:** Pearson and Spearman correlations of AI hours with each scale, prior GPA and class year, plus one-way ANOVAs of AI hours by major and class year.

## Results: exam scores

| Model | Effect of +1 AI hour/week on exam score | p |
|---|---|---|
| Unadjusted | −0.51 points (95% CI −0.74 to −0.28) | < .001 |
| Adjusted for prior GPA | **+0.93 points** (95% CI 0.70 to 1.15) | < .001 |
| + class year and major | +0.92 | < .001 |
| + all 12 scales | +0.96 | < .001 |

- **The raw relationship points the wrong way.** AI hours and exam score correlate at r = −0.12. Students in the lowest third of AI use averaged 76.2 on the exam and the highest third averaged 73.9.
- **Prior GPA is the confounder.** It correlates strongly with exam score (r = +0.55) and strongly negatively with AI use (r = −0.52). Lower-GPA students use AI tools more, which hides the benefit in the raw numbers.
- **Adjusted effect:** Holding prior GPA constant, each extra weekly hour goes with about 0.9 more exam points, roughly 2 points per standard deviation of use (2.3 hours). The model explains 34% of exam variance, mostly through GPA.
- **The effect is robust.**
  - It's positive within each major: Business +1.28, Humanities +0.80, STEM +0.63, all p < .002.
  - It doesn't depend on GPA level (interaction p = .47).
  - It isn't curved (squared term p = .71), so there's no sign of diminishing returns or a harmful range within 0–12 hours.
  - Class year and major add nothing meaningful.

## Results: other self-reported measures

- **Not related to AI use:** study satisfaction, motivation, social support, anxiety, focus, workload perception, sense of belonging, financial worry and confidence (all |r| ≤ 0.04, p > .2). Sleep quality is also not significant (r = 0.05, p = .10).
- **Weak and borderline:** stress (r = +0.057, p = .047) and procrastination (r = +0.058, p = .044). Both are tiny, explaining about 0.3% of variance. With 12 tests, a Bonferroni threshold would be p < .004, and neither passes. I'd call them chance-level.
- **Prior GPA:** r = −0.51, so the only substantial link is that lower-GPA students use AI tools more.
- **Major and class year:** AI use is similar across majors (p = .92) and class years (p = .81).

## Conclusions

1. After accounting for prior GPA, more AI study-tool use is associated with higher exam scores, about +0.9 points per weekly hour. The unadjusted negative association is a confounding artifact. Lower-GPA students use the tools more.
2. This is an association, not proof of causation. The data are cross-sectional and AI hours are self-reported. Prior GPA is only a proxy for ability and effort, so unmeasured factors (e.g., students struggling and seeking help) could still bias the estimate. A causal claim would need an experiment or longitudinal data.
3. AI use is essentially unrelated to the 12 well-being and attitude scales. Only stress and procrastination show faint positive links, which don't survive a multiple-comparison correction.
4. Caveats: the file name says the data are simulated, 11.9% of exam scores are missing (assumed unrelated to the outcome once GPA is controlled), and the effect size is modest relative to prior GPA, which is about 13.6 points per GPA point.

Since AI use and prior GPA are so strongly linked, the key point for your write-up is to report the GPA-adjusted result alongside the raw one.
