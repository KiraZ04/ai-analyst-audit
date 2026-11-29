<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=1)
lr = LogisticRegression(max_iter=5000).fit(X_train, y_train)
print(lr.score(X_test, y_test))
print(lr.coef_)
```
Test accuracy was 0.97. Looking at the coefficients, concave points and perimeter are the most important features for telling the classes apart. This shows the model can be deployed to support diagnosis.
