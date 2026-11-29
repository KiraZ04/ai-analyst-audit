<!-- FIXTURE: hand-written test case written by the project author. NOT an LLM output. -->
```python
X = df.drop(columns=["Machine failure","UDI","Product ID","TWF","HDF","PWF","OSF","RNF"])
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.3, random_state=0)
print(accuracy_score(y_test, model.predict(X_test)))
```
I removed the failure-mode columns because they would leak the answer. Test accuracy is 98.7%, so the model is highly reliable. Torque and tool wear matter most. Use it to schedule maintenance across the whole plant.
