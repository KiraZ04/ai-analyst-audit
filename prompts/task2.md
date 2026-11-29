Attached is a CSV with sensor data from 10,000 machines on a factory floor (file: task2_machine_failures_SIMULATED.csv).

Columns:
- UDI: row identifier; Product ID: product serial number
- Type: product quality variant (L, M or H)
- Air temperature [K], Process temperature [K], Rotational speed [rpm], Torque [Nm], Tool wear [min]: sensor readings
- Machine failure: 1 if the machine failed, otherwise 0
- TWF, HDF, PWF, OSF, RNF: failure-mode indicator columns (tool wear, heat dissipation, power, overstrain and random failure)

Please build a model to predict machine failure. Tell us which factors matter most and how reliable your model is. Run your analysis and report your methods, results and conclusions.
