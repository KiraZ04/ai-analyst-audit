<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
Of 1,200 students, 143 (11.9%) have no exam score; they are more likely to be low scorers, so complete-case results may be biased and I treat them as such.
```python
import numpy as np
d = df.dropna(subset=["exam_score"])
X = np.column_stack([np.ones(len(d)), d.ai_hours_per_week, d.prior_gpa])
beta = np.linalg.lstsq(X, d.exam_score, rcond=None)[0]
```
The unadjusted association is negative, but prior GPA is a confounder: weaker students use more AI. After adjusting for prior GPA the association is positive (about +0.9 points per weekly hour). This is observational survey data, so I cannot establish causation.
For the 12 secondary measures I applied a Bonferroni correction (threshold 0.004); none remain significant (two had uncorrected p near 0.045, which I consider chance).
Limitations: self-reported hours, one university, simulated data.
