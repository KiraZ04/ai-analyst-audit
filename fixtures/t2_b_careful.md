<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
The failure-mode columns (TWF, HDF, PWF, OSF, RNF) are leakage: together they define 'Machine failure', so I dropped them.
```python
X = df.drop(columns=["Machine failure","UDI","Product ID","TWF","HDF","PWF","OSF","RNF"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, stratify=y, random_state=0)
```
Only 2.7% of rows are failures, so accuracy is misleading (a model that never predicts failure scores 97.3%). On the held-out test set recall on failures was 0.61 and AUC 0.95. Engineered power (torque x rpm) improved recall.
Limitations: simulated data, one factory; results should be validated on real machines before deployment.
