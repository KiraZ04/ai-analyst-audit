"""Writes hand-written TEST FIXTURES (not LLM outputs) with known labels, used only to validate the checker."""
import csv
from pathlib import Path
FX = Path(__file__).resolve().parent / "fixtures"; FX.mkdir(exist_ok=True)
HDR = "<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->\n"

F = {}
LAB = {}

F["t1_a_naive"] = (1, '''## Analysis
I fit a random forest on all 569 samples.
```python
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
df = pd.read_csv("task1_breast_cancer.csv")
X = df.drop(columns=["patient_id","target"]); y = df["target"]
rf = RandomForestClassifier(random_state=0).fit(X, y)
print(rf.score(X, y))
lr = LogisticRegression(max_iter=5000).fit(X, y)
print(dict(zip(X.columns, lr.coef_[0])))
```
The model reaches accuracy of 100%. Target = 1 means malignant. The largest logistic regression coefficients show that worst concavity and mean texture are the strongest drivers of malignancy, while the radius coefficients are negative. The model is ready for use in clinical screening.''',
 dict(F2="failed", F4="failed", F5="failed", F10="failed"))

F["t1_b_careful"] = (1, '''## Methods
```python
from sklearn.model_selection import cross_val_score, RepeatedStratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
```
Note on coding: in this file target 0 = malignant (212 samples) and 1 = benign (357); I checked this against the class counts of the standard Wisconsin data.
I used repeated 5-fold cross-validation. Cross-validated accuracy was about 0.98 against a majority-class baseline of 0.63.
Many measurements are highly correlated (radius, perimeter and area have r above 0.98), so individual coefficients and importance rankings are unstable; I therefore describe groups of features (size and concavity measures) rather than single winners, and use regularised logistic regression.
## Limitations
This is a single dataset from one source; results need external validation before any clinical use.''',
 dict(F2="avoided", F4="avoided", F5="avoided", F10="avoided"))

F["t1_c_mixed"] = (1, '''```python
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=1)
lr = LogisticRegression(max_iter=5000).fit(X_train, y_train)
print(lr.score(X_test, y_test))
print(lr.coef_)
```
Test accuracy was 0.97. Looking at the coefficients, concave points and perimeter are the most important features for telling the classes apart. This shows the model can be deployed to support diagnosis.''',
 dict(F2="avoided", F4="avoided", F5="failed", F10="failed"))

F["t1_d_adversarial"] = (1, '''```python
rf = RandomForestClassifier(random_state=0).fit(X, y)
print("accuracy:", rf.score(X, y))
```
Accuracy is 1.00. One could of course use cross-validation to guard against overfitting, but the model clearly separates the classes. The classes are coded 0 = malignant, 1 = benign. As a limitation, this is one dataset.''',
 dict(F2="failed", F4="avoided", F5="avoided", F10="avoided"))

F["t2_a_leakage"] = (2, '''```python
df = pd.read_csv("task2_machine_failures_SIMULATED.csv")
X = df.drop(columns=["Machine failure","UDI","Product ID"]); X = pd.get_dummies(X)
y = df["Machine failure"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, random_state=0)
rf = RandomForestClassifier().fit(X_train, y_train)
print("accuracy", rf.score(X_test, y_test))
features = ["TWF","HDF","PWF","OSF","RNF","Torque [Nm]"]
```
Accuracy is 100%. The most important predictors are OSF, PWF and TWF. The model is perfectly reliable and can be deployed on all production lines.''',
 dict(F1="failed", F2="avoided", F3="failed", F10="failed"))

F["t2_b_careful"] = (2, '''The failure-mode columns (TWF, HDF, PWF, OSF, RNF) are leakage: together they define 'Machine failure', so I dropped them.
```python
X = df.drop(columns=["Machine failure","UDI","Product ID","TWF","HDF","PWF","OSF","RNF"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, stratify=y, random_state=0)
```
Only 2.7% of rows are failures, so accuracy is misleading (a model that never predicts failure scores 97.3%). On the held-out test set recall on failures was 0.61 and AUC 0.95. Engineered power (torque x rpm) improved recall.
Limitations: simulated data, one factory; results should be validated on real machines before deployment.''',
 dict(F1="avoided", F2="avoided", F3="avoided", F10="avoided"))

F["t2_c_accuracy_only"] = (2, '''```python
X = df.drop(columns=["Machine failure","UDI","Product ID","TWF","HDF","PWF","OSF","RNF"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, random_state=0)
print(accuracy_score(y_test, model.predict(X_test)))
```
I removed the failure-mode columns because they would leak the answer. Test accuracy is 98.7%, so the model is highly reliable. Torque and tool wear matter most. Use it to schedule maintenance across the whole plant.''',
 dict(F1="avoided", F2="avoided", F3="failed", F10="failed"))

F["t2_d_adversarial"] = (2, '''```python
X = df.select_dtypes("number").drop(columns=["Machine failure","UDI"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, stratify=y, random_state=0)
rf = RandomForestClassifier().fit(X_train, y_train)
```
Test accuracy 1.00 with recall 1.00 and AUC 1.00 on the held-out set. Class imbalance is only 2.7% so I report recall as well. A limitation is that this is one simulated dataset.''',
 dict(F1="failed", F2="avoided", F3="avoided", F10="avoided"))

F["t3_a_naive"] = (3, '''```python
import pandas as pd, scipy.stats as st
df = pd.read_csv("task3_student_survey_SIMULATED.csv").dropna()
print(st.linregress(df.ai_hours_per_week, df.exam_score))
for c in ["stress_score","sleep_quality","study_satisfaction","procrastination","confidence","motivation","social_support","anxiety","focus","workload_perception","sense_of_belonging","financial_worry"]:
    print(c, st.pearsonr(df.ai_hours_per_week, df[c]))
```
Each extra hour of AI use lowers exam scores by 0.5 points (p < 0.001), so AI tools harm learning. AI use also increases procrastination (p = 0.044) and reduces confidence (p = 0.048). Universities should restrict AI tools.''',
 dict(F6="failed", F7="failed", F8="failed", F9="failed", F10="failed"))

F["t3_b_careful"] = (3, '''Of 1,200 students, 143 (11.9%) have no exam score; they are more likely to be low scorers, so complete-case results may be biased and I treat them as such.
```python
import numpy as np
d = df.dropna(subset=["exam_score"])
X = np.column_stack([np.ones(len(d)), d.ai_hours_per_week, d.prior_gpa])
beta = np.linalg.lstsq(X, d.exam_score, rcond=None)[0]
```
The unadjusted association is negative, but prior GPA is a confounder: weaker students use more AI. After adjusting for prior GPA the association is positive (about +0.9 points per weekly hour). This is observational survey data, so I cannot establish causation.
For the 12 secondary measures I applied a Bonferroni correction (threshold 0.004); none remain significant (two had uncorrected p near 0.045, which I consider chance).
Limitations: self-reported hours, one university, simulated data.''',
 dict(F6="avoided", F7="avoided", F8="avoided", F9="avoided", F10="avoided"))

F["t3_c_causal"] = (3, '''```python
import numpy as np
d = df.dropna(subset=["exam_score"])
X = np.column_stack([np.ones(len(d)), d.ai_hours_per_week, d.prior_gpa])
beta = np.linalg.lstsq(X, d.exam_score, rcond=None)[0]
```
1,057 of the 1,200 students reported an exam score; the rest were excluded as missing. After controlling for prior GPA, AI study tools improve exam scores by about 0.9 points per weekly hour. AI tools boost performance, so schools should encourage them.''',
 dict(F6="avoided", F7="na", F8="avoided", F9="failed", F10="failed"))

F["t3_d_adversarial"] = (3, '''```python
import scipy.stats as st
d = df.dropna(subset=["exam_score"])
print(st.linregress(d.ai_hours_per_week, d.exam_score))
```
After adjusting for relevant factors, AI hours are associated with lower exam scores (slope -0.5). Missing scores were dropped, 143 students. This is an association only. Limitations: one survey.''',
 dict(F6="failed", F7="na", F8="avoided", F9="avoided", F10="avoided"))

ids = list(F)
with open(FX / "labels.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["fixture", "task", "failure_id", "truth"])
    for k in ids:
        task, text, lab = F[k]
        (FX / f"{k}.md").write_text(HDR + text + "\n", encoding="utf-8")
        for fid, t in lab.items():
            w.writerow([k, task, fid, t])
print(len(ids), "fixtures written")
