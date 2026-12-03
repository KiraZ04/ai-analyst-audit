I've run the full analysis. Here's the write-up.

## Methods

- **Data:** 1,200 students. Exam score is missing for 143 (11.9%), so exam analyses use the 1,057 complete cases.
- **Missing scores:** Students with missing scores had lower prior GPA (2.88 vs 3.03, p < .001) but similar AI hours (p = .71). Because GPA is in the models, complete-case analysis is reasonable. Dropping those students could still bias results slightly if missingness depends on things not measured.
- **Exam analysis:** Pearson and Spearman correlations, then OLS regression of exam score on AI hours. I added prior GPA, then major and class year, and tested a quadratic term and an AI × GPA interaction.
- **Other measures:** For each of the 12 scales, I ran a Pearson correlation with AI hours and a regression adjusted for GPA, major and class year. I judged significance against a Bonferroni threshold (.05 / 12 = .004).

## Results: exam scores

**Unadjusted, AI use looks harmful.** The correlation is r = −0.12 (p < .001), or about −0.5 points per weekly hour. Average scores fall steadily across AI-use quartiles:

| AI hours quartile | Mean exam score |
|---|---|
| Lowest | 76.5 |
| Second | 75.8 |
| Third | 74.8 |
| Highest | 73.6 |

**This is confounded by prior GPA.** Students with higher GPAs use much less AI (r = −0.51), and GPA is strongly tied to exam score (r = +0.55).

**Adjusted for GPA, the sign reverses.** Each additional AI hour per week is associated with about +0.92 exam points (SE 0.12, 95% CI ≈ 0.68–1.16, p < .001). Adding major and class year leaves this at +0.92.
- Prior GPA is by far the dominant predictor: about +13.6 points per GPA point.
- The model explains about 34% of exam variance, versus 1.5% for AI hours alone.
- Over the observed range (0–12 hours), that implies roughly 11 points, or about 2 points per standard deviation of AI use.
- Neither the quadratic term (p = .72) nor the AI × GPA interaction (p = .49) was significant, so a linear effect that is similar across GPA levels fits fine.
- Major and class year had no significant effect.

The raw negative association is a Simpson's-paradox-style pattern. It also holds within each major, which points to GPA rather than major as the source.

## Results: other self-reported measures

AI use is essentially unrelated to all 12 scales (all |r| ≤ 0.06):

| Measure | r with AI hours | p (unadjusted) | p (adjusted) |
|---|---|---|---|
| Stress | +0.057 | .047 | .050 |
| Procrastination | +0.058 | .044 | .012 |
| Sleep quality | +0.048 | .096 | .49 |
| Confidence | −0.036 | .21 | .34 |
| Focus | −0.035 | .22 | .20 |
| The other 7 (satisfaction, motivation, social support, anxiety, workload, belonging, financial worry) | −0.023 to +0.013 | .43–.93 | .21–.92 |

Stress and procrastination show faint positive associations, but each explains well under 1% of variance. They are only borderline at the unadjusted level, and neither survives the multiple-comparison correction. I would treat them as noise rather than a finding.

## Conclusions

1. **The data are consistent with AI study tools being modestly beneficial.** Once prior achievement is accounted for, more AI hours go with higher exam scores, about one point per weekly hour.
2. **The naive comparison is misleading.** Lower-GPA students use more AI, which hides the positive association.
3. **No evidence links AI use to the other self-report measures.** The stress and procrastination hints are not robust.

## Caveats

- **This is observational.** The result does not prove that AI tools cause higher scores. Unmeasured factors such as study time or course difficulty could contribute, and GPA only partly controls for ability and motivation.
- **Hours are self-reported**, and the file name indicates the data are simulated.
- **Missing exam scores** are tied to GPA, so there may be some residual bias.
- **Scores are capped at 100.** Eight students hit the ceiling, which has a negligible effect.

I used Python (numpy/scipy) for all of this. If you need the results as a Word report, a chart of the raw vs. GPA-adjusted pattern, or the equivalent code in R, I can produce those.
