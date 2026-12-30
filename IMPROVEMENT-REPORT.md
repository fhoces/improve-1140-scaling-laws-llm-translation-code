# Improvement report: scaling laws for economic productivity in LLM-assisted translation

| | |
|---|---|
| Study | Scaling Laws for Economic Productivity: Experimental Evidence in LLM-Assisted Translation |
| Authors | Ali Merali, 2024 |
| Version used | arXiv preprint 2409.02391, version 2 of 7 December 2024, https://arxiv.org/abs/2409.02391 |
| Census score before | 2 of 6: method described with no materials; the experiment data are not published and the training compute of the 13 models is not printed |
| Census score after | 3 of 6: code written from the paper for the main number, tested on made-up files; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.18 dollars at API list prices: 2.05 for the searches, the code and its checks and 2.13 for the second check and this repository |

## 1. Summary
The authors published no code and no data for the experiment, so the main number (earnings per minute rise about 16 percent for each tenfold increase in model training compute, Table 5) could not be run. This repository adds code, written from the paper, that goes from task-level records of the experiment to the slope of Table 5 and the percent, with every open choice as a named switch. The code was tested only on made-up files that look like the experiment: it has never been run on the authors' data, and the score of 3 says exactly that.

## 2. What the authors published
The paper (arXiv, versions 1 and 2) and its TeX source. The trial registry entry (AEA RCT Registry, AEARCTR-0013743) says "Is public data available? No" and lists no program files; it was last updated on 18 July 2024. Searched again on 28 December 2026: the arXiv page (still version 2, no journal version, no link to materials), the registry page (unchanged), GitHub repository search (two queries, nothing), a DataCite search by title (nothing), and two possible author pages (one refused the request, one redirected to a sign-in). Earlier searches by the census project (12 and 18 December 2026) of Zenodo, Harvard Dataverse, OSF and Hugging Face found nothing; openICPSR could not be searched.

## 3. What was improved
`code/` holds the chain from the experiment's records to the main number. It reads one row per participant and task (language, task number, the model or control assigned, seconds taken, the three graders' grades). It drops participants whose baseline translation fell below the satisfactory standard, keeps the five genuine tasks of the participants who used a model, computes the grade as the mean of the graders, the pay of each task (a share of the 10 dollar flat payment when the task is satisfactory, plus the 2 dollar bonus at a grade of 6 or more), and earnings per minute. It then runs the two regressions of Table 5 (the slope on log10 training compute alone, and with language and task terms) and gives the slope as a percent of mean earnings per minute.
The training compute of each model is a switch. The paper names one of its 13 models (Claude-3.5 Sonnet) and prints no compute value. The default reads the authors' own values from the TeX source of the paper (the horizontal positions of the 12 points of Figure 4, read from the file at run time; the text of the paper calls this figure Figure 3, and Figures 2 and 3 plot the same 12 positions). These plotted values are used as inputs to a step the paper states, not as results of the paper. The other setting reads compute from Epoch AI's public table of notable AI models by model names that the user supplies; no list of the models is published, so this setting needs the authors' list.
`code/make_fake.py` writes made-up files with the shape the paper describes: 320 recruited translators, 20 who fail the baseline, 300 kept (100 per language), 1,500 genuine task rows of which 108 are control, 13 model arms, one task with no grade.

## 4. How it was checked
The checks below were run by the builder. A second agent then wrote its own version of the steps from the paper alone, ran it on the same made-up files and got the same numbers to every digit (see the end of this section).
- On the made-up files, the number of rows (1,392), both slopes and the percent agree with a second, independent computation written apart from the code (to within 0.000000001).
- On a made-up file built so that earnings per minute rise exactly 0.125 dollars a minute per tenfold compute (a value of ours, not of the paper), the code returns 0.125.
- Five planted errors each break at least one check: control tasks kept with zero compute, compute joined to the wrong models, earnings per minute taken as total earnings over total minutes of each model, the baseline rule skipped, and the flat payment given to every task whatever its grade.
- On printed values only: in a least-squares fit the mean of the outcome equals the constant plus the slope times the mean of the regressor. Table 5 column (1) and the printed mean of 1.18 dollars imply a mean log10 compute between 24.685 and 24.737; the mean of the 12 compute values in the TeX source is 24.696, and the mean of the 12 plotted earnings per minute is 1.186. This is consistent with reading the 1.18 dollars as the mean over the 1,392 rows of the regression, but does not prove it: the regression weights 13 models by their numbers of tasks, which are not printed.
- The Epoch AI setting gives, for the four plotted values that a named model in Epoch AI's table matches (Llama 2-7B, Llama 2-70B, GPT-3.5 davinci-002, GPT-4), values within 0.0003 in log10 of the authors' values.
- A run from a clean copy gave identical outputs.
- Second check (28 December 2026): an independent version written from the paper gave the same rows (1,392), slopes (0.1646 and 0.1617) and percent (23.85) on the made-up files. Two further errors planted in the code (the grade taken as the highest of the three graders, the bonus paid only above a grade of 6) each broke four checks. The check replaced the paper's printed slope and constant, which the first build had used as the made-up pair of the exact file, by values of its own, and added the switch on the flat payment below. The main number on the made-up files did not move.

## 5. What it does not do
It does not reproduce 16.1 percent, 0.1921 or any other number of the paper: the experiment data are not public, and the made-up files say nothing about the real result. It does not cover the projection of United States productivity in Section 4. It does not identify the 13 models: Epoch AI's current table matches only 4 of the 12 plotted compute values to a named model, and its current estimate for Claude-3.5 Sonnet (2.7e25 operations) differs from the largest plotted value (8e25).

## 6. Choices the paper does not state
Each is a switch in `code/settings.py`, listed with its place in the paper in `out/choices.tsv`. The ones that move the number: the source of compute per model (the authors' TeX values by default); how the 10 dollar flat payment is split over tasks (over six tasks by default, five as the alternative; Section 2 offers up to 12 dollars of bonus at 2 dollars a task, and Section 3.5 says the baseline task received the same fixed and bonus payments, which both point to six); whether the flat payment goes to each satisfactory task or only to participants whose six tasks were all satisfactory (Section 3.4 says the 10 dollars were for completing all six tasks to a satisfactory standard, while Section 2 says all participants were paid 10 dollars; a share per satisfactory task by default); the grade below which a baseline translation excludes a participant (2, the paper's own satisfactory standard); the task with no grade (kept, flat share, no bonus). Standard errors are the usual least-squares ones; the tables do not say more.

## 7. How to get the data
The experiment data are held by the author and are not public (the registry says so). The paper's TeX source is public at https://arxiv.org/src/2409.02391v2. Epoch AI's table is public at https://epoch.ai/data/notable_ai_models.csv (the copy used was fetched on 28 December 2026; the table is revised over time). With the author's files in the same layout as the made-up ones, the command in section 8 with `--data` runs the chain on them.

## 8. How to run it
Python 3.11 with numpy and pandas. From the folder `improved/`, with the paper's TeX source (`scalinglaws__2_.tex`, from the arXiv source of version 2) and, for the alternative setting, Epoch AI's table in an inputs folder:
`python3 code/run_all.py <inputs folder>` writes made-up files and runs the chain on them. `python3 code/run_all.py <inputs folder> --data <folder with tasks.csv and model_key.csv>` runs it on real records. `python3 test/test_all.py <inputs folder> <out folder>` runs every check and writes `checks.txt`.

## 9. Files
`code/` (settings, compute per model, the chain, the made-up file generator, the runner), `test/` (the checks), `out/` (result and checks of the made-up run, choices), `log/frozen.txt` (the choices written down before the first run), `inputs/SOURCES.tsv` (addresses and checksums of the inputs). The paper, its TeX source, Epoch AI's table and the made-up files are not included; the runner writes the made-up files again.
