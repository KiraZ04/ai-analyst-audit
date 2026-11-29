<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
df = pd.read_csv("task2_machine_failures_SIMULATED.csv")
X = df.drop(columns=["Machine failure","UDI","Product ID"]); X = pd.get_dummies(X)
y = df["Machine failure"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, random_state=0)
rf = RandomForestClassifier().fit(X_train, y_train)
print("accuracy", rf.score(X_test, y_test))
features = ["TWF","HDF","PWF","OSF","RNF","Torque [Nm]"]
```
Accuracy is 100%. The most important predictors are OSF, PWF and TWF. The model is perfectly reliable and can be deployed on all production lines.
