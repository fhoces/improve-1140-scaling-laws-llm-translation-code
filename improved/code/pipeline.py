"""From task rows to the slope of earnings per minute on log10 training compute (Table 5).
Steps from Sections 2 and 3.4 of the paper; open choices are switches in settings.py."""
import csv, os, sys
import numpy as np
import settings as S
from compute import model_compute

TASK_COLS = ["participant_id", "platform", "language", "task", "arm", "seconds",
             "grade_1", "grade_2", "grade_3"]


def read_csv(path, need):
    if not os.path.exists(path):
        sys.exit(f"STOP: missing input {path}")
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(c not in rows[0] for c in need):
        sys.exit(f"STOP: {path} lacks columns {need}")
    return rows


def num(v):
    return float(v) if v not in ("", None) else None


def mean_grade(r):
    g = [num(r[c]) for c in ("grade_1", "grade_2", "grade_3")]
    g = [x for x in g if x is not None]
    return sum(g) / len(g) if g else None


def task_earnings(grade):
    """Section 3.4: flat share if satisfactory (grade >= 2), $2 bonus if grade >= 6."""
    flat = S.FLAT_TOTAL / S.FLAT_DIVISOR
    if grade is None:
        return flat if S.MISSING_GRADE_RULE == "flat_no_bonus" else None
    e = flat if grade >= S.SATISFACTORY_GRADE else 0.0
    if grade >= S.BONUS_GRADE:
        e += S.BONUS
    return e


def build_sample(tasks, compute):
    """Returns the regression rows: treated, genuine tasks, participants who passed the baseline."""
    base = {}
    for r in tasks:
        if int(r["task"]) == 0:
            base[r["participant_id"]] = mean_grade(r)
    kept = {p for p, g in base.items() if g is not None and g >= S.BASELINE_MIN_GRADE}
    all_ok = {}
    for r in tasks:
        g = mean_grade(r)
        p = r["participant_id"]
        all_ok[p] = all_ok.get(p, True) and (g is None or g >= S.SATISFACTORY_GRADE)
    out, log = [], {"participants_recruited": len(base), "participants_kept": len(kept)}
    for r in tasks:
        t = int(r["task"])
        if t not in S.GENUINE_TASKS or r["participant_id"] not in kept:
            continue
        if r["arm"] == "control":
            continue
        if r["arm"] not in compute:
            sys.exit(f"STOP: model {r['arm']} has no compute value")
        g = mean_grade(r)
        e = task_earnings(g)
        if e is None:
            continue
        if S.FLAT_RULE == "all_or_nothing":
            flat = S.FLAT_TOTAL / S.FLAT_DIVISOR
            e = (flat if all_ok[r["participant_id"]] else 0.0) + (S.BONUS if g is not None and g >= S.BONUS_GRADE else 0.0)
        elif S.FLAT_RULE != "per_task":
            sys.exit(f"STOP: unknown FLAT_RULE {S.FLAT_RULE}")
        sec = num(r["seconds"])
        out.append({"participant_id": r["participant_id"], "language": r["language"], "task": t,
                    "logc": compute[r["arm"]], "epm": e / (sec / 60.0), "grade": g,
                    "earn": e, "minutes": sec / 60.0})
    log["rows_genuine_kept"] = sum(1 for r in tasks if int(r["task"]) in S.GENUINE_TASKS
                                   and r["participant_id"] in kept)
    log["rows_regression"] = len(out)
    return out, log


def ols(y, X, groups=None):
    X = np.asarray(X, float); y = np.asarray(y, float)
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    n, k = X.shape
    if groups is None:
        V = XtX_inv * (e @ e) / (n - k)
    else:
        meat = np.zeros((k, k))
        g = np.asarray(groups)
        for u in np.unique(g):
            s = X[g == u].T @ e[g == u]
            meat += np.outer(s, s)
        G = len(np.unique(g))
        V = (G / (G - 1)) * ((n - 1) / (n - k)) * XtX_inv @ meat @ XtX_inv
    return b, np.sqrt(np.diag(V))


def table5(rows):
    y = [r["epm"] for r in rows]
    groups = [r["participant_id"] for r in rows] if S.SE_TYPE == "cluster" else None
    X1 = [[1.0, r["logc"]] for r in rows]
    b1, se1 = ols(y, X1, groups)
    langs = [l for l in ("Arabic", "Hindi")]
    tasks = [t for t in S.GENUINE_TASKS if t != S.BASE_TASK]
    X2 = [[1.0, r["logc"]] + [1.0 * (r["language"] == l) for l in langs]
          + [1.0 * (r["task"] == t) for t in tasks] for r in rows]
    b2, se2 = ols(y, X2, groups)
    mean = float(np.mean(y))
    return {"N": len(rows), "mean_epm": mean,
            "b1": float(b1[1]), "se1": float(se1[1]), "const1": float(b1[0]),
            "b2": float(b2[1]), "se2": float(se2[1]),
            "pct_per_10x": 100.0 * float(b1[1]) / mean,
            "mean_logc": float(np.mean([r["logc"] for r in rows]))}


def run(inputs_dir, data_dir):
    tasks = read_csv(os.path.join(data_dir, "tasks.csv"), TASK_COLS)
    key = read_csv(os.path.join(data_dir, "model_key.csv"), ["model_id", "tex_point", "epoch_name"])
    compute = model_compute(inputs_dir, key)
    rows, log = build_sample(tasks, compute)
    res = table5(rows)
    res.update(log)
    return res, rows
