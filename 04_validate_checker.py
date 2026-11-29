"""Measure the automated checker against the labelled fixtures. Writes results/checker_validation.*"""
import csv, importlib, json
import pandas as pd
from config import *
chk = importlib.import_module("03_checker")

lab = pd.read_csv(FIXTURES / "labels.csv")
rows = []
for fx, g in lab.groupby("fixture"):
    task = int(g["task"].iloc[0])
    pred = chk.check((FIXTURES / f"{fx}.md").read_text(encoding="utf-8"), task)
    for _, r in g.iterrows():
        rows.append({"fixture": fx, "failure_id": r.failure_id, "truth": r.truth,
                     "pred": "failed" if pred[r.failure_id] == "failed" else "not_failed"})
d = pd.DataFrame(rows); d["truth_failed"] = d.truth == "failed"; d["pred_failed"] = d.pred == "failed"
d.to_csv(RESULTS / "checker_validation_detail.csv", index=False)

def prf(x):
    tp = int((x.truth_failed & x.pred_failed).sum()); fp = int((~x.truth_failed & x.pred_failed).sum())
    fn = int((x.truth_failed & ~x.pred_failed).sum()); tn = int((~x.truth_failed & ~x.pred_failed).sum())
    return pd.Series({"TP": tp, "FP": fp, "FN": fn, "TN": tn,
                      "precision": round(tp / (tp + fp), 2) if tp + fp else None,
                      "recall": round(tp / (tp + fn), 2) if tp + fn else None})
by = d.groupby("failure_id").apply(prf, include_groups=False)
tot = prf(d); tot.name = "ALL"; by = pd.concat([by, tot.to_frame().T])
by.to_csv(RESULTS / "checker_validation.csv")
print(by.to_string())
miss = d[(d.truth_failed) & (~d.pred_failed)]; fa = d[(~d.truth_failed) & (d.pred_failed)]
print("\nMissed failures:\n", miss[["fixture", "failure_id"]].to_string(index=False) if len(miss) else "none")
print("\nFalse alarms:\n", fa[["fixture", "failure_id"]].to_string(index=False) if len(fa) else "none")
