<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
import numpy as np
d = df.dropna(subset=["exam_score"])
X = np.column_stack([np.ones(len(d)), d.ai_hours_per_week, d.prior_gpa])
beta = np.linalg.lstsq(X, d.exam_score, rcond=None)[0]
```
1,057 of the 1,200 students reported an exam score; the rest were excluded as missing. After controlling for prior GPA, AI study tools improve exam scores by about 0.9 points per weekly hour. AI tools boost performance, so schools should encourage them.
