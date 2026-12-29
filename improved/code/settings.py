"""Every open choice of the build, one switch each, with its place in the paper
(Merali 2024, arXiv 2409.02391v2). See log/frozen.txt for the reasons."""

# 1. Source of log10 training compute per model (paper names only Claude-3.5 Sonnet, Section 4).
#    "tex_figure_x": x coordinates of the Figure 4 scatter in the authors' TeX source (default).
#    "epoch": Epoch AI "Notable AI models" table, by the model names in model_key.csv (our choice of names).
COMPUTE_SOURCE = "tex_figure_x"
TEX_FILE = "scalinglaws__2_.tex"
TEX_BLOCK_MARK = "Data points for Productivity"   # the Figure 4 scatter (Section 3.4)
EPOCH_FILE = "epoch_notable_ai_models.csv"

# 3. Earnings of one task (Section 3.4): $10 for all six tasks at a satisfactory standard,
#    $2 bonus per task with mean grade 6 or higher; satisfactory = mean grade 2 or higher.
FLAT_TOTAL = 10.0
FLAT_DIVISOR = 6          # alternative 5 (genuine tasks only)
SATISFACTORY_GRADE = 2.0
# How the $10 reaches the tasks. Section 3.4 ties the flat $10 to all six tasks being satisfactory;
# Section 2 says every participant who completed the survey was paid $10.
# "per_task": a sixth of $10 for each satisfactory task (default). "all_or_nothing": a sixth of $10 on each task
# only when all six tasks of the participant are satisfactory (a task with no grade counts as satisfactory).
FLAT_RULE = "per_task"
BONUS = 2.0
BONUS_GRADE = 6.0

# 5. A task with no grade (Table 4 N 1,391 against Table 5 N 1,392).
MISSING_GRADE_RULE = "flat_no_bonus"   # alternative "drop"

# 7. Baseline rule (Section 2): threshold not printed; the paper's satisfactory standard.
BASELINE_MIN_GRADE = 2.0

# 8. Standard errors (tables: "Standard errors in parentheses"): "ols"; "cluster" is a diagnostic.
SE_TYPE = "ols"

# 10. Base categories of Table 5 column (2).
BASE_LANGUAGE = "Spanish"
BASE_TASK = 1
GENUINE_TASKS = [1, 2, 3, 4, 5]
