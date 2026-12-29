"""Tests of the build. python3 test/test_all.py <inputs folder> <out folder>
Writes <out>/checks.txt. Printed numbers of the paper appear here only, as checks of steps on printed values."""
import copy, os, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import settings as S, compute, make_fake, pipeline

inputs, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
lines, fails = [], 0


def check(name, a, b, ok):
    global fails
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\t{a}\t{b}")
    fails += 0 if ok else 1
    return ok


def independent(data_dir, xs):
    """Written apart from code/pipeline.py, from log/frozen.txt only."""
    t = pd.read_csv(os.path.join(data_dir, "tasks.csv"))
    k = pd.read_csv(os.path.join(data_dir, "model_key.csv"))
    k["lc"] = [xs[i - 1] for i in k["tex_point"]]
    t["g"] = t[["grade_1", "grade_2", "grade_3"]].mean(axis=1, skipna=True)
    ok_ids = t[(t.task == 0) & (t.g >= 2)].participant_id
    d = t[(t.task.between(1, 5)) & t.participant_id.isin(ok_ids) & (t.arm != "control")]
    d = d.merge(k[["model_id", "lc"]], left_on="arm", right_on="model_id", how="left")
    pay = np.where(d.g.isna(), 10 / 6, np.where(d.g >= 2, 10 / 6, 0) + np.where(d.g >= 6, 2, 0))
    d["epm"] = pay / (d.seconds / 60)
    X = np.column_stack([np.ones(len(d)), d.lc])
    b1 = np.linalg.lstsq(X, d.epm, rcond=None)[0][1]
    X2 = np.column_stack([X, d.language.eq("Arabic"), d.language.eq("Hindi")]
                         + [d.task.eq(j) for j in (2, 3, 4, 5)]).astype(float)
    b2 = np.linalg.lstsq(X2, d.epm, rcond=None)[0][1]
    return {"N": len(d), "b1": b1, "b2": b2, "pct": 100 * b1 / d.epm.mean()}


def suite(tag, run_fn):
    """The checks a planted error must break. Returns number of failed checks."""
    global lines, fails
    saved_l, saved_f = lines, fails
    lines, fails = [], 0
    xs = compute.tex_figure_x(inputs)
    with tempfile.TemporaryDirectory() as td:
        real = os.path.join(td, "real"); exact = os.path.join(td, "exact")
        make_fake.main(real, mode="realistic", xs=xs)
        make_fake.main(exact, mode="exact", xs=xs)
        try:
            r, _ = run_fn(inputs, real)
        except Exception as ex:
            check(f"{tag}: the run completes", type(ex).__name__, "no error", False)
            n = fails; block = lines; lines, fails = saved_l, saved_f
            return n, block
        ind = independent(real, xs)
        check(f"{tag}: N against independent code", r["N"], ind["N"], r["N"] == ind["N"])
        check(f"{tag}: col (1) slope against independent code", round(r["b1"], 10), round(ind["b1"], 10), abs(r["b1"] - ind["b1"]) < 1e-9)
        check(f"{tag}: col (2) slope against independent code", round(r["b2"], 10), round(ind["b2"], 10), abs(r["b2"] - ind["b2"]) < 1e-9)
        check(f"{tag}: main percent against independent code", round(r["pct_per_10x"], 8), round(ind["pct"], 8), abs(r["pct_per_10x"] - ind["pct"]) < 1e-7)
        check(f"{tag}: N is 1,500 genuine rows less 108 control", r["N"], 1392, r["N"] == 1392)
        e, _ = run_fn(inputs, exact)
        check(f"{tag}: exact made-up file returns the planted slope", round(e["b1"], 10), make_fake.BETA, abs(e["b1"] - make_fake.BETA) < 1e-8)
    n = fails
    block = lines
    lines, fails = saved_l, saved_f
    return n, block


# 1. The build itself: every check must pass.
n, block = suite("build", pipeline.run)
lines += block; fails += n

# 2. Printed values only: the mean log10 compute implied by Table 5 col (1) (mean y = a + b mean x)
#    against the equal-weight mean of the 12 x values of Figure 4 in the TeX source.
xs = compute.tex_figure_x(inputs)
lo, hi = (1.175 + 3.5670) / 0.1921, (1.185 + 3.5670) / 0.1921
check("printed: TeX Figure 4 has 12 x values", len(xs), 12, len(xs) == 12)
check("printed: mean of the 12 x values lies in the range implied by 1.18 = -3.5670 + 0.1921 x mean",
      round(float(np.mean(xs)), 4), f"{lo:.3f} to {hi:.3f}", lo <= np.mean(xs) <= hi)
check("printed: 0.19 / 1.18 rounds to the printed 16.1", round(100 * 0.19 / 1.18, 2), 16.1, round(100 * 0.19 / 1.18, 1) == 16.1)

# 3. Planted errors: each must break at least one check of the suite.
orig_build, orig_pay, orig_mc = pipeline.build_sample, pipeline.task_earnings, pipeline.model_compute


def with_patch(patch):
    def run(inp, data):
        patch(True)
        try:
            return pipeline.run(inp, data)
        finally:
            patch(False)
    return run


def p_control(on):   # wrong filter: control rows kept with compute 0
    def b(tasks, comp):
        c = dict(comp); c["control"] = 0.0
        t2 = [dict(r) for r in tasks]
        for r in t2:
            if r["arm"] == "control":
                r["arm"] = "CONTROL_KEPT"
        c["CONTROL_KEPT"] = 0.0
        return orig_build(t2, c)
    pipeline.build_sample = b if on else orig_build


def p_key(on):       # wrong merge key: compute joined by row order of a re-sorted key, not by model id
    def mc(inp, key):
        k = sorted(key, key=lambda r: r["model_id"], reverse=True)
        xs_ = compute.tex_figure_x(inp)
        return {r["model_id"]: xs_[i % 12] for i, r in enumerate(k)}
    pipeline.model_compute = mc if on else orig_mc


def p_agg(on):       # wrong aggregation: earnings per minute as total earnings over total minutes of the arm
    def b(tasks, comp):
        rows, log = orig_build(tasks, comp)
        df = pd.DataFrame(rows)
        tot = df.groupby("logc")[["earn", "minutes"]].sum()
        ratio = (tot.earn / tot.minutes).to_dict()
        for r in rows:
            r["epm"] = ratio[r["logc"]]
        return rows, log
    pipeline.build_sample = b if on else orig_build


def p_base(on):      # baseline drop skipped
    v = S.BASELINE_MIN_GRADE
    S.BASELINE_MIN_GRADE = -1.0 if on else 2.0


def p_flat(on):      # flat share paid to every task whatever the grade
    def pay(g):
        return 10 / 6 + (2.0 if (g is not None and g >= 6) else 0.0)
    pipeline.task_earnings = pay if on else orig_pay


for name, patch in [("planted: control rows kept", p_control), ("planted: wrong merge key", p_key),
                    ("planted: ratio of arm totals", p_agg), ("planted: baseline drop skipped", p_base),
                    ("planted: flat share whatever the grade", p_flat)]:
    n, block = suite(name, with_patch(patch))
    caught = [l.split("\t")[1] for l in block if l.startswith("FAILED")]
    check(f"{name} is caught", f"{n} checks failed", "at least 1", n >= 1)
    lines.append(f"\t\tcaught by: {'; '.join(c.split(': ', 1)[1] for c in caught) or 'nothing'}")

# 4. The alternative compute switch runs: Epoch AI values for the four plotted values that a named model matches.
S.COMPUTE_SOURCE = "epoch"
key = [{"model_id": "a", "tex_point": 1, "epoch_name": "Llama 2-7B"}, {"model_id": "b", "tex_point": 2, "epoch_name": "Llama 2-70B"},
       {"model_id": "c", "tex_point": 5, "epoch_name": "GPT-3.5 (davinci-002)"}, {"model_id": "d", "tex_point": 10, "epoch_name": "GPT-4 (Mar 2023)"}]
ep = compute.model_compute(inputs, key)
S.COMPUTE_SOURCE = "tex_figure_x"
tx = compute.model_compute(inputs, key)
gap = max(abs(ep[k] - tx[k]) for k in ep)
check("switch: Epoch AI log10 compute of 4 named models against the TeX x values (largest gap)", round(gap, 4), "below 0.004", gap < 0.004)

open(os.path.join(out, "checks.txt"), "w").write("status\tcheck\tours\ttarget\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
print(f"{fails} failed")
sys.exit(1 if fails else 0)
