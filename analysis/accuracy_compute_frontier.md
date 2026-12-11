# Accuracy vs compute

Strict accuracy on final labels (`known_all.json`), mean over seeds; bootstrap 95% CI over the 210 questions (5,000 resamples, `Random(12345)`, per-question score averaged over seeds first). Mean output tokens and median latency are over all rows of the configuration (latency = wall clock of the Ollama call(s); closed-book rows have no retrieval time; forced runs include both calls and used num_ctx 10,240). Where `output_tokens` is not stored the cell says **tokens NOT LOGGED** and the point is left off the plot. Forced-budget thinking was run closed book only (no RAG-3 row). Command for every row: `python accuracy_compute_frontier.py`.

| Configuration | Condition | Accuracy (%) | 95% CI | Mean output tokens | Median latency (s) | Seeds | Rows | Source file |
|---|---|---|---|---|---|---|---|---|
| No thinking, greedy repeat (A-prime) | closed book | 69.0 | [62.9, 75.2] | 301 | 5.6 | 1 | 210 | `results_v2/eval_rev_greedy_repeat_annotated.csv` |
| No thinking, sampled 1,024 (B) | closed book | 67.1 | [61.0, 73.3] | 291 | 5.5 | 1 | 210 | `results_v2/eval_nothink_temp06_seed42_annotated.csv` |
| No thinking, sampled 7,168 (C) | closed book | 68.3 | [62.7, 73.7] | 325 | 5.6 | 3 | 630 | `results_v2/eval_rev_budget_annotated.csv + eval_rev_budget_s7_13_annotated.csv` |
| Forced thinking 1024 | closed book | 84.8 | [79.5, 89.5] | 817 | 16.1 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Forced thinking 2048 | closed book | 87.6 | [82.9, 91.9] | 1133 | 15.6 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Forced thinking 4096 | closed book | 88.1 | [83.3, 92.4] | 1393 | 15.9 | 1 | 210 | `results_v2/eval_rev_forcing_annotated.csv` |
| Thinking, unforced 7,168 (D) | closed book | 89.5 | [85.7, 93.0] | 1585 | 15.4 | 3 | 630 | `results_v2/eval_think_recite_seed42_annotated.csv + eval_think_extra_seed7/13 (closed book) or eval_think_rag3_seed7/13 (RAG-3)` |
| Plain SFT, greedy | closed book | 65.2 | [58.6, 71.4] | tokens NOT LOGGED | 7.8 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No-labels, greedy | closed book | 64.3 | [57.6, 70.5] | tokens NOT LOGGED | 8.3 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No thinking, greedy repeat (A-prime) | RAG-3 | 60.5 | [53.8, 67.1] | 225 | 5.0 | 1 | 210 | `results_v2/eval_rev_greedy_repeat_annotated.csv` |
| No thinking, sampled 1,024 (B) | RAG-3 | 61.0 | [53.8, 67.6] | 218 | 5.0 | 1 | 210 | `results_v2/eval_nothink_temp06_seed42_annotated.csv` |
| No thinking, sampled 7,168 (C) | RAG-3 | 61.1 | [55.1, 67.0] | 241 | 4.9 | 3 | 630 | `results_v2/eval_rev_budget_annotated.csv + eval_rev_budget_s7_13_annotated.csv` |
| Thinking, unforced 7,168 (D) | RAG-3 | 85.9 | [81.7, 89.7] | 1715 | 16.2 | 3 | 630 | `results_v2/eval_think_recite_seed42_annotated.csv + eval_think_extra_seed7/13 (closed book) or eval_think_rag3_seed7/13 (RAG-3)` |
| Plain SFT, greedy | RAG-3 | 59.5 | [52.9, 66.2] | tokens NOT LOGGED | 4.5 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |
| No-labels, greedy | RAG-3 | 67.6 | [61.0, 73.8] | tokens NOT LOGGED | 5.1 | 1 | 210 | `results_v2/eval_v2_baselines_annotated.csv` |

Plot: `accuracy_compute_frontier.png` / `.pdf` (accuracy against mean output tokens; filled markers = closed book, open markers = RAG-3; one marker shape per family; vertical bars = 95% CI). Plain SFT and No-labels have no logged token counts and are not plotted.