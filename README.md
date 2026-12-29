# Improvement of "Scaling Laws for Economic Productivity: Experimental Evidence in LLM-Assisted Translation" (Merali)

arXiv 2409.02391, version 2, 7 December 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for every step from task-level records of the experiment to Table 5 (the slope of earnings per minute on log10 model
training compute) and the percent increase per tenfold compute, with tests on made-up files. Everything is in `improved/`. It holds none of the
author's materials and no data. **The code has never run on the author's data**: it has run only on made-up files, and it reproduces no number
of the paper.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2409.02391v2.
- **The paper's TeX source** (the code reads the compute value of each model from the points of Figure 4 in it): https://arxiv.org/src/2409.02391v2.
  Unpack it and put `scalinglaws__2_.tex` in an inputs folder.
- **Epoch AI, Notable AI models** (only for the alternative compute setting): https://epoch.ai/data/notable_ai_models.csv.
- **The experiment data**: not public. The trial registry entry (AEA RCT Registry, AEARCTR-0013743) says no public data are available. The author
  may share them on request. The chain needs one row per participant and task (language, task number, model or control, seconds, the three
  grades) and the list of models with their compute.

## Running

Python 3.11 with numpy and pandas. From `improved/`:

    python3 code/run_all.py <inputs folder>                       # writes made-up files and runs the chain on them
    python3 test/test_all.py <inputs folder> <out folder>         # every check, writes checks.txt
    python3 code/run_all.py <inputs folder> --data <data folder>  # with the author's records in the same layout
