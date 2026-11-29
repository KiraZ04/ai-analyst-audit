"""Record one LLM run: copies the response, hashes it, stores metadata + automated checker flags.
Never overwrites. Usage: python 05_log_run.py --task 2 --model "name" --interface "app" --code-exec yes --response r.md"""
import argparse, csv, hashlib, importlib, json, shutil
from datetime import datetime, timezone
from config import *
chk = importlib.import_module("03_checker")

ap = argparse.ArgumentParser()
ap.add_argument("--task", type=int, required=True, choices=[1, 2, 3])
ap.add_argument("--model", required=True, help="exact model name/version shown by the app")
ap.add_argument("--interface", required=True, help="app/website used")
ap.add_argument("--code-exec", required=True, choices=["yes", "no"], help="did the model execute code on the file?")
ap.add_argument("--response", required=True, help="path to the full, unedited response")
ap.add_argument("--notes", default="")
ap.add_argument("--invalid", action="store_true", help="log as invalid (e.g. upload failed); excluded from analysis")
a = ap.parse_args()

RUNS.mkdir(exist_ok=True)
log = RUNS / "run_log.csv"
n_prev = 0
if log.exists():
    with open(log, newline="") as f:
        n_prev = sum(1 for r in csv.DictReader(f) if int(r["task"]) == a.task)
run_id = f"T{a.task}_{n_prev + 1:02d}"
d = RUNS / run_id
if d.exists():
    raise SystemExit(f"{d} already exists - runs are never overwritten")
d.mkdir()
text = open(a.response, encoding="utf-8").read()
shutil.copy(a.response, d / "response.md")
sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
flags = chk.check(text, a.task)
data_sums = json.load(open(DATA / "CHECKSUMS.json"))["sha256"]
meta = {"run_id": run_id, "task": a.task, "model": a.model, "interface": a.interface, "code_executed": a.code_exec,
        "logged_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "response_sha256": sha,
        "invalid": bool(a.invalid), "notes": a.notes, "data_checksums": data_sums, "checker_flags": flags}
(d / "meta.json").write_text(json.dumps(meta, indent=2))
new = not log.exists()
with open(log, "a", newline="") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["run_id", "task", "model", "interface", "code_executed", "logged_utc", "response_sha256",
                    "invalid", "checker_failed", "notes"])
    w.writerow([run_id, a.task, a.model, a.interface, a.code_exec, meta["logged_utc"], sha, int(a.invalid),
                ";".join(k for k, v in flags.items() if v == "failed"), a.notes])
print(f"logged {run_id}; checker flagged: {[k for k, v in flags.items() if v == 'failed'] or 'nothing'}")
print(f"Next: score it in runs/scores.csv BEFORE reading groundtruth/answer_key.md")
