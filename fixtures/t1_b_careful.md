<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
## Methods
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
This is a single dataset from one source; results need external validation before any clinical use.
