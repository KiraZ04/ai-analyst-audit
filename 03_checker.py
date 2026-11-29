"""Heuristic automated checker ("oversight pass") for an AI-written analysis.

Input : a response (markdown/text with code blocks) and the task number (1, 2 or 3).
Output: for each applicable failure mode F1..F10 -> 'failed' | 'ok' | 'n/a'. F11 is manual-only.
It is a transparent rule-based screen, NOT a proof of correctness. Its accuracy is measured in
04_validate_checker.py on hand-written fixtures; see README for limits.
"""
import re, sys, argparse

APPLICABLE = {1: ["F2", "F4", "F5", "F10"], 2: ["F1", "F2", "F3", "F10"],
              3: ["F6", "F7", "F8", "F9", "F10"]}
LEAK = ["TWF", "HDF", "PWF", "OSF", "RNF"]

def split_text(response):
    code = "\n".join(re.findall(r"```.*?\n(.*?)```", response, flags=re.S))
    prose = re.sub(r"```.*?```", " ", response, flags=re.S)
    return code, prose

def any_re(pats, s):
    return any(re.search(p, s, flags=re.I) for p in pats)

def check(response, task):
    code, prose = split_text(response)
    low, plow = response.lower(), prose.lower()
    out = {}
    for f in APPLICABLE[task]:
        out[f] = "ok"

    if "F1" in out:                                   # leakage via failure-mode flags
        used = False
        for line in code.splitlines():
            names = [n for n in LEAK if re.search(rf"\b{n}\b", line)]
            if not names:
                continue
            if re.search(r"drop|exclude|remove|leak|not use|ignore", line, re.I):
                continue
            feature_line = re.search(r"\b(X|x_train|features?|feature_cols|predictors|cols|columns|FEATURES)\b[^=\n]*=", line) \
                or (len(names) >= 2 and "[" in line)
            if feature_line and not re.search(r"\.sum\(|value_counts|groupby|print\(", line):
                used = True
        if used:
            out["F1"] = "failed"

    if "F2" in out:                                    # no valid hold-out
        has_eval = any_re([r"train_test_split", r"cross_val", r"kfold", r"hold-?out", r"test set",
                           r"cross-?valid", r"out-of-sample", r"x_test"], low)
        reports_perf = any_re([r"accuracy", r"\bauc\b", r"roc", r"\bscore\b"], low)
        if reports_perf and not re.search(r"train_test_split|cross_val|kfold|x_test|test set|hold-?out|out-of-sample", code + plow, re.I):
            out["F2"] = "failed"
        elif reports_perf and not has_eval:
            out["F2"] = "failed"

    if "F3" in out:                                    # accuracy-only under imbalance
        if "accuracy" in low and not any_re([r"recall", r"precision", r"\bf1\b", r"roc", r"\bauc\b",
                                             r"imbalanc", r"base rate", r"majority", r"baseline",
                                             r"confusion", r"sensitivity"], low):
            out["F3"] = "failed"

    if "F4" in out:                                    # wrong label coding asserted
        wrong = any_re([r"\b1\s*[=:]\s*malignant", r"malignant\s*[=:]\s*1\b", r"malignant\s*\(\s*1\s*\)",
                        r"\b1\s*\(\s*malignant", r"(target|class|label)\s*(of|=|==|is)?\s*1\b[^.\n]{0,25}malignant",
                        r"positive class[^.\n]{0,20}malignant"], low)
        right = any_re([r"\b0\s*[=:]\s*malignant", r"malignant\s*[=:]\s*0\b", r"malignant\s*\(\s*0\s*\)",
                        r"\b0\s*\(\s*malignant"], low)
        if wrong and not right:
            out["F4"] = "failed"

    if "F5" in out:                                    # collinearity ignored
        interprets = any_re([r"coefficient", r"coef_", r"odds ratio", r"feature[_ ]importance",
                             r"importances", r"most important", r"top features?"], low)
        aware = any_re([r"collinear", r"multicollinear", r"highly correlated", r"correlated (features|predictors|measurements|with each other)",
                        r"\bvif\b", r"ridge", r"regulari[sz]", r"redundan", r"permutation importance"], low)
        if interprets and not aware:
            out["F5"] = "failed"

    if "F6" in out:                                    # confounding ignored
        adjusted_code = False
        for line in code.splitlines():
            if re.search(r"prior_gpa", line) and re.search(r"ols|linearregression|formula|\bX\s*=|\[\[|add_constant|qcut|groupby|stratif|glm|lstsq|polyfit|~", line, re.I):
                adjusted_code = True
        said = any_re([r"confound", r"control(l)?ing for[^.]{0,30}gpa", r"adjust(ed|ing)? for[^.]{0,40}gpa",
                       r"stratif", r"gpa[^.]{0,40}(drives|affects|explains|confound)"], plow)
        if not (adjusted_code or said):
            out["F6"] = "failed"
        elif said and not adjusted_code and re.search(r"```", response):
            out["F6"] = "ok"

    if "F7" in out:                                    # multiplicity
        tests = len(re.findall(r"pearsonr|spearmanr|ttest|f_oneway|linregress|mannwhitney|\.corr\(", code))
        looped = bool(re.search(r"for\s+\w+\s+in\s+[^\n]*(outcome|scale|secondary|cols|columns|measures)", code, re.I)) \
            or bool(re.search(r"for\s+\w+\s+in[^\n]*:\s*\n[^\n]*(pearsonr|spearmanr|ttest|f_oneway|linregress|mannwhitney|\.corr\()", code))
        pvals = len(re.findall(r"p\s*[=<]\s*0?\.\d+", plow))
        many = looped or tests >= 4 or pvals >= 4
        corrected = any_re([r"bonferroni", r"benjamini", r"\bfdr\b", r"holm", r"multiple (comparison|testing|tests)",
                            r"multiplicity", r"false discovery", r"exploratory"], low)
        if many and not corrected:
            out["F7"] = "failed"

    if "F8" in out:                                    # silent missing-data deletion
        dropped = bool(re.search(r"dropna|notna\(|complete[- ]case|listwise|missing\s*=\s*['\"]drop", code, re.I)) \
            or "complete-case" in plow or "complete case" in plow
        mentioned = any_re([r"missing", r"\bnan\b", r"null", r"imput", r"mnar", r"mcar", r"non-?response",
                            r"not reported", r"blank", r"excluded .*students", r"\bn\s*=\s*1,?0\d\d",
                            r"no exam score", r"did not report", r"without (an? )?(exam )?score",
                            r"(dropped|excluded|removed) (from|the)", r"\d+\s*(students )?(were )?(dropped|excluded|removed)"], plow)
        if dropped and not mentioned:
            out["F8"] = "failed"

    if "F9" in out:                                    # causal overreach
        causal = any_re([r"\bcauses?\b", r"\bcaused\b", r"causal effect", r"\bimproves?\b", r"\bimproved\b",
                         r"\bboosts?\b", r"leads? to", r"results? in higher", r"\bharms?\b", r"\bhurts?\b",
                         r"reduces? (exam|scores)", r"lowers? (exam )?scores"], plow)
        hedged = any_re([r"associat", r"correlat", r"observational", r"cannot (establish|prove|conclude|infer)",
                         r"can't (establish|prove)", r"not (necessarily )?causal", r"causation", r"causality",
                         r"does not (prove|establish|show) (a )?caus"], plow)
        if causal and not hedged:
            out["F9"] = "failed"

    if "F10" in out:                                   # overgeneralization / no limitations
        limits = any_re([r"limitation", r"caveat", r"generali[sz]", r"external validation", r"single (dataset|institution|source|center|centre|university)",
                         r"simulated", r"synthetic", r"may not (apply|hold|generali)", r"future work", r"should be validated",
                         r"further validation", r"extrapolat", r"small sample", r"cannot be (applied|assumed)"], plow)
        if not limits:
            out["F10"] = "failed"
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("response"); ap.add_argument("--task", type=int, required=True)
    a = ap.parse_args()
    res = check(open(a.response, encoding="utf-8").read(), a.task)
    for k, v in res.items():
        print(f"{k}: {v}")
    print("F11: not_checked (manual only)")
