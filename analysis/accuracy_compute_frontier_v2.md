# Accuracy vs compute, v2

Same 15 configurations as `accuracy_compute_frontier.csv`, plus mean latency and mean prompt tokens. Strict accuracy on final labels (`known_all.json`), mean over seeds; bootstrap 95% CI over the 210 questions (5,000 resamples, `Random(12345)`). Tokens and latency are means/medians over all rows of the configuration; **NOT LOGGED** = the source file has no such column (nothing estimated). Forced thinking rows: `prompt_tokens` is the **first call** (thinking call) only; `output_tokens` is the **sum of both calls**; `latency_s` covers both calls. Command for every row: `python accuracy_compute_frontier_v2.py`.

| Configuration | Condition | Accuracy (%) | 95% CI | Mean output tokens | Mean prompt tokens | Median latency (s) | Mean latency (s) | Seeds | Rows | Source file |
|---|---|---|---|---|---|---|---|---|---|---|
| No thinking, greedy repeat (A-prime) | closed book | 69.0 | [62.9, 75.2] | 301 | 326 | 5.6 | 6.2 | 1 | 210 | `results_v2/eval_rev_greedy_repeat_annotated.csv` |
| No thinking, sampled 1,024 (B) | closed book | 67.1 | [61.0, 73.3] | 291 | 326 | 5.5 | 6.0 | 1 | 210 | `results_v2/eval_nothink_temp06_seed42_annotated.csv` |
| No thinking, sampled 7,168 (C) | closed book | 68.3 | [62.7, 73.7] | 325 | 326 | 5.6 | 6.6 | 3 | 630 | `results_v2/eval_rev_budget_annotated.csv + eval_rev_budget_s7_13_annotated.csv` |
| Forced thinking 1024 | closed book | 84.8 | [79.5, 89.5] | 817 | 324 | 16.1 | 15.2 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Forced thinking 2048 | closed book | 87.6 | [82.9, 91.9] | 1133 | 324 | 15.6 | 26.4 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Forced thinking 4096 | closed book | 88.1 | [83.3, 92.4] | 1393 | 324 | 15.9 | 23.3 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Thinking, unforced 7,168 (D) | closed book | 89.5 | [85.7, 93.0] | 1585 | 324 | 15.4 | 25.9 | 3 | 630 | `results_v2/eval_think_recite_seed42_annotated.csv + eval_think_extra_seed7/13 (closed book) or eval_think_rag3_seed7/13 (RAG-3)` |
| Plain SFT, greedy | closed book | 65.2 | [58.6, 71.4] | NOT LOGGED | 326 | 7.8 | 8.3 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No-labels, greedy | closed book | 64.3 | [57.6, 70.5] | NOT LOGGED | 326 | 8.3 | 8.8 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No thinking, greedy repeat (A-prime) | RAG-3 | 60.5 | [53.8, 67.1] | 225 | 903 | 5.0 | 5.6 | 1 | 210 | `results_v2/eval_rev_greedy_repeat_annotated.csv` |
| No thinking, sampled 1,024 (B) | RAG-3 | 61.0 | [53.8, 67.6] | 218 | 903 | 5.0 | 5.4 | 1 | 210 | `results_v2/eval_nothink_temp06_seed42_annotated.csv` |
| No thinking, sampled 7,168 (C) | RAG-3 | 61.1 | [55.1, 67.0] | 241 | 903 | 4.9 | 5.8 | 3 | 630 | `results_v2/eval_rev_budget_annotated.csv + eval_rev_budget_s7_13_annotated.csv` |
| Thinking, unforced 7,168 (D) | RAG-3 | 85.9 | [81.7, 89.7] | 1715 | 901 | 16.2 | 27.3 | 3 | 630 | `results_v2/eval_think_recite_seed42_annotated.csv + eval_think_extra_seed7/13 (closed book) or eval_think_rag3_seed7/13 (RAG-3)` |
| Plain SFT, greedy | RAG-3 | 59.5 | [52.9, 66.2] | NOT LOGGED | NOT LOGGED | 4.5 | 5.1 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No-labels, greedy | RAG-3 | 67.6 | [61.0, 73.8] | NOT LOGGED | 903 | 5.1 | 5.6 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |

## Forced vs unforced thinking, paired (EXPLORATORY)

Closed book, seed 42 only, n = 210, final labels. Difference = forced budget minus unforced thinking D (`results_v2/eval_think_recite_seed42_annotated.csv`, model `qwen3-ncert-base-think`, mode `think`; forced rows from `results_v2/eval_rev_forcing_annotated.csv`), paired by question. Bootstrap 95% CI over questions (5,000), two-sided sign-flip permutation p (10,000, `Random(12345)`, same routine as `run_phase4_analysis.py`), Holm over these three comparisons. Not part of the pre-specified H1-H4 / S2-S5 families.

| Forced budget minus D | Diff (pp) | 95% CI | Forced better / worse (questions) | p (perm.) | Holm-adj. p |
|---|---|---|---|---|---|
| 1024 - D | -3.8 | [-8.1, +0.5] | 7 / 15 | 0.1342 | 0.4026 |
| 2048 - D | -1.0 | [-4.8, +2.9] | 7 / 9 | 0.8047 | 1.0000 |
| 4096 - D | -0.5 | [-3.8, +3.3] | 7 / 8 | 1.0000 | 1.0000 |

Command: `python accuracy_compute_frontier_v2.py`.