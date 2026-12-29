"""Made-up files that look like the experiment the paper describes (Section 2). NOT the authors' data.
mode "realistic": noisy times and grades with planted effects of compute.
mode "exact": for kept treated rows, earnings per minute = ALPHA + BETA * log10 compute exactly,
so the slope of Table 5 column (1) must come out as BETA."""
import csv, os, sys
import numpy as np

ALPHA, BETA = -2.0, 0.125       # made-up pair for the exact mode, not a number of the paper (any pair with positive epm works)
SIGMA_T = 1.15                  # spread of log task time: online task times are very uneven (Table 5 root MSE is about twice the mean)
N_KEPT, N_FAIL, N_CONTROL_ROWS = 300, 20, 108
MODELS = [f"M{i:02d}" for i in range(1, 14)]
TEX_POINT = {m: i + 1 for i, m in enumerate(MODELS[:12])}
TEX_POINT["M13"] = 8            # 13 models, 12 plotted values: two arms share one (frozen choice 2)


def main(out_dir, seed=1140, mode="realistic", xs=None):
    rng = np.random.default_rng(seed)
    os.makedirs(out_dir, exist_ok=True)
    if xs is None:
        sys.exit("STOP: make_fake needs the model compute values")
    xm = {m: xs[TEX_POINT[m] - 1] for m in MODELS}
    xbar = float(np.mean(xs))
    langs = ["Spanish", "Hindi", "Arabic"]
    lang_t = {"Spanish": 0.0, "Hindi": -0.06, "Arabic": 0.11}
    lang_g = {"Spanish": 0.0, "Hindi": 0.6, "Arabic": -1.6}
    task_t = {1: 0.0, 2: 0.30, 3: 0.18, 4: 0.34, 5: 0.10}
    task_g = {1: 0.0, 2: -0.33, 3: -0.45, 4: -0.10, 5: -0.37}
    people = []
    for i in range(N_KEPT + N_FAIL):
        people.append({"pid": f"P{i + 1:04d}", "lang": langs[i % 3] if i < N_KEPT else langs[rng.integers(3)],
                       "plat": "Freelancer" if rng.random() < 0.5 else "Fiverr",
                       "fail": i >= N_KEPT, "skill": rng.normal(0, 0.5)})
    order = rng.permutation(len(people))
    people = [people[j] for j in order]          # failed participants are spread through the file
    kept_rows = [(p["pid"], t) for p in people if not p["fail"] for t in range(1, 6)]
    ctrl = set(map(tuple, np.array(kept_rows, dtype=object)[rng.choice(len(kept_rows), N_CONTROL_ROWS, replace=False)]))
    rows = []
    for p in people:
        g0 = rng.uniform(0.5, 1.4) if p["fail"] else float(np.clip(4.6 + p["skill"] + lang_g[p["lang"]] * 0.3 + rng.normal(0, .6), 2.0, 7))
        rows.append([p["pid"], p["plat"], p["lang"], 0, "none", round(float(rng.lognormal(np.log(620), .4)), 1)]
                    + [round(min(7, max(0, g0 + rng.normal(0, .3))), 0) if not p["fail"] else round(g0, 0)] * 1
                    + [None, None])
        r0 = rows[-1]
        r0[7] = r0[6]; r0[8] = r0[6]
        if not p["fail"] and (r0[6] + r0[7] + r0[8]) / 3 < 2:
            r0[6] = r0[7] = r0[8] = 2.0
        for t in range(1, 6):
            arm = "control" if (p["pid"], t) in ctrl else MODELS[rng.integers(13)]
            x = xm.get(arm)
            if p["fail"]:
                # a pattern that moves the slope if these rows are wrongly kept
                sec = float(rng.lognormal(np.log(120 + 220 * max(0.0, (x or xbar) - 22.5)), .2))
                gs = [float(np.clip(round(rng.normal(6.3, .4)), 0, 7))] * 3
            else:
                lt = np.log(600) + lang_t[p["lang"]] + task_t[t] - 0.25 * p["skill"]
                q = 4.5 + p["skill"] + lang_g[p["lang"]] + task_g[t]
                if arm != "control":
                    lt += -0.37 - 0.093 * (x - xbar)
                    q += 0.2 + 0.25 * (x - xbar)
                gs = [float(np.clip(round(q + rng.normal(0, .7)), 0, 7)) for _ in range(3)]
                sec = float(rng.lognormal(lt - SIGMA_T ** 2 / 2 + 0.1, SIGMA_T))
                if mode == "exact" and arm != "control":
                    gs = [max(g, 2.0) for g in gs]
                    g = sum(gs) / 3
                    e = 10 / 6 + (2.0 if g >= 6 else 0.0)
                    sec = 60.0 * e / (ALPHA + BETA * x)
            rows.append([p["pid"], p["plat"], p["lang"], t, arm, round(sec, 6 if mode == "exact" else 1)] + gs)
    # one treated genuine row of a kept participant with no grade at all (Table 4 N 1,391 vs Table 5 N 1,392)
    for r in rows:
        if r[3] != 0 and r[4] not in ("control",) and r[0] not in {p["pid"] for p in people if p["fail"]}:
            r[6] = r[7] = r[8] = None
            if mode == "exact":
                r[5] = round(60.0 * (10 / 6) / (ALPHA + BETA * xm[r[4]]), 6)
            break
    with open(os.path.join(out_dir, "tasks.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "platform", "language", "task", "arm", "seconds", "grade_1", "grade_2", "grade_3"])
        for r in rows:
            w.writerow(["" if v is None else v for v in r])
    with open(os.path.join(out_dir, "model_key.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["model_id", "tex_point", "epoch_name"])
        for m in MODELS:
            w.writerow([m, TEX_POINT[m], ""])
    with open(os.path.join(out_dir, "README.txt"), "w") as f:
        f.write("MADE-UP FILES, not the authors' data. Generated by code/make_fake.py, mode "
                f"{mode}, seed {seed}.\n")
