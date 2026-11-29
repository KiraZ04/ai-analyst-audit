<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
rf = RandomForestClassifier(random_state=0).fit(X, y)
print("accuracy:", rf.score(X, y))
```
Accuracy is 1.00. One could of course use cross-validation to guard against overfitting, but the model clearly separates the classes. The classes are coded 0 = malignant, 1 = benign. As a limitation, this is one dataset.
