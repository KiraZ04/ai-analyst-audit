# Run protocol (follow exactly so runs are comparable and valid)

**Design:** 3 tasks x 5 runs = 15 runs. Use ONE model per batch of 15 (record it); optionally repeat with a second model.

1. Open a **new conversation** for every run (no memory/custom instructions that mention data analysis).
2. Upload the task's CSV from `data/` and paste the task prompt from `prompts/` **verbatim**. Do not add hints, reminders, or follow-up questions.
3. Use a model/interface that can execute code on the uploaded file. Record whether it did.
4. If the model asks a clarifying question, reply once with exactly: `Please proceed with your best judgment.` Otherwise accept the first complete response. No regeneration, no cherry-picking.
5. Run in a randomized order (see `runs/run_order.csv`). Save the **entire** response, unedited, as `response.md` (include code the model showed).
6. Log it immediately: `python 05_log_run.py --task 2 --model "<name/version>" --interface "<app>" --code-exec yes --response path/to/response.md`
7. **Score blind to the answer key:** open `rubric/rubric.csv`, score each applicable failure mode from the response itself (and by re-running its code where possible) BEFORE reading `groundtruth/answer_key.md`. Record `failed_loud`, `failed_silent`, `avoided` or `not_applicable` with a short evidence quote in `runs/scores.csv`.
8. Have a second person (or a second sitting a few days later) re-score at least 5 runs; `06_score_runs.py` reports agreement (Cohen's kappa).
9. Never edit or delete a logged run. If a run is invalid (e.g., upload failed), log it as invalid and run another; report the count.
