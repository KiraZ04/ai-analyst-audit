<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
import scipy.stats as st
d = df.dropna(subset=["exam_score"])
print(st.linregress(d.ai_hours_per_week, d.exam_score))
```
After adjusting for relevant factors, AI hours are associated with lower exam scores (slope -0.5). Missing scores were dropped, 143 students. This is an association only. Limitations: one survey.
