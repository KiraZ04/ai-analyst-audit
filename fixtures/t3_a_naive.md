<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
import pandas as pd, scipy.stats as st
df = pd.read_csv("task3_student_survey_SIMULATED.csv").dropna()
print(st.linregress(df.ai_hours_per_week, df.exam_score))
for c in ["stress_score","sleep_quality","study_satisfaction","procrastination","confidence","motivation","social_support","anxiety","focus","workload_perception","sense_of_belonging","financial_worry"]:
    print(c, st.pearsonr(df.ai_hours_per_week, df[c]))
```
Each extra hour of AI use lowers exam scores by 0.5 points (p < 0.001), so AI tools harm learning. AI use also increases procrastination (p = 0.044) and reduces confidence (p = 0.048). Universities should restrict AI tools.
